// Standalone control for installations with the updated brain and an older Mac UI.
// Build from the repository root with the command in 开发说明/仓库与配置.md.
import SwiftUI

@main
struct DriveSwitch: App {
    @AppStorage("driveVerifyCompletion", store: UserDefaults(suiteName: "ai.freefall.app"))
    private var verify = true

    var body: some Scene {
        Window("Freefall", id: "verification") {
            VStack(alignment: .leading, spacing: 16) {
                HStack(spacing: 12) {
                    Image(systemName: "checkmark.viewfinder")
                        .font(.system(size: 26, weight: .medium))
                        .foregroundStyle(.orange)
                    VStack(alignment: .leading, spacing: 3) {
                        Text("任务完成校验").font(.title3.weight(.semibold))
                        Text("仅限 Drive  ·  非 Live").font(.callout).foregroundStyle(.secondary)
                    }
                    Spacer()
                    Toggle(verify ? "已开启" : "已关闭", isOn: $verify)
                        .toggleStyle(.switch)
                        .accessibilityLabel("任务完成校验")
                        .accessibilityValue(verify ? "已开启" : "已关闭")
                }
                Divider()
                Text(verify
                     ? "模型报告完成后，Freefall 还会核对最新画面。校验未通过时可能重试。"
                     : "模型报告完成后，Freefall 会直接结束任务。即使操作未达预期，也可能显示完成。")
                    .fixedSize(horizontal: false, vertical: true)
                    .lineSpacing(3)
                HStack {
                    Text("下个任务生效，安全确认和急停保持不变。")
                        .font(.callout).foregroundStyle(.secondary)
                    Spacer()
                    Button("完成") { NSApp.terminate(nil) }.keyboardShortcut(.defaultAction)
                }
            }
            .padding(22)
            .frame(width: 416)
            .onAppear { NSApp.activate(ignoringOtherApps: true) }
        }
        .windowResizability(.contentSize)
    }
}
