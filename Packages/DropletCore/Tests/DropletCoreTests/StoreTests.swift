import XCTest
@testable import DropletCore

final class StoreTests: XCTestCase {
    private var directory = URL(fileURLWithPath: NSTemporaryDirectory())
    private let now = Support.instant("2025-03-10T12:00:00Z")

    override func setUpWithError() throws {
        directory = FileManager.default.temporaryDirectory.appendingPathComponent(UUID().uuidString)
        try FileManager.default.createDirectory(at: directory, withIntermediateDirectories: true)
    }

    override func tearDownWithError() throws {
        try? FileManager.default.removeItem(at: directory)
    }

    private func entry(_ iso: String, _ amount: Int, id: String = UUID().uuidString) throws -> Entry {
        try Entry(id: id, timestamp: Support.instant(iso), amountMl: amount, now: now)
    }

    func testMissingFileIsEmpty() {
        XCTAssertEqual(FileStore(directory: directory).load(), [])
    }

    func testAddAndLoadRoundTrip() throws {
        let store = FileStore(directory: directory)
        let first = try entry("2025-03-10T08:00:00Z", 250)
        let second = try entry("2025-03-10T09:00:00Z", 500)
        try store.add(first)
        try store.add(second)
        XCTAssertEqual(store.load(), [first, second])
        XCTAssertEqual(Totals.sum(store.load()), 750)
    }

    func testUndoRemovesLatestAndRestoresPreviousTotal() throws {
        let store = FileStore(directory: directory)
        try store.add(try entry("2025-03-10T08:00:00Z", 250))
        let before = Totals.sum(store.load())
        let latest = try entry("2025-03-10T09:00:00Z", 500)
        try store.add(latest)
        XCTAssertEqual(try store.undo(), latest)
        XCTAssertEqual(Totals.sum(store.load()), before)
    }

    func testUndoTieBreaksOnId() throws {
        let store = FileStore(directory: directory)
        let low = try entry("2025-03-10T08:00:00Z", 100, id: "a")
        let high = try entry("2025-03-10T08:00:00Z", 200, id: "b")
        try store.add(low)
        try store.add(high)
        XCTAssertEqual(try store.undo(), high)
    }

    func testUndoOnEmptyLogIsNil() throws {
        XCTAssertNil(try FileStore(directory: directory).undo())
    }

    func testCorruptFileIsMovedAside() throws {
        let file = directory.appendingPathComponent("entries.json")
        try Data("not json".utf8).write(to: file)
        let store = FileStore(directory: directory)
        XCTAssertEqual(store.load(), [])
        XCTAssertTrue(FileManager.default.fileExists(atPath: directory.appendingPathComponent("entries.corrupt-1.json").path))
        try Data("still bad".utf8).write(to: file)
        XCTAssertEqual(store.load(), [])
        XCTAssertTrue(FileManager.default.fileExists(atPath: directory.appendingPathComponent("entries.corrupt-2.json").path))
    }

    func testEntryValidation() {
        XCTAssertThrowsError(try Entry(timestamp: now, amountMl: 0, now: now))
        XCTAssertThrowsError(try Entry(timestamp: now, amountMl: 2001, now: now))
        XCTAssertThrowsError(try Entry(timestamp: now.addingTimeInterval(301), amountMl: 100, now: now))
        XCTAssertNoThrow(try Entry(timestamp: now.addingTimeInterval(300), amountMl: 2000, now: now))
    }
}
