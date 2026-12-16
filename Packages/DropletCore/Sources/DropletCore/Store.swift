import Foundation

/// Storage for logged drinks.
public protocol EntryStore {
    /// All entries, oldest first. A missing or corrupt store yields an empty list.
    func load() -> [Entry]
    /// Appends an entry.
    func add(_ entry: Entry) throws
    /// Removes and returns the entry with the latest (timestamp, id), or nil when the log is empty.
    func undo() throws -> Entry?
}

public enum Totals {
    /// Sum of entry amounts.
    public static func sum(_ entries: [Entry]) -> Int {
        entries.reduce(0) { $0 + $1.amountMl }
    }
}
