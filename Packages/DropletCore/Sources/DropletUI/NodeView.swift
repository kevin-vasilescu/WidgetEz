import SwiftUI
import DropletCore

struct NodeView: View {
    let node: [String: Any]
    let context: RenderContext

    private var children: [[String: Any]] { node["children"] as? [[String: Any]] ?? [] }

    private var horizontal: HorizontalAlignment {
        switch node["align"] as? String {
        case "center": return .center
        case "trailing": return .trailing
        default: return .leading
        }
    }

    private var textAlignment: TextAlignment {
        switch node["align"] as? String {
        case "center": return .center
        case "trailing": return .trailing
        default: return .leading
        }
    }

    private var font: Font {
        switch node["style"] as? String {
        case "title": return .title2
        case "headline": return .headline
        case "caption": return .caption
        case "number": return .system(size: 34, weight: .semibold, design: .rounded)
        default: return .body
        }
    }

    private var weight: Font.Weight? {
        switch node["weight"] as? String {
        case "medium": return .medium
        case "bold": return .bold
        case "regular": return .regular
        default: return nil
        }
    }

    private var value: Double {
        if let text = node["value"] as? String, text == "progress" { return context.progress }
        return min(1, max(0, number(node["value"]) ?? 0))
    }

    var body: some View {
        switch node["type"] as? String {
        case "text":
            Text(Bindings.apply(node["text"] as? String ?? "", values: context.values))
                .font(font)
                .fontWeight(weight)
                .foregroundColor(context.color(node, "color", default: "primary"))
                .multilineTextAlignment(textAlignment)
        case "ring":
            ring
        case "bar":
            bar
        case "icon":
            let symbol = node["symbol"] as? String ?? "drop"
            Image(systemName: symbol)
                .font(.system(size: number(node["size"]) ?? 20))
                .foregroundColor(context.color(node, "color", default: "primary"))
                .accessibilityLabel(symbol.replacingOccurrences(of: ".", with: " "))
        case "vstack":
            VStack(alignment: horizontal, spacing: number(node["spacing"]) ?? 8) {
                ForEach(Array(children.enumerated()), id: \.offset) { item in
                    NodeView(node: item.element, context: context)
                }
            }
        case "hstack":
            HStack(spacing: number(node["spacing"]) ?? 8) {
                ForEach(Array(children.enumerated()), id: \.offset) { item in
                    NodeView(node: item.element, context: context)
                }
            }
        case "spacer":
            Spacer(minLength: 0)
        case "button":
            let action = node["action"] as? String ?? ""
            context.makeButton(action, AnyView(NodeView(node: node["child"] as? [String: Any] ?? [:], context: context)))
        default:
            EmptyView()
        }
    }

    private var ring: some View {
        let thickness = number(node["thickness"]) ?? 10
        return ZStack {
            Circle()
                .inset(by: thickness / 2)
                .stroke(context.color(node, "track", default: "track"), lineWidth: thickness)
            Circle()
                .inset(by: thickness / 2)
                .trim(from: 0, to: value)
                .stroke(context.color(node, "color", default: "water"), style: StrokeStyle(lineWidth: thickness, lineCap: .round))
                .rotationEffect(.degrees(-90))
            if let child = node["child"] as? [String: Any] {
                NodeView(node: child, context: context)
            }
        }
        .frame(width: 96, height: 96)
        .accessibilityElement(children: .ignore)
        .accessibilityLabel(context.progressLabel)
    }

    private var bar: some View {
        let height = number(node["height"]) ?? 12
        return GeometryReader { proxy in
            ZStack(alignment: .leading) {
                Capsule().fill(context.color(node, "track", default: "track"))
                Capsule()
                    .fill(context.color(node, "color", default: "water"))
                    .frame(width: proxy.size.width * value)
            }
        }
        .frame(height: height)
        .accessibilityElement(children: .ignore)
        .accessibilityLabel(context.progressLabel)
    }
}
