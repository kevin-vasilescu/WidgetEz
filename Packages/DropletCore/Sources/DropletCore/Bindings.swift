import Foundation

/// Snapshot of the day used to resolve widget text bindings.
public struct DayState: Equatable, Sendable {
    public let intakeMl: Int
    public let goalMl: Int
    public let streak: Int
    public let glasses: Int

    public init(intakeMl: Int, goalMl: Int, streak: Int, glasses: Int) {
        self.intakeMl = intakeMl
        self.goalMl = goalMl
        self.streak = streak
        self.glasses = glasses
    }
}

public enum Bindings {
    /// Display strings for every allowed binding.
    public static func resolve(_ state: DayState, units: Units) -> [String: String] {
        let intake = Double(state.intakeMl)
        let goal = Double(state.goalMl)
        return [
            "intake": Volume.format(intake, units: units),
            "goal": Volume.format(goal, units: units),
            "remaining": Volume.format(Hydration.remaining(intakeMl: intake, goalMl: goal), units: units),
            "percent": "\(Hydration.percent(intakeMl: intake, goalMl: goal))%",
            "streak": String(state.streak),
            "glasses": String(state.glasses)
        ]
    }

    /// Replaces each {{name}} placeholder with its resolved value.
    public static func apply(_ text: String, values: [String: String]) -> String {
        var result = text
        for (name, value) in values {
            result = result.replacingOccurrences(of: "{{\(name)}}", with: value)
        }
        return result
    }
}
