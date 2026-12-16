import XCTest
@testable import DropletCore

final class VolumeTests: XCTestCase {
    func testOzToMl() throws {
        for row in try Support.rows("hydration_vectors.json", "ozToMl") {
            XCTAssertEqual(Volume.mlFromFlOz(row["floz"] as? Double ?? 0), row["expected"] as? Int)
        }
    }

    func testMlToFlOz() {
        XCTAssertEqual(Volume.flOz(fromMl: 250), 8.4535, accuracy: 1e-3)
    }

    func testFormatMetric() throws {
        for row in try Support.rows("hydration_vectors.json", "formatMetric") {
            XCTAssertEqual(Volume.format(row["ml"] as? Double ?? 0, units: .metric), row["expected"] as? String)
        }
    }

    func testFormatImperial() throws {
        for row in try Support.rows("hydration_vectors.json", "formatImperial") {
            XCTAssertEqual(Volume.format(row["ml"] as? Double ?? 0, units: .imperial), row["expected"] as? String)
        }
    }

    func testRoundsBeforeLiterThreshold() {
        XCTAssertEqual(Volume.format(999.5, units: .metric), "1 L")
    }
}
