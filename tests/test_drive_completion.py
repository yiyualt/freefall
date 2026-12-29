"""Opting out of completion checks applies to the Mac app's non-Live Drive tasks only."""

import asyncio
import sys
from types import SimpleNamespace
from unittest.mock import Mock

import pytest

from brain_host import as_brain_host
from freefall.config import Config
from freefall.server.session import Session, drive_verification_enabled
from test_background_recovery import planner
from test_brain import _clicks, _live
from test_draw import answer_all
from test_server import client, send, until


def test_mac_preference_defaults_on_and_refreshes_between_tasks(monkeypatch):
    cf = Mock()
    cf.CFPreferencesGetAppBooleanValue.side_effect = [(False, False), (False, True), (True, True)]
    monkeypatch.setitem(sys.modules, "CoreFoundation", cf)
    monkeypatch.setenv("FREEFALL_EXIT_WITH_APP", "1")
    monkeypatch.setattr("freefall.server.session.sys", SimpleNamespace(platform="darwin"))
    assert drive_verification_enabled()
    assert not drive_verification_enabled()
    assert drive_verification_enabled()
    cf.CFPreferencesGetAppBooleanValue.assert_called_with("driveVerifyCompletion", "ai.freefall.app", None)
    assert cf.CFPreferencesAppSynchronize.call_count == 3
    cf.CFPreferencesAppSynchronize.return_value = False
    assert drive_verification_enabled()


def test_only_the_app_can_opt_out_for_its_next_non_live_drive_task(monkeypatch):
    as_brain_host(monkeypatch, "macos")
    monkeypatch.delenv("FREEFALL_EXIT_WITH_APP", raising=False)
    assert drive_verification_enabled()
    pref = Mock(return_value=False)
    monkeypatch.setattr("freefall.server.session.drive_verification_enabled", pref)
    s = Session(Config(provider="fake", decider="fake"), ws=object())
    s.mode, s.platform = "drive", "macos"
    assert not s.brain(planning=True).cfg.accept_planner_done
    s.owner = True
    assert not s.brain().cfg.accept_planner_done
    s.live = object()
    assert not s.brain(planning=True).cfg.accept_planner_done
    s.live = None
    for mode in ("background", "guide", "dry-run"):
        s.mode = mode
        assert not s.brain(planning=True).cfg.accept_planner_done
    as_brain_host(monkeypatch, "windows")
    s.mode, s.platform = "drive", "windows"
    assert not s.brain(planning=True).cfg.accept_planner_done
    pref.assert_not_called()
    as_brain_host(monkeypatch, "macos")
    s.platform = "macos"
    current = s.brain(planning=True)
    pref.return_value = True
    assert not s.brain(planning=True).cfg.accept_planner_done
    assert current.cfg.accept_planner_done


@pytest.mark.parametrize("failed", [False, True])
def test_drive_answer_once_and_only_if_delivered(monkeypatch, failed):
    as_brain_host(monkeypatch, "macos")
    monkeypatch.setattr("freefall.server.session.drive_verification_enabled", lambda: False)
    seen = []
    answer = 'answer "有三个文件"'
    lines = [answer, 'done "已列出"']
    planner(monkeypatch, [lines], seen)

    async def run():
        async with client("drive", platform="macos", drive_consent=True, capabilities=["draw"]) as (ws, s):
            s.cfg.provider = "openrouter:test/planner"
            await send(ws, "client.state", held=[], frontmost_app="访达")
            await send(ws, "input.text.append", text="看下我桌面文件有多少个")
            errors = {answer: "drawing_paused"} if failed else {}
            assert await answer_all(ws, 2, errors) == lines
            await until(ws, "task.updated", state="stopped" if failed else "done")
            assert len(seen) == 1

    asyncio.run(run())


def test_no_completion_checks_but_still_observes_between_turns_and_checks_risk():
    brain, provider, backend, decider = _live(
        ["click 10 10\n", 'click 20 20\ndone "finished"\n'], accept_planner_done=True
    )
    brain._app_check = Mock(side_effect=AssertionError("unexpected app check"))
    result = asyncio.run(brain.run("open the desktop"))
    assert result.status == "done" and result.summary == "finished" and result.verified_p is None
    assert len(provider.calls) == 2 and _clicks(backend) == 2
    assert "No visible screen change" in provider.calls[1]["messages"][1].content
    questions = [q for call in decider.calls for q in call["questions"]]
    assert "risk" in questions and "step_done" not in questions
    brain._app_check.assert_not_called()


def test_opt_out_does_not_turn_a_skipped_repeat_into_success():
    click = "click 10 10\n"
    brain, _, backend, _ = _live([click, click, click + 'done "ok"\n'], accept_planner_done=True)
    result = asyncio.run(brain.run("open the desktop"))
    assert result.status == "stuck" and _clicks(backend) == 2
