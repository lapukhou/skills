---
name: cloud-kit-expert
description: CloudKit framework expertise for building cloud-synced iOS/macOS/watchOS/tvOS/visionOS apps. Use when working with CKContainer, CKDatabase, CKRecord, CKSyncEngine, NSPersistentCloudKitContainer, sharing (CKShare), subscriptions, record zones, queries with predicates, error handling, or any CloudKit-related development tasks including iCloud data sync, schema design, and conflict resolution. Always consult Apple documentation via apple-docs-mcp before generating solutions.
---

# CloudKit Expert

## Overview

Expert CloudKit development for building cloud-synced features across Apple platforms. This skill covers modern CloudKit APIs including CKSyncEngine (iOS 17+), NSPersistentCloudKitContainer for Core Data integration, sharing workflows, subscriptions, and comprehensive error handling strategies.

## Critical First Step: Consult Apple Documentation

**BEFORE generating any CloudKit solution, ALWAYS:**

1. Use `apple-docs-mcp` tools to verify current API availability and best practices
2. Check for platform compatibility and minimum OS requirements
3. Confirm the API hasn't been deprecated or replaced
4. Review official examples and recommended patterns

**Common MCP workflows:**
- `search_apple_docs` - Find CloudKit APIs and articles
- `get_apple_doc_content` - Read detailed documentation
- `search_framework_symbols` - Explore CloudKit symbols (use "cloudkit" framework)
- `get_sample_code` - Find official CloudKit examples
- `search_wwdc_content` - Find WWDC sessions about CloudKit
- `get_related_apis` - Discover alternative approaches

## Core Technology Stack

### CKSyncEngine (Preferred for iOS 17+)
- Modern sync API encapsulating common sync logic
- Automatic scheduling via system task scheduler
- Built-in push notification handling
- State serialization for persistence
- NEVER manually implement sync when CKSyncEngine is available

### CloudKit Hierarchy
- **CKContainer**: App's iCloud container (entry point)
- **CKDatabase**: Private, public, or shared database
- **CKRecordZone**: Partition within a database
- **CKRecord**: Key-value data storage

### Database Types
| Database | Access | iCloud Required | Use Case |
|----------|--------|-----------------|----------|
| Private | User only | Yes | Personal user data |
| Public | All users | No (read) / Yes (write) | App-shared content |
| Shared | Invited users | Yes | Collaboration features |

### Swift Concurrency Integration
- Use `async/await` for all CloudKit operations
- Use `actor` for thread-safe sync managers
- Use `@MainActor` for UI updates after sync
- NEVER use completion handlers (deprecated patterns)

## Container and Database Setup

### Basic Setup
```swift
// Default container (matches bundle ID)
let container = CKContainer.default()

// Named container
let container = CKContainer(identifier: "iCloud.com.example.app")

// Access databases
let privateDB = container.privateCloudDatabase
let publicDB = container.publicCloudDatabase
let sharedDB = container.sharedCloudDatabase
```

### Account Status Check
```swift
func checkAccountStatus() async throws -> CKAccountStatus {
    let status = try await CKContainer.default().accountStatus()
    
    switch status {
    case .available:
        return status
    case .noAccount:
        throw CloudKitError.noAccount
    case .restricted:
        throw CloudKitError.restricted
    case .couldNotDetermine, .temporarilyUnavailable:
        throw CloudKitError.temporarilyUnavailable
    @unknown default:
        throw CloudKitError.unknown
    }
}

// Listen for account changes
NotificationCenter.default.addObserver(
    forName: .CKAccountChanged,
    object: nil,
    queue: .main
) { _ in
    Task { try? await checkAccountStatus() }
}
```

## Record Operations

### Basic CRUD
```swift
// Create
let recordID = CKRecord.ID(recordName: UUID().uuidString)
let record = CKRecord(recordType: "Note", recordID: recordID)
record["title"] = "My Note"
record["content"] = "Content here"

// Save
let savedRecord = try await database.save(record)

// Fetch
let fetchedRecord = try await database.record(for: recordID)

// Delete
try await database.deleteRecord(withID: recordID)
```

### Custom Record Zones
Always use custom zones for sync-enabled features:

```swift
let zoneID = CKRecordZone.ID(zoneName: "MyZone", ownerName: CKCurrentUserDefaultName)
let zone = CKRecordZone(zoneID: zoneID)

// Create zone first
try await database.save(zone)

// Create records in zone
let recordID = CKRecord.ID(recordName: UUID().uuidString, zoneID: zoneID)
let record = CKRecord(recordType: "Item", recordID: recordID)
```

### References (Relationships)
```swift
// Create parent-child reference
let parentRef = CKRecord.Reference(recordID: parentRecord.recordID, action: .deleteSelf)
childRecord["parent"] = parentRef

// For sharing hierarchy
childRecord.setParent(parentRecord)
```

