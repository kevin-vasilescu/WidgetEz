import Foundation

public enum Units: String, Codable, Sendable {
    case metric
    case imperial
}

/// Unit conversion and display formatting. Volumes are whole millilitres.
public enum Volume {
    public static let mlPerFlOz = 29.5735295625

    /// Rounds to the nearest integer, halves going up.
    public static func halfUp(_ value: Double) -> Int {
        guard value.isFinite else { return 0 }
        return Int((value + 0.5).rounded(.down))
    }

    /// Converts US fluid ounces to whole millilitres, halves up.
    public static func mlFromFlOz(_ flOz: Double) -> Int {
        halfUp(flOz * mlPerFlOz)
    }

    public static func flOz(fromMl ml: Double) -> Double {
        ml / mlPerFlOz
    }

    private static func trimmed(whole: Int, frac: Int, digits: Int) -> String {
        guard frac != 0 else { return String(whole) }
        let raw = String(frac)
        var fraction = String(repeating: "0", count: max(0, digits - raw.count)) + raw
        while fraction.hasSuffix("0") { fraction.removeLast() }
        return "\(whole).\(fraction)"
    }

    /// Formats a volume, for example "800 ml", "1.23 L" or "8.5 fl oz".
    public static func format(_ ml: Double, units: Units) -> String {
        let whole = halfUp(ml)
        switch units {
        case .metric:
            if whole < 1000 { return "\(whole) ml" }
            let centiliters = (whole + 5) / 10
            return trimmed(whole: centiliters / 100, frac: centiliters % 100, digits: 2) + " L"
        case .imperial:
            let product = Double(whole) / mlPerFlOz * 10
            let guarded = (product * 1e9).rounded() / 1e9
            let tenths = halfUp(guarded)
            return trimmed(whole: tenths / 10, frac: tenths % 10, digits: 1) + " fl oz"
        }
    }
}
