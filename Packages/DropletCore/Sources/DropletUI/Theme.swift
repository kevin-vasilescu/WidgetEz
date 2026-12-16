import SwiftUI

/// Token palettes. The values match the preview renderer so previews and the app agree.
public enum Theme {
    private static let light: [String: String] = [
        "background": "#FFFFFF", "surface": "#F3F4F6", "primary": "#111827",
        "secondary": "#4B5563", "accent": "#1D4ED8", "water": "#0369A1",
        "success": "#15803D", "warning": "#B45309", "track": "#D1D5DB"
    ]
    private static let dark: [String: String] = [
        "background": "#0B1220", "surface": "#1F2937", "primary": "#F9FAFB",
        "secondary": "#D1D5DB", "accent": "#93C5FD", "water": "#7DD3FC",
        "success": "#86EFAC", "warning": "#FCD34D", "track": "#4B5563"
    ]

    /// The #RRGGBB string for a token or a hex value.
    public static func hex(for value: String, scheme: ColorScheme) -> String {
        let palette = scheme == .dark ? dark : light
        return (palette[value] ?? value).uppercased()
    }

    public static func color(_ value: String, scheme: ColorScheme) -> Color {
        let text = hex(for: value, scheme: scheme)
        guard text.hasPrefix("#"), text.count == 7, let rgb = UInt32(text.dropFirst(), radix: 16) else {
            return .primary
        }
        return Color(
            .sRGB,
            red: Double((rgb >> 16) & 0xFF) / 255,
            green: Double((rgb >> 8) & 0xFF) / 255,
            blue: Double(rgb & 0xFF) / 255,
            opacity: 1
        )
    }
}
