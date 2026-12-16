import Foundation

/// A calendar day in the user's time zone, shifted by the configured day start hour.
public struct DayKey: Hashable, Comparable, Codable, CustomStringConvertible, Sendable {
    public let year: Int
    public let month: Int
    public let day: Int

    public init(year: Int, month: Int, day: Int) {
        self.year = year
        self.month = month
        self.day = day
    }

    public static func < (lhs: DayKey, rhs: DayKey) -> Bool {
        (lhs.year, lhs.month, lhs.day) < (rhs.year, rhs.month, rhs.day)
    }

    public var description: String {
        String(format: "%04d-%02d-%02d", year, month, day)
    }

    /// Moves by whole calendar days using component arithmetic, anchored at noon so DST cannot interfere.
    public func addingDays(_ days: Int, calendar: Calendar) -> DayKey {
        let parts = DateComponents(year: year, month: month, day: day, hour: 12)
        guard let noon = calendar.date(from: parts),
              let moved = calendar.date(byAdding: .day, value: days, to: noon) else { return self }
        let result = calendar.dateComponents([.year, .month, .day], from: moved)
        return DayKey(year: result.year ?? year, month: result.month ?? month, day: result.day ?? day)
    }

    /// Day key of an instant: local components, previous date when the hour is before `dayStartHour`.
    public static func of(_ date: Date, calendar: Calendar, dayStartHour: Int) -> DayKey {
        let parts = calendar.dateComponents([.year, .month, .day, .hour], from: date)
        let key = DayKey(year: parts.year ?? 1970, month: parts.month ?? 1, day: parts.day ?? 1)
        if (parts.hour ?? 0) < dayStartHour {
            return key.addingDays(-1, calendar: calendar)
        }
        return key
    }
}
