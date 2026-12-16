import Foundation

/// One logged drink.
public struct Entry: Codable, Equatable, Identifiable, Sendable {
    public let id: String
    public let timestamp: Date
    public let amountMl: Int

    public enum ValidationError: Error, Equatable {
        case amountOutOfRange
        case timestampInFuture
    }

    /// Creates an entry. Amounts must be 1 to 2000 ml and the timestamp at most 5 minutes ahead of `now`.
    public init(id: String = UUID().uuidString, timestamp: Date, amountMl: Int, now: Date) throws {
        guard (1...2000).contains(amountMl) else { throw ValidationError.amountOutOfRange }
        guard timestamp.timeIntervalSince(now) <= 300 else { throw ValidationError.timestampInFuture }
        self.id = id
        self.timestamp = timestamp
        self.amountMl = amountMl
    }
}
