import XCTest
@testable import DropletCore

final class SpecValidatorTests: XCTestCase {
    func testSharedVectors() throws {
        let cases = try Support.rows("vectors.json", "cases")
        XCTAssertGreaterThanOrEqual(cases.count, 30)
        for item in cases {
            let name = item["name"] as? String ?? "?"
            let expected = (item["errors"] as? [[String]] ?? []).map { [$0[0], $0[1]] }
            let got = SpecValidator.validate(item["spec"] as Any).map { [$0.code, $0.path] }
            XCTAssertEqual(got, expected, "vector \(name)")
        }
    }

    func testPresetsAreValid() throws {
        let dir = Support.repoRoot.appendingPathComponent("spec/presets")
        let files = try FileManager.default.contentsOfDirectory(atPath: dir.path).filter { $0.hasSuffix(".json") }
        XCTAssertEqual(files.count, 6)
        for file in files {
            let data = try Data(contentsOf: dir.appendingPathComponent(file))
            let object = try JSONSerialization.jsonObject(with: data)
            XCTAssertEqual(SpecValidator.validate(object), [], file)
        }
    }

    func testNonObjectNeverCrashes() {
        for junk: Any in [NSNull(), 1, "x", [Any](), ["root": [Any]()]] {
            XCTAssertFalse(SpecValidator.validate(junk).isEmpty)
        }
    }
}