### Assets (Files)
```swift
// Save file
let fileURL = URL(fileURLWithPath: "/path/to/file")
record["attachment"] = CKAsset(fileURL: fileURL)

// Read file
if let asset = record["attachment"] as? CKAsset,
   let url = asset.fileURL {
    let data = try Data(contentsOf: url)
}
```

### Encrypted Fields
```swift
// Store encrypted data
record.encryptedValues["sensitiveField"] = "secret value"

// Read encrypted data
let value = record.encryptedValues["sensitiveField"] as? String
```

## CKSyncEngine Implementation

### Sync Manager Pattern
```swift
import CloudKit
import Observation

actor CloudSyncManager: CKSyncEngineDelegate {
    var syncEngine: CKSyncEngine!
    private let database: CKDatabase
    private let persistence: LocalPersistence
    
    init(container: CKContainer, persistence: LocalPersistence) {
        self.database = container.privateCloudDatabase
        self.persistence = persistence
        
        let config = CKSyncEngine.Configuration(
            database: database,
            stateSerialization: persistence.loadSyncState(),
            delegate: self
        )
        self.syncEngine = CKSyncEngine(config)
    }
    
    // Notify engine of local changes
    func recordChanged(_ recordID: CKRecord.ID) {
        syncEngine.state.add(pendingRecordZoneChanges: [.save(recordID)])
    }
    
    func recordDeleted(_ recordID: CKRecord.ID) {
        syncEngine.state.add(pendingRecordZoneChanges: [.delete(recordID)])
    }
    
    // MARK: - CKSyncEngineDelegate
    
    func handleEvent(_ event: CKSyncEngine.Event, syncEngine: CKSyncEngine) async {
        switch event {
        case .stateUpdate(let update):
            // Always persist state updates
            persistence.saveSyncState(update.stateSerialization)
            
        case .fetchedRecordZoneChanges(let changes):
            for mod in changes.modifications {
                persistence.save(record: mod.record)
            }
            for del in changes.deletions {
                persistence.delete(recordID: del.recordID)
            }
            
        case .sentRecordZoneChanges(let sent):
            for failure in sent.failedRecordSaves {
                await handleSaveFailure(failure)
            }
            
        case .accountChange(let change):
            await handleAccountChange(change)
            
        default:
            break
        }
    }
    
    func nextRecordZoneChangeBatch(
        _ context: CKSyncEngine.SendChangesContext,
        syncEngine: CKSyncEngine
    ) async -> CKSyncEngine.RecordZoneChangeBatch? {
        let pending = syncEngine.state.pendingRecordZoneChanges.filter {
            context.options.zoneIDs.contains($0.recordID.zoneID)
        }
        
        guard !pending.isEmpty else { return nil }
        
        return await CKSyncEngine.RecordZoneChangeBatch(pendingChanges: pending) { recordID in
            self.persistence.buildCKRecord(for: recordID)
        }
    }
}
```

## Error Handling

### Error Handler Pattern
```swift
func handleCloudKitError(_ error: Error) async {
    guard let ckError = error as? CKError else { return }
    
    switch ckError.code {
    // Transient errors - CKSyncEngine auto-retries these
    case .networkUnavailable, .networkFailure, .serviceUnavailable, .requestRateLimited:
        // No action needed with CKSyncEngine
        break
        
    // Conflict - must resolve
    case .serverRecordChanged:
        if let serverRecord = ckError.serverRecord {
            await resolveConflict(server: serverRecord, client: ckError.clientRecord)
        }
        
    // Zone missing - recreate
    case .zoneNotFound:
        await recreateZone(ckError.userInfo[CKErrorUserInfoKey.errorKeyZoneID] as? CKRecordZone.ID)
        
    // Account issues
    case .notAuthenticated:
        await promptUserToSignIn()
        
    case .userDeletedZone:
        await resetAndResync()
        
    // Partial failures - handle each
    case .partialFailure:
        if let partialErrors = ckError.userInfo[CKPartialErrorsByItemIDKey] as? [AnyHashable: Error] {
            for (_, itemError) in partialErrors {
                await handleCloudKitError(itemError)
            }
        }
        
    default:
        logError(ckError)
    }
}
```

### Retry with Backoff
```swift
func retryOperation<T>(
    maxAttempts: Int = 5,
    operation: @escaping () async throws -> T
) async throws -> T {
    var lastError: Error?
    
    for attempt in 0..<maxAttempts {
        do {
            return try await operation()
        } catch let error as CKError {
            lastError = error
            
            guard error.isTransient else { throw error }
            
            let delay = error.retryAfterSeconds ?? pow(2.0, Double(attempt))
            try await Task.sleep(nanoseconds: UInt64(delay * 1_000_000_000))
        }
    }
    
    throw lastError ?? CKError(.internalError)
}

extension CKError {
    var isTransient: Bool {
        switch code {
        case .networkUnavailable, .networkFailure, .serviceUnavailable,
             .requestRateLimited, .zoneBusy, .accountTemporarilyUnavailable:
            return true
        default:
            return false
        }
    }
    
    var retryAfterSeconds: Double? {
        userInfo[CKErrorRetryAfterKey] as? Double
    }
}
```

