import XCTest
@testable import DropletCore

final class HydrationTests: XCTestCase {
    func testGoalVectors() throws {
        for row in try Support.rows("hydration_vectors.json", "goal") {
            let weight = row["weightKg"] as? Double ?? 0
            let minutes = row["activityMinutes"] as? Double ?? 0
            let expected = row["expected"] as? Int ?? -1
            XCTAssertEqual(try Hydration.goalMl(weightKg: weight, activityMinutes: minutes), expected)
        }
    }

    func testOverrideWins() throws {
        XCTAssertEqual(try Hydration.goalMl(weightKg: 70, override: 1800), 1800)
    }

    func testInvalidInputs() {
        for weight in [0, -5, 301, Double.nan] {
            XCTAssertThrowsError(try Hydration.goalMl(weightKg: weight))
        }
        XCTAssertThrowsError(try Hydration.goalMl(weightKg: 70, activityMinutes: -1))
        XCTAssertThrowsError(try Hydration.goalMl(weightKg: 70, activityMinutes: 601))
    }

    func testProgressVectors() throws {
        for row in try Support.rows("hydration_vectors.json", "progress") {
            let intake = row["intake"] as? Double ?? 0
            let goal = row["goal"] as? Double ?? 0
            XCTAssertEqual("\(Hydration.percent(intakeMl: intake, goalMl: goal))%", row["percent"] as? String)
            if let expected = row["progress"] as? Double {
                XCTAssertEqual(Hydration.progress(intakeMl: intake, goalMl: goal), expected, accuracy: 1e-9)
            }
            if let expected = row["remaining"] as? Double {
                XCTAssertEqual(Hydration.remaining(intakeMl: intake, goalMl: goal), expected, accuracy: 1e-9)
            }
        }
    }

    func testGoalIsMultipleOf50AcrossRange() throws {
        for kg in 30..<200 {
            let goal = try Hydration.goalMl(weightKg: Double(kg))
            XCTAssertEqual(goal % 50, 0)
            XCTAssertTrue((1000...6000).contains(goal))
        }
    }
}
