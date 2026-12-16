import Foundation

public enum HydrationError: Error, Equatable {
    case invalidWeight
    case invalidActivity
    case invalidOverride
}

/// Goal and progress math. All functions are pure.
public enum Hydration {
    /// Daily goal in ml: a multiple of 50 clamped to 1000...6000, or the override when set.
    public static func goalMl(weightKg: Double, activityMinutes: Double = 0, override: Int? = nil) throws -> Int {
        if let override {
            guard (500...6000).contains(override) else { throw HydrationError.invalidOverride }
            return override
        }
        guard weightKg.isFinite, weightKg > 0, weightKg <= 300 else { throw HydrationError.invalidWeight }
        guard activityMinutes.isFinite, activityMinutes >= 0, activityMinutes <= 600 else {
            throw HydrationError.invalidActivity
        }
        let raw = weightKg * 35 + activityMinutes * 12
        let guarded = ((raw / 50) * 1e9).rounded() / 1e9
        let rounded = Int(guarded.rounded(.up)) * 50
        return min(6000, max(1000, rounded))
    }

    /// intake / goal capped to 0...1; 0 when the goal is not positive.
    public static func progress(intakeMl: Double, goalMl: Double) -> Double {
        guard goalMl > 0 else { return 0 }
        return min(1, max(0, intakeMl / goalMl))
    }

    /// Uncapped percentage, rounded half up after rounding to 9 decimals.
    public static func percent(intakeMl: Double, goalMl: Double) -> Int {
        guard goalMl > 0 else { return 0 }
        let value = intakeMl / goalMl * 100
        return Volume.halfUp((value * 1e9).rounded() / 1e9)
    }

    public static func remaining(intakeMl: Double, goalMl: Double) -> Double {
        max(0, goalMl - intakeMl)
    }
}
