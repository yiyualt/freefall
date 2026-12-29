import SwiftUI

/// The local brain reads this preference when it starts each non-Live Drive task.
struct DriveVerificationToggle: View {
    @AppStorage("driveVerifyCompletion", store: UserDefaults(suiteName: "ai.freefall.app"))
    private var enabled = true

    var body: some View {
        Toggle(isOn: $enabled) {
            VStack(alignment: .leading, spacing: 3) {
                Text("Verify task completion in Drive")
                Text("When off, Freefall accepts the model’s completion report. Applies to the next non-Live task. Safety checks stay on.")
                    .font(.callout)
                    .foregroundStyle(.secondary)
                    .fixedSize(horizontal: false, vertical: true)
            }
        }
    }
}
