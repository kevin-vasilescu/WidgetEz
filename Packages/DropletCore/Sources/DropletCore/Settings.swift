import Foundation

/// User settings, stored as JSON with a schema version.
public struct Settings: Codable, Equatable, Sendable {
    public static let currentSchema = 1

    public var schemaVersion = Settings.currentSchema
    public var weightKg = 70.0
    public var activityMinutes = 0.0
    public var goalOverrideMl: Int?
    public var units = Units.metric
    public var glassSmallMl = 150
    public var glassMediumMl = 250
    public var glassLargeMl = 500
    public var dayStartHour = 4
    public var wakeStartMinutes = 7 * 60
    public var wakeEndMinutes = 23 * 60
    public var remindersEnabled = false

    public init() {}

    public enum ValidationError: Error, Equatable {
        case weight
        case activity
        case goalOverride
        case glassSize
        case dayStartHour
        case wakeWindow
    }

    public var wakeStart: ClockTime { ClockTime(hour: wakeStartMinutes / 60, minute: wakeStartMinutes % 60) }
    public var wakeEnd: ClockTime { ClockTime(hour: wakeEndMinutes / 60, minute: wakeEndMinutes % 60) }

    /// Throws the first problem found. Ranges follow the spec.
    public func validate() throws {
        guard weightKg.isFinite, weightKg > 0, weightKg <= 300 else { throw ValidationError.weight }
        guard activityMinutes.isFinite, activityMinutes >= 0, activityMinutes <= 600 else {
            throw ValidationError.activity
        }
        if let goalOverrideMl, !(500...6000).contains(goalOverrideMl) { throw ValidationError.goalOverride }
        for glass in [glassSmallMl, glassMediumMl, glassLargeMl] where !(50...1000).contains(glass) {
            throw ValidationError.glassSize
        }
        guard (0...23).contains(dayStartHour) else { throw ValidationError.dayStartHour }
        guard wakeStartMinutes >= 0, wakeEndMinutes <= 24 * 60 - 1, wakeStartMinutes < wakeEndMinutes else {
            throw ValidationError.wakeWindow
        }
    }

    /// The daily goal for these settings.
    public func goalMl() throws -> Int {
        try Hydration.goalMl(weightKg: weightKg, activityMinutes: activityMinutes, override: goalOverrideMl)
    }
}
