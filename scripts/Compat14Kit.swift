// iOS14 fallback helpers for ClashClientKit CloudKit + String(localized:)
// This file is created by the patch script.

#if os(iOS)
import Foundation
import CloudKit

// String(localized:) shim — iOS 15+ Foundation API
public struct CompatLocalizedValue: ExpressibleByStringLiteral, ExpressibleByStringInterpolation {
    public var rawValue: String
    public init(stringLiteral value: String) { rawValue = value }
    public init(stringInterpolation: DefaultStringInterpolation) { rawValue = stringInterpolation.description }
}

extension String {
    public init(localized value: CompatLocalizedValue, table: String? = nil, bundle: Bundle? = nil, locale: Locale = .current, comment: StaticString? = nil) {
        let b = bundle ?? Bundle.main
        self = NSLocalizedString(value.rawValue, tableName: table, bundle: b, value: value.rawValue, comment: "")
    }
}

// CloudKit async API fallbacks — iOS 15+ APIs
extension CKDatabase {
    // Fallback for modifyRecords (saving:deleting:savePolicy:atomically:) — iOS 15+
    public func compatModifyRecords(saving: [CKRecord], deleting: [CKRecord.ID]) async throws {
        if #available(iOS 15.0, *) {
            _ = try await self.modifyRecords(saving: saving, deleting: deleting, savePolicy: .allKeys, atomically: true)
        } else {
            try await withCheckedThrowingContinuation { (cont: CheckedContinuation<Void, Error>) in
                let op = CKModifyRecordsOperation(recordsToSave: saving, recordIDsToDelete: deleting)
                op.savePolicy = .allKeys
                op.modifyRecordsCompletionBlock = { _, _, err in
                    if let err { cont.resume(throwing: err) } else { cont.resume() }
                }
                self.add(op)
            }
        }
    }

    // Fallback for records(matching:inZoneWith:desiredKeys:resultsLimit:) — iOS 15+
    public func compatRecords(matching query: CKQuery, desiredKeys: [CKRecord.FieldKey]?, resultsLimit: Int) async throws -> [CKRecord] {
        if #available(iOS 15.0, *) {
            let (matches, _) = try await self.records(matching: query, desiredKeys: desiredKeys, resultsLimit: resultsLimit)
            return matches.compactMap { _, result -> CKRecord? in
                if case .success(let record) = result { return record }
                return nil
            }
        } else {
            return try await withCheckedThrowingContinuation { cont in
                var records: [CKRecord] = []
                let op = CKQueryOperation(query: query)
                op.desiredKeys = desiredKeys
                op.resultsLimit = resultsLimit
                op.recordFetchedBlock = { records.append($0) }
                op.queryCompletionBlock = { _, err in
                    if let err { cont.resume(throwing: err) } else { cont.resume(returning: records) }
                }
                self.add(op)
            }
        }
    }
}
#endif