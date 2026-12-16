import Foundation

private struct EntryFile: Codable {
    var schemaVersion: Int
    var entries: [Entry]
}

/// JSON-file store with atomic writes. Shared between the app and the widget through one directory.
public final class FileStore: EntryStore, @unchecked Sendable {
    public static let schemaVersion = 1

    private let directory: URL
    private let fileManager: FileManager
    private let lock = NSLock()

    public init(directory: URL, fileManager: FileManager = .default) {
        self.directory = directory
        self.fileManager = fileManager
    }

    private var fileURL: URL { directory.appendingPathComponent("entries.json") }

    private func makeDecoder() -> JSONDecoder {
        let decoder = JSONDecoder()
        decoder.dateDecodingStrategy = .iso8601
        return decoder
    }

    private func makeEncoder() -> JSONEncoder {
        let encoder = JSONEncoder()
        encoder.dateEncodingStrategy = .iso8601
        encoder.outputFormatting = [.prettyPrinted, .sortedKeys]
        return encoder
    }

    private func moveCorruptFileAside() {
        var index = 1
        var target = directory.appendingPathComponent("entries.corrupt-\(index).json")
        while fileManager.fileExists(atPath: target.path) {
            index += 1
            target = directory.appendingPathComponent("entries.corrupt-\(index).json")
        }
        try? fileManager.moveItem(at: fileURL, to: target)
    }

    private func readLocked() -> [Entry] {
        guard fileManager.fileExists(atPath: fileURL.path) else { return [] }
        guard let data = try? Data(contentsOf: fileURL),
              let file = try? makeDecoder().decode(EntryFile.self, from: data),
              file.schemaVersion == FileStore.schemaVersion else {
            moveCorruptFileAside()
            return []
        }
        return file.entries
    }

    private func writeLocked(_ entries: [Entry]) throws {
        try fileManager.createDirectory(at: directory, withIntermediateDirectories: true)
        let file = EntryFile(schemaVersion: FileStore.schemaVersion, entries: entries)
        try makeEncoder().encode(file).write(to: fileURL, options: .atomic)
    }

    public func load() -> [Entry] {
        lock.lock()
        defer { lock.unlock() }
        return readLocked()
    }

    public func add(_ entry: Entry) throws {
        lock.lock()
        defer { lock.unlock() }
        try writeLocked(readLocked() + [entry])
    }

    public func undo() throws -> Entry? {
        lock.lock()
        defer { lock.unlock() }
        var entries = readLocked()
        guard let latest = entries.max(by: { lhs, rhs in
            lhs.timestamp == rhs.timestamp ? lhs.id < rhs.id : lhs.timestamp < rhs.timestamp
        }), let index = entries.firstIndex(of: latest) else { return nil }
        entries.remove(at: index)
        try writeLocked(entries)
        return latest
    }
}

/// JSON-file store for settings. A missing or unreadable file yields the defaults.
public struct FileSettingsStore: Sendable {
    private let url: URL

    public init(directory: URL) {
        self.url = directory.appendingPathComponent("settings.json")
    }

    public func load() -> Settings {
        guard let data = try? Data(contentsOf: url),
              let settings = try? JSONDecoder().decode(Settings.self, from: data),
              settings.schemaVersion == Settings.currentSchema,
              (try? settings.validate()) != nil else { return Settings() }
        return settings
    }

    public func save(_ settings: Settings) throws {
        try settings.validate()
        try FileManager.default.createDirectory(at: url.deletingLastPathComponent(), withIntermediateDirectories: true)
        let encoder = JSONEncoder()
        encoder.outputFormatting = [.prettyPrinted, .sortedKeys]
        try encoder.encode(settings).write(to: url, options: .atomic)
    }
}
