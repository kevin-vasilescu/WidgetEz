import XCTest
@testable import DropletCore

final class StreakTests: XCTestCase {
    private let utc = Support.calendar("UTC")

    private func totals(today: Int) -> [DayKey: Int] {
        [
            DayKey(year: 2025, month: 3, day: 5): 2100,
            DayKey(year: 2025, month: 3, day: 6): 2000,
            DayKey(year: 2025, month: 3, day: 7): 1999,
            DayKey(year: 2025, month: 3, day: 8): 2500,
            DayKey(year: 2025, month: 3, day: 9): 2000,
            DayKey(year: 2025, month: 3, day: 10): today
        ]
    }

    private let today = DayKey(year: 2025, month: 3, day: 10)

    func testTodayNotMetDoesNotBreakStreak() {
        // 03-08 and 03-09 are met, 03-07 is 1 short: current 2; best run is also 2.
        let result = Streak.compute(totals: totals(today: 500), goal: 2000, today: today, calendar: utc)
        XCTAssertEqual(result, StreakResult(current: 2, best: 2))
    }

    func testTodayMetExtendsStreak() {
        let result = Streak.compute(totals: totals(today: 2000), goal: 2000, today: today, calendar: utc)
        XCTAssertEqual(result, StreakResult(current: 3, best: 3))
    }

    func testEmptyLog() {
        let result = Streak.compute(totals: [:], goal: 2000, today: today, calendar: utc)
        XCTAssertEqual(result, StreakResult(current: 0, best: 0))
    }

    func testMissingDayBreaksRun() {
        var data = totals(today: 500)
        data[DayKey(year: 2025, month: 3, day: 9)] = nil
        let result = Streak.compute(totals: data, goal: 2000, today: today, calendar: utc)
        XCTAssertEqual(result.current, 0)
        XCTAssertEqual(result.best, 2)
    }

    func testDailyTotalsGroupsByDayKey() throws {
        let now = Support.instant("2025-03-10T12:00:00Z")
        let early = try Entry(timestamp: Support.instant("2025-03-10T03:00:00Z"), amountMl: 200, now: now)
        let later = try Entry(timestamp: Support.instant("2025-03-10T05:00:00Z"), amountMl: 300, now: now)
        let grouped = Streak.dailyTotals(entries: [early, later], calendar: utc, dayStartHour: 4)
        XCTAssertEqual(grouped[DayKey(year: 2025, month: 3, day: 9)], 200)
        XCTAssertEqual(grouped[DayKey(year: 2025, month: 3, day: 10)], 300)
    }
}
