import Foundation

public struct SpecError: Equatable, Sendable {
    public let code: String
    public let path: String
    public let message: String
}

/// Validates parsed JSON (as produced by JSONSerialization) against widget spec v1.
/// Unknown keys are detected because validation does not go through Codable.
public enum SpecValidator {
    private static let tokens: Set<String> = [
        "primary", "secondary", "accent", "water", "success", "warning", "background", "surface", "track"
    ]
    private static let symbols: Set<String> = [
        "drop", "drop.fill", "flame.fill", "star.fill", "checkmark.circle.fill", "plus.circle.fill",
        "cup.and.saucer.fill", "figure.walk", "heart.fill", "sun.max.fill", "moon.fill", "bolt.fill"
    ]
    private static let actions: Set<String> = ["log_small", "log_glass", "log_large", "undo"]
    private static let bindings: Set<String> = ["intake", "goal", "remaining", "percent", "streak", "glasses"]
    private static let families: Set<String> = ["small", "medium", "large"]
    private static let styles: Set<String> = ["title", "headline", "body", "caption", "number"]
    private static let weights: Set<String> = ["regular", "medium", "bold"]
    private static let aligns: Set<String> = ["leading", "center", "trailing"]
    private static let topKeys: Set<String> = ["schema", "name", "family", "background", "root"]
    private static let nodeKeys: [String: Set<String>] = [
        "text": ["type", "text", "style", "color", "weight", "align"],
        "ring": ["type", "value", "thickness", "color", "track", "child"],
        "bar": ["type", "value", "height", "color", "track"],
        "icon": ["type", "symbol", "size", "color"],
        "vstack": ["type", "children", "spacing", "align"],
        "hstack": ["type", "children", "spacing", "align"],
        "spacer": ["type"],
        "button": ["type", "action", "child"]
    ]
    private static let maxErrors = 20
    private static let maxDepth = 4
    private static let maxNodes = 24

    private final class Context {
        var errors: [SpecError] = []
        var count = 0

        func add(_ code: String, _ path: String, _ message: String) {
            errors.append(SpecError(code: code, path: path, message: message))
        }
    }

    private static func join(_ path: String, _ key: String) -> String {
        path.isEmpty ? key : "\(path).\(key)"
    }

    private static func isBool(_ value: Any) -> Bool {
        guard let number = value as? NSNumber else { return false }
        return String(cString: number.objCType) == "c"
    }

    private static func number(_ value: Any) -> Double? {
        guard !isBool(value), let n = value as? NSNumber else { return nil }
        let d = n.doubleValue
        return d.isFinite ? d : nil
    }

    private static func isHex(_ text: String) -> Bool {
        guard text.hasPrefix("#"), text.count == 7 else { return false }
        return text.dropFirst().allSatisfy { $0.isASCII && $0.isHexDigit }
    }

    private static func color(_ ctx: Context, _ obj: [String: Any], _ key: String, _ path: String, required: Bool = false) {
        let here = join(path, key)
        guard let value = obj[key] else {
            if required { ctx.add("E_REQUIRED", here, "\(key) is required") }
            return
        }
        guard let text = value as? String else {
            ctx.add("E_TYPE", here, "color must be a string")
            return
        }
        if !tokens.contains(text) && !isHex(text) {
            ctx.add("E_COLOR", here, "color must be a token or #RRGGBB")
        }
    }

    private static func numeric(_ ctx: Context, _ obj: [String: Any], _ key: String, _ path: String, _ lo: Double, _ hi: Double) {
        guard let value = obj[key] else { return }
        let here = join(path, key)
        guard let d = number(value) else {
            ctx.add("E_TYPE", here, "\(key) must be a number")
            return
        }
        if d < lo || d > hi { ctx.add("E_RANGE", here, "\(key) out of range") }
    }

    private static func enumeration(_ ctx: Context, _ obj: [String: Any], _ key: String, _ path: String, _ allowed: Set<String>) {
        guard let value = obj[key] else { return }
        let here = join(path, key)
        guard let text = value as? String else {
            ctx.add("E_TYPE", here, "\(key) must be a string")
            return
        }
        if !allowed.contains(text) { ctx.add("E_RANGE", here, "\(key) is not allowed") }
    }

    private static func checkValue(_ ctx: Context, _ obj: [String: Any], _ path: String) {
        let here = join(path, "value")
        guard let value = obj["value"] else {
            ctx.add("E_REQUIRED", here, "value is required")
            return
        }
        if let text = value as? String {
            if text != "progress" { ctx.add("E_RANGE", here, "value must be progress or 0 to 1") }
        } else if let d = number(value) {
            if d < 0 || d > 1 { ctx.add("E_RANGE", here, "value must be between 0 and 1") }
        } else {
            ctx.add("E_TYPE", here, "value must be a string or a number")
        }
    }

    private static func checkText(_ ctx: Context, _ obj: [String: Any], _ path: String) {
        let here = join(path, "text")
        guard let value = obj["text"] else {
            ctx.add("E_REQUIRED", here, "text is required")
            return
        }
        guard let text = value as? String else {
            ctx.add("E_TYPE", here, "text must be a string")
            return
        }
        if text.unicodeScalars.count > 60 { ctx.add("E_TEXT_LENGTH", here, "text is longer than 60 characters") }
        guard let regex = try? NSRegularExpression(pattern: "\\{\\{([^{}]*)\\}\\}") else { return }
        let whole = NSRange(text.startIndex..., in: text)
        for match in regex.matches(in: text, range: whole) {
            guard let range = Range(match.range(at: 1), in: text) else { continue }
            if !bindings.contains(String(text[range])) {
                ctx.add("E_BINDING", here, "unknown binding")
                break
            }
        }
    }

