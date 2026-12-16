import XCTest
import SwiftUI
@testable import DropletUI
import DropletCore

@MainActor
final class RendererTests: XCTestCase {
    private var presetsDirectory: URL {
        var url = URL(fileURLWithPath: #filePath)
        for _ in 0..<5 { url.deleteLastPathComponent() }
        return url.appendingPathComponent("spec/presets")
    }

    private func presets() throws -> [(String, [String: Any])] {
        let names = try FileManager.default.contentsOfDirectory(atPath: presetsDirectory.path)
            .filter { $0.hasSuffix(".json") }.sorted()
        return try names.map { name in
            let data = try Data(contentsOf: presetsDirectory.appendingPathComponent(name))
            let object = try JSONSerialization.jsonObject(with: data) as? [String: Any] ?? [:]
            return (name, object)
        }
    }

    func testEveryPresetRendersANonEmptyImage() throws {
        let loaded = try presets()
        XCTAssertEqual(loaded.count, 6)
        let state = DayState(intakeMl: 1225, goalMl: 2450, streak: 2, glasses: 5)
        for (name, spec) in loaded {
            let view = SpecRenderer(spec: spec, state: state, units: .metric)
                .frame(width: 364, height: 382)
            let renderer = ImageRenderer(content: view)
            XCTAssertNotNil(renderer.cgImage, name)
        }
    }

    func testThemeTokensMatchPreviewPalette() {
        XCTAssertEqual(Theme.hex(for: "water", scheme: .light), "#0369A1")
        XCTAssertEqual(Theme.hex(for: "water", scheme: .dark), "#7DD3FC")
        XCTAssertEqual(Theme.hex(for: "#aabbcc", scheme: .light), "#AABBCC")
    }
}
