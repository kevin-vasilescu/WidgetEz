import Foundation

public struct ClockTime: Equatable, Sendable {
    public let hour: Int
    public let minute: Int

    public init(hour: Int, minute: Int) {
        self.hour = hour
        self.minute = minute
    }
}

public enum ReminderPlanner {
    /// The next reminder time, or nil when the goal is met, the wake window is over, or the next slot falls after it.
    public static func next(
        now: Date,
        intakeMl: Int,
        goalMl: Int,
        glassMl: Int,
        wakeStart: ClockTime,
        wakeEnd: ClockTime,
        calendar: Calendar
    ) -> Date? {
        let remaining = goalMl - intakeMl
        guard remaining > 0, glassMl > 0 else { return nil }
        guard let start = calendar.date(bySettingHour: wakeStart.hour, minute: wakeStart.minute, second: 0, of: now),
              let end = calendar.date(bySettingHour: wakeEnd.hour, minute: wakeEnd.minute, second: 0, of: now),
              now < end else { return nil }
        let effectiveNow = max(now, start)
        let hoursLeft = end.timeIntervalSince(effectiveNow) / 3600
        guard hoursLeft > 0 else { return nil }
        let rate = Double(remaining) / hoursLeft
        let rawMinutes = Volume.halfUp(Double(glassMl) / rate * 60)
        let minutes = min(180, max(30, rawMinutes))
        let candidate = effectiveNow.addingTimeInterval(Double(minutes) * 60)
        return candidate > end ? nil : candidate
    }
}