## NSPersistentCloudKitContainer (Core Data)

### Setup
```swift
import CoreData

class PersistenceController {
    static let shared = PersistenceController()
    let container: NSPersistentCloudKitContainer
    
    init() {
        container = NSPersistentCloudKitContainer(name: "Model")
        
        guard let description = container.persistentStoreDescriptions.first else {
            fatalError("No store description")
        }
        
        // Configure CloudKit
        description.cloudKitContainerOptions = NSPersistentCloudKitContainerOptions(
            containerIdentifier: "iCloud.com.example.app"
        )
        
        // Enable history tracking (required)
        description.setOption(true as NSNumber, forKey: NSPersistentHistoryTrackingKey)
        description.setOption(true as NSNumber, forKey: NSPersistentStoreRemoteChangeNotificationPostOptionKey)
        
        container.loadPersistentStores { _, error in
            if let error = error { fatalError("Store failed: \(error)") }
        }
        
        container.viewContext.automaticallyMergesChangesFromParent = true
        container.viewContext.mergePolicy = NSMergeByPropertyObjectTrumpMergePolicy
    }
}
```

### Core Data Model Constraints
**Required for CloudKit compatibility:**
- ❌ No unique constraints
- ❌ No deny delete rules
- ✅ All attributes optional or have defaults
- ✅ All relationships optional

## Prohibited Patterns

**NEVER use these legacy patterns:**

- ❌ Completion handlers for CloudKit operations - Use async/await
- ❌ Manual sync implementation when CKSyncEngine available - Use CKSyncEngine
- ❌ Default record zone for sync - Use custom zones
- ❌ Ignoring CKErrorRetryAfterKey - Always respect retry delays
- ❌ Blocking main thread for sync - Use Task and actors
- ❌ Storing sensitive data unencrypted - Use encryptedValues

## Code Review Checklist

Before finalizing any CloudKit code, verify:

1. ✅ Consulted apple-docs-mcp for current best practices
2. ✅ Used CKSyncEngine for iOS 17+ sync requirements
3. ✅ Persisted CKSyncEngine state serialization
4. ✅ Used custom record zones (not default zone)
5. ✅ Implemented comprehensive error handling
6. ✅ Honored CKErrorRetryAfterKey for rate limits
7. ✅ Used async/await for all operations
8. ✅ Used @MainActor for UI updates
9. ✅ Checked account status before operations
10. ✅ No legacy patterns or deprecated APIs

## Quick Reference

### Platform Availability
| API | iOS | macOS | watchOS | tvOS | visionOS |
|-----|-----|-------|---------|------|----------|
| CloudKit | 8.0+ | 10.10+ | 3.0+ | 9.0+ | 1.0+ |
| CKSyncEngine | 17.0+ | 14.0+ | 10.0+ | 17.0+ | 1.0+ |
| NSPersistentCloudKitContainer | 13.0+ | 10.15+ | 6.0+ | 13.0+ | 1.0+ |

### Common Imports
```swift
import CloudKit        // Core CloudKit
import CoreData        // For NSPersistentCloudKitContainer
import Observation     // For @Observable sync managers
```

### Project Structure
```
CloudKitFeature/
├── Sync/
│   ├── CloudSyncManager.swift      // CKSyncEngine delegate
│   ├── SyncState.swift             // State persistence
│   └── ConflictResolver.swift      // Merge strategies
├── Models/
│   ├── CloudKitRecord.swift        // CKRecord wrappers
│   └── RecordMapper.swift          // Local ↔ CKRecord
├── Services/
│   ├── CloudKitService.swift       // High-level API
│   └── AccountService.swift        // Account status
└── Errors/
    ├── CloudKitError.swift         // Error types
    └── ErrorHandler.swift          // Recovery strategies
```

## Reference Documentation

This skill includes comprehensive reference guides for in-depth knowledge:

### references/cksyncengine.md
Complete CKSyncEngine implementation guide including:
- Initialization and state persistence
- Sending and fetching changes
- Event handling patterns
- Account change handling
- Multi-database sync
- Testing strategies

### references/sharing.md
CloudKit sharing workflows including:
- Record hierarchy vs zone-wide sharing
- UICloudSharingController integration
- Accepting share invitations
- Managing participants and permissions
- SwiftUI share acceptance

### references/errors.md
Comprehensive error handling guide covering:
- All CKError codes with recovery strategies
- Transient vs permanent errors
- Conflict resolution patterns
- Exponential backoff implementation
- Partial failure handling

### references/predicates.md
NSPredicate patterns for CKQuery including:
- Supported operators and syntax
- String, collection, and location queries
- Full-text search with tokenization
- Compound predicates
- Pagination with cursors

Read these references when you need detailed examples or encounter complex scenarios.
