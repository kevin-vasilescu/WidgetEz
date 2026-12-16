import XCTest
@testable import DropletCore

final class DayKeyTests: XCTestCase {
    private let newYork = Support.calendar("America/New_York")

    private func key(_ iso: String, hour: Int = 4, calendar: Calendar? = nil) -> String {
        DayKey.of(Support.instant(iso), calendar: calendar ?? newYork, dayStartHour: hour).description
    }

    func testBoundaryAtFourAm() {
        // New York is UTC-4 on 2025-03-10 (EDT), so 03:59 local is 07:59Z.
        XCTAssertEqual(key("2025-03-10T07:59:00Z"), "2025-03-09")
        XCTAssertEqual(key("2025-03-10T08:00:00Z"), "2025-03-10")
        XCTAssertEqual(key("2025-03-10T04:00:00Z"), "2025-03-09")
        XCTAssertEqual(key("2025-03-11T03:59:00Z"), "2025-03-10")
    }

    func testSpringForward() {
        // 03:30 EDT on 2025-03-09 is 07:30Z; 04:00 EDT is 08:00Z.
        XCTAssertEqual(key("2025-03-09T07:30:00Z"), "2025-03-08")
        XCTAssertEqual(key("2025-03-09T08:00:00Z"), "2025-03-09")
    }

    func testFallBackBothOneThirtyInstants() {
        // 01:30 EDT is 05:30Z and 01:30 EST is 06:30Z on 2025-11-02.
        XCTAssertEqual(key("2025-11-02T05:30:00Z"), "2025-11-01")
        XCTAssertEqual(key("2025-11-02T06:30:00Z"), "2025-11-01")
    }

    func testDayStartZeroIsPlainDate() {
        XCTAssertEqual(key("2025-03-10T04:00:00Z", hour: 0), "2025-03-10")
    }

    func testHalfHourZone() {
        let kolkata = Support.calendar("Asia/Kolkata")
        // 2025-03-10T22:29Z is 03:59 IST on 03-11, so the day is 03-10; one minute later is 04:00 IST.
        XCTAssertEqual(key("2025-03-10T22:29:00Z", calendar: kolkata), "2025-03-10")
        XCTAssertEqual(key("2025-03-10T22:30:00Z", calendar: kolkata), "2025-03-11")
    }

    func testAddingDaysCrossesMonth() {
        let utc = Support.calendar("UTC")
        XCTAssertEqual(DayKey(year: 2025, month: 3, day: 1).addingDays(-1, calendar: utc).description, "2025-02-28")
    }
}
