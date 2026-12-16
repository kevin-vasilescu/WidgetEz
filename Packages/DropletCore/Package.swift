// swift-tools-version:5.9
import PackageDescription

let package = Package(
    name: "DropletCore",
    platforms: [.macOS(.v14)],
    products: [
        .library(name: "DropletCore", targets: ["DropletCore"]),
        .library(name: "DropletUI", targets: ["DropletUI"])
    ],
    targets: [
        .target(name: "DropletCore"),
        .target(name: "DropletUI", dependencies: ["DropletCore"]),
        .testTarget(name: "DropletCoreTests", dependencies: ["DropletCore"]),
        .testTarget(name: "DropletUITests", dependencies: ["DropletUI", "DropletCore"])
    ]
)
