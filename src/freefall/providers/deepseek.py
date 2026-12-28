"""DeepSeek Chat Completions (OpenAI format), streamed.

`deepseek:deepseek-flash` follows the newest Flash model (currently
DeepSeek-V4.1-Flash-1214). `deepseek-v4-pro` is text only."""

from __future__ import annotations

from typing import Sequence

from ..commands import NORM1000
from .base import Frame, Message, ProviderError
from .openai_compatible import OpenAICompatibleProvider

# The API counts reasoning against max_tokens. Allow room for low-effort
# reasoning in addition to the planner's small command budget.
FLASH_REASONING_HEADROOM = 2048


class DeepSeekProvider(OpenAICompatibleProvider):
    vendor = "deepseek"

    def __init__(self, model: str, api_key: str | None, base_url: str):
        super().__init__(model, api_key, base_url)
        # Asked for pixels, deepseek-flash often misses vertically; on the
        # 0-1000 grid it lands on the target.
        self.coordinate_space = NORM1000

    def headers(self) -> dict[str, str]:
        if not self._key:
            raise ProviderError("no DeepSeek API key (set DEEPSEEK_API_KEY)")
        return super().headers()

    def payload(self, messages: list[Message], images: Sequence[Frame], max_tokens: int) -> dict:
        p = super().payload(messages, images, max_tokens)
        if self.model == "deepseek-flash":
            p["thinking"] = {"type": "enabled"}
            p["reasoning_effort"] = "low"
            p["max_tokens"] = max_tokens + FLASH_REASONING_HEADROOM
        else:
            p["thinking"] = {"type": "disabled"}
        return p


def create(model: str, config) -> DeepSeekProvider:
    return DeepSeekProvider(model, config.api_key("deepseek"), config.base_url("deepseek"))
