import XCTest
@testable import DropletCore

final class ReminderTests: XCTestCase {
    private let utc = Support.calendar("UTC")
    private let start = ClockTime(hour: 7, minute: 0)
    private let end = ClockTime(hour: 23, minute: 0)

    private func next(_ time: String, intake: Int, goal: Int = 2450) -> String? {
        let now = Support.instant("2025-03-10T\(time):00Z")
        guard let date = ReminderPlanner.next(
            now: now, intakeMl: intake, goalMl: goal, glassMl: 250,
            wakeStart: start, wakeEnd: end, calendar: utc
        ) else { return nil }
        let parts = utc.dateComponents([.hour, .minute], from: date)
        return String(format: "%02d:%02d", parts.hour ?? -1, parts.minute ?? -1)
    }

    func testAfternoonPacing() {
        // remaining 1650, 9 h left, 183.333 ml/h, 250 / 183.333 * 60 = 81.8 -> 82 min -> 15:22.
        XCTAssertEqual(next("14:00", intake: 800), "15:22")
    }

    func testBeforeWakeStart() {
        // effective now 07:00, 16 h left, 153.125 ml/h, 97.96 -> 98 min -> 08:38.
        XCTAssertEqual(next("06:00", intake: 0), "08:38")
    }

    func testIntervalClampedToMaximum() {
        // remaining 50, raw interval 2700 min, clamped to 180 -> 17:00.
        XCTAssertEqual(next("14:00", intake: 2400), "17:00")
    }

    func testIntervalClampedToMinimum() {
        // remaining 1000 at 22:00: raw 15 min, clamped to 30 -> 22:30.
        XCTAssertEqual(next("22:00", intake: 1450), "22:30")
    }

    func testNextAfterWakeEndIsNone() {
        XCTAssertNil(next("22:45", intake: 1450))
    }

    func testGoalMetOrNightIsNone() {
        XCTAssertNil(next("14:00", intake: 2450))
        XCTAssertNil(next("14:00", intake: 3000))
        XCTAssertNil(next("23:00", intake: 0))
    }
}
