import XCTest
@testable import DropletCore

final class BindingsTests: XCTestCase {
    private let state = DayState(intakeMl: 1225, goalMl: 2450, streak: 2, glasses: 5)

    func testMetric() {
        let values = Bindings.resolve(state, units: .metric)
        XCTAssertEqual(values["intake"], "1.23 L")
        XCTAssertEqual(values["goal"], "2.45 L")
        XCTAssertEqual(values["remaining"], "1.23 L")
        XCTAssertEqual(values["percent"], "50%")
        XCTAssertEqual(values["streak"], "2")
        XCTAssertEqual(values["glasses"], "5")
    }

    func testImperial() {
        let values = Bindings.resolve(state, units: .imperial)
        XCTAssertEqual(values["intake"], "41.4 fl oz")
        XCTAssertEqual(values["goal"], "82.8 fl oz")
    }

    func testApply() {
        let values = Bindings.resolve(state, units: .metric)
        XCTAssertEqual(Bindings.apply("{{percent}} of {{goal}}", values: values), "50% of 2.45 L")
    }
}