    private static func checkChild(_ ctx: Context, _ obj: [String: Any], _ path: String, _ depth: Int, required: Bool) {
        let here = join(path, "child")
        if let child = obj["child"] {
            checkNode(ctx, child, here, depth + 1)
        } else if required {
            ctx.add("E_REQUIRED", here, "child is required")
        }
    }

    private static func checkStack(_ ctx: Context, _ obj: [String: Any], _ path: String, _ depth: Int) {
        let here = join(path, "children")
        if let raw = obj["children"] {
            if let children = raw as? [Any] {
                if children.isEmpty || children.count > 8 {
                    ctx.add("E_RANGE", here, "children must contain 1 to 8 nodes")
                }
                for (index, item) in children.enumerated() {
                    checkNode(ctx, item, "\(here)[\(index)]", depth + 1)
                }
            } else {
                ctx.add("E_TYPE", here, "children must be an array")
            }
        } else {
            ctx.add("E_REQUIRED", here, "children is required")
        }
        numeric(ctx, obj, "spacing", path, 0, 32)
        enumeration(ctx, obj, "align", path, aligns)
    }

    private static func checkNode(_ ctx: Context, _ node: Any, _ path: String, _ depth: Int) {
        ctx.count += 1
        guard let obj = node as? [String: Any] else {
            ctx.add("E_TYPE", path, "node must be an object")
            return
        }
        if depth > maxDepth {
            ctx.add("E_DEPTH", path, "nesting is too deep")
            return
        }
        guard let rawType = obj["type"] else {
            ctx.add("E_REQUIRED", join(path, "type"), "type is required")
            return
        }
        guard let kind = rawType as? String, let allowed = nodeKeys[kind] else {
            ctx.add("E_UNKNOWN_TYPE", join(path, "type"), "unknown node type")
            return
        }
        for key in obj.keys where !allowed.contains(key) {
            ctx.add("E_UNKNOWN_KEY", join(path, key), "unknown key")
        }
        switch kind {
        case "text":
            checkText(ctx, obj, path)
            enumeration(ctx, obj, "style", path, styles)
            enumeration(ctx, obj, "weight", path, weights)
            enumeration(ctx, obj, "align", path, aligns)
            color(ctx, obj, "color", path)
        case "ring", "bar":
            checkValue(ctx, obj, path)
            if kind == "ring" {
                numeric(ctx, obj, "thickness", path, 2, 24)
                checkChild(ctx, obj, path, depth, required: false)
            } else {
                numeric(ctx, obj, "height", path, 4, 40)
            }
            color(ctx, obj, "color", path)
            color(ctx, obj, "track", path)
        case "icon":
            let here = join(path, "symbol")
            if let symbol = obj["symbol"] {
                if let text = symbol as? String, symbols.contains(text) {} else {
                    ctx.add("E_SYMBOL", here, "symbol is not in the allow-list")
                }
            } else {
                ctx.add("E_REQUIRED", here, "symbol is required")
            }
            numeric(ctx, obj, "size", path, 8, 64)
            color(ctx, obj, "color", path)
        case "vstack", "hstack":
            checkStack(ctx, obj, path, depth)
        case "button":
            let here = join(path, "action")
            if let action = obj["action"] {
                if let text = action as? String, actions.contains(text) {} else {
                    ctx.add("E_ACTION", here, "action is not in the allow-list")
                }
            } else {
                ctx.add("E_REQUIRED", here, "action is required")
            }
            checkChild(ctx, obj, path, depth, required: true)
        default:
            break
        }
    }

    /// Returns at most 20 errors sorted by (path, code). An empty array means the spec is valid.
    public static func validate(_ spec: Any) -> [SpecError] {
        let ctx = Context()
        guard let obj = spec as? [String: Any] else {
            return [SpecError(code: "E_TYPE", path: "$", message: "spec must be an object")]
        }
        for key in obj.keys where !topKeys.contains(key) {
            ctx.add("E_UNKNOWN_KEY", key, "unknown key")
        }
        if let schema = obj["schema"] {
            if let d = number(schema), d == 1 {} else {
                ctx.add("E_SCHEMA_VERSION", "schema", "only schema version 1 is supported")
            }
        } else {
            ctx.add("E_REQUIRED", "schema", "schema is required")
        }
        if let name = obj["name"] {
            if let text = name as? String {
                let length = text.unicodeScalars.count
                if length < 1 || length > 40 { ctx.add("E_TEXT_LENGTH", "name", "name must be 1 to 40 characters") }
            } else {
                ctx.add("E_TYPE", "name", "name must be a string")
            }
        } else {
            ctx.add("E_REQUIRED", "name", "name is required")
        }
        if let family = obj["family"] {
            if let text = family as? String, families.contains(text) {} else {
                ctx.add("E_FAMILY", "family", "family must be small, medium or large")
            }
        } else {
            ctx.add("E_REQUIRED", "family", "family is required")
        }
        color(ctx, obj, "background", "", required: true)
        if let root = obj["root"] {
            checkNode(ctx, root, "root", 1)
            if ctx.count > maxNodes { ctx.add("E_COUNT", "root", "more than 24 nodes") }
        } else {
            ctx.add("E_REQUIRED", "root", "root is required")
        }
        let sorted = ctx.errors.sorted { lhs, rhs in
            if lhs.path != rhs.path {
                return Array(lhs.path.utf8).lexicographicallyPrecedes(Array(rhs.path.utf8))
            }
            return Array(lhs.code.utf8).lexicographicallyPrecedes(Array(rhs.code.utf8))
        }
        return Array(sorted.prefix(maxErrors))
    }
}
