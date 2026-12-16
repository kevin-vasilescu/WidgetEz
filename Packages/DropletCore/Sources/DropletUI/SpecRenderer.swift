import SwiftUI
import DropletCore

/// Everything a node needs to draw itself.
struct RenderContext {
    let values: [String: String]
    let progress: Double
    let percent: Int
    let scheme: ColorScheme
    let makeButton: (String, AnyView) -> AnyView

    func color(_ node: [String: Any], _ key: String, default fallback: String) -> Color {
        Theme.color(node[key] as? String ?? fallback, scheme: scheme)
    }

    var progressLabel: String { "\(percent) percent of daily goal" }
}

func number(_ value: Any?) -> Double? {
    (value as? NSNumber)?.doubleValue
}

/// Renders a validated widget spec with live state. Only call this with specs that passed `SpecValidator`.
public struct SpecRenderer: View {
    private let spec: [String: Any]
    private let state: DayState
    private let units: Units
    private let onAction: (String) -> Void
    @Environment(\.colorScheme) private var scheme

    public init(
        spec: [String: Any],
        state: DayState,
        units: Units,
        onAction: @escaping (String) -> Void = { _ in }
    ) {
        self.spec = spec
        self.state = state
        self.units = units
        self.onAction = onAction
    }

    public var body: some View {
        let intake = Double(state.intakeMl)
        let goal = Double(state.goalMl)
        let handler = onAction
        let context = RenderContext(
            values: Bindings.resolve(state, units: units),
            progress: Hydration.progress(intakeMl: intake, goalMl: goal),
            percent: Hydration.percent(intakeMl: intake, goalMl: goal),
            scheme: scheme,
            makeButton: { action, label in
                AnyView(
                    Button(action: { handler(action) }) { label }
                        .buttonStyle(.plain)
                        .accessibilityLabel(action.replacingOccurrences(of: "_", with: " "))
                )
            }
        )
        ZStack {
            Theme.color(spec["background"] as? String ?? "surface", scheme: scheme)
            NodeView(node: spec["root"] as? [String: Any] ?? [:], context: context)
                .padding(14)
        }
    }
}
