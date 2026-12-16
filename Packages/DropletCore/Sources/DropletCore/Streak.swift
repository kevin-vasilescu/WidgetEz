import Foundation

public struct StreakResult: Equatable, Sendable {
    public let current: Int
    public let best: Int
}

public enum Streak {
    /// Sums entry amounts per day key.
    public static func dailyTotals(entries: [Entry], calendar: Calendar, dayStartHour: Int) -> [DayKey: Int] {
        var totals: [DayKey: Int] = [:]
        for entry in entries {
            let key = DayKey.of(entry.timestamp, calendar: calendar, dayStartHour: dayStartHour)
            totals[key, default: 0] += entry.amountMl
        }
        return totals
    }

    private static func isMet(_ totals: [DayKey: Int], _ key: DayKey, goal: Int) -> Bool {
        guard let total = totals[key] else { return false }
        return Double(total) >= Double(goal) - 1e-9
    }

    /// Current streak ends today when today is met, otherwise yesterday. Best is the longest met run.
    public static func compute(totals: [DayKey: Int], goal: Int, today: DayKey, calendar: Calendar) -> StreakResult {
        var cursor = isMet(totals, today, goal: goal) ? today : today.addingDays(-1, calendar: calendar)
        var current = 0
        while isMet(totals, cursor, goal: goal) {
            current += 1
            cursor = cursor.addingDays(-1, calendar: calendar)
        }
        let metDays = totals.keys.filter { isMet(totals, $0, goal: goal) }.sorted()
        var best = 0
        var run = 0
        var previous: DayKey?
        for day in metDays {
            if let previous, previous.addingDays(1, calendar: calendar) == day {
                run += 1
            } else {
                run = 1
            }
            best = max(best, run)
            previous = day
        }
        return StreakResult(current: current, best: best)
    }
}
