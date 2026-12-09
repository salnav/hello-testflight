import SwiftUI

/// Build info baked into Info.plist by CI, so you can tell which PR you're running.
enum BuildInfo {
    private static func value(_ key: String) -> String {
        (Bundle.main.object(forInfoDictionaryKey: key) as? String) ?? "?"
    }
    static var version: String { value("CFBundleShortVersionString") }
    static var build: String { value("CFBundleVersion") }
    static var label: String { value("BuildLabel") }
}

struct ContentView: View {
    @State private var taps = 0

    var body: some View {
        VStack(spacing: 24) {
            Text("👋")
                .font(.system(size: 80))
            Text("Hello from the cloud")
                .font(.largeTitle.bold())
                .multilineTextAlignment(.center)

            VStack(spacing: 6) {
                Text(BuildInfo.label)
                    .font(.headline)
                Text("Version \(BuildInfo.version) (\(BuildInfo.build))")
                    .font(.subheadline)
                    .foregroundStyle(.secondary)
            }
            .padding()
            .frame(maxWidth: .infinity)
            .background(.thinMaterial, in: RoundedRectangle(cornerRadius: 16))

            Button {
                taps += 1
            } label: {
                Text(taps == 0 ? "Tap me" : "Tapped \(taps)×")
                    .font(.title3.bold())
                    .frame(maxWidth: .infinity)
                    .padding()
            }
            .buttonStyle(.borderedProminent)
        }
        .padding(32)
    }
}

#Preview {
    ContentView()
}
