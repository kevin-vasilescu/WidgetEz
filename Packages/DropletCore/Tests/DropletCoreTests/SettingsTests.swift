import XCTest
@testable import DropletCore

final class SettingsTests: XCTestCase {
    func testDefaults() throws {
        let settings = Settings()
        XCTAssertEqual(settings.weightKg, 70)
        XCTAssertEqual(settings.glassMediumMl, 250)
        XCTAssertEqual(settings.dayStartHour, 4)
        XCTAssertFalse(settings.remindersEnabled)
        XCTAssertEqual(settings.wakeStart, ClockTime(hour: 7, minute: 0))
        XCTAssertEqual(settings.wakeEnd, ClockTime(hour: 23, minute: 0))
        XCTAssertNoThrow(try settings.validate())
        XCTAssertEqual(try settings.goalMl(), 2450)
    }

    func testOverrideWinsInGoal() throws {
        var settings = Settings()
        settings.goalOverrideMl = 1800
        XCTAssertEqual(try settings.goalMl(), 1800)
    }

    func testValidationRanges() {
        var settings = Settings()
        settings.glassSmallMl = 49
        XCTAssertThrowsError(try settings.validate())
        settings = Settings()
        settings.dayStartHour = 24
        XCTAssertThrowsError(try settings.validate())
        settings = Settings()
        settings.wakeStartMinutes = 23 * 60
        XCTAssertThrowsError(try settings.validate())
        settings = Settings()
        settings.goalOverrideMl = 499
        XCTAssertThrowsError(try settings.validate())
    }

    func testFileRoundTripAndInvalidFallsBackToDefaults() throws {
        let dir = FileManager.default.temporaryDirectory.appendingPathComponent(UUID().uuidString)
        defer { try? FileManager.default.removeItem(at: dir) }
        let store = FileSettingsStore(directory: dir)
        XCTAssertEqual(store.load(), Settings())
        var settings = Settings()
        settings.weightKg = 82.5
        settings.units = .imperial
        try store.save(settings)
        XCTAssertEqual(store.load(), settings)
        settings.weightKg = 0
        XCTAssertThrowsError(try store.save(settings))
    }
}
