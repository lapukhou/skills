# CKSyncEngine Reference

Complete guide for CloudKit's modern sync API (iOS 17+, macOS 14+, watchOS 10+).

## Table of Contents

1. [Overview](#overview)
2. [Initialization](#initialization)
3. [Sending Changes](#sending-changes)
4. [Fetching Changes](#fetching-changes)
5. [Event Handling](#event-handling)
6. [Account Changes](#account-changes)
7. [Testing](#testing)

## Overview

CKSyncEngine encapsulates common sync logic for CloudKit databases. Benefits:
- Automatic scheduling via system task scheduler
- Push notification handling
- Subscription management
- State tracking
- Error recovery for transient errors

**When to use**: Private/shared database sync with your own persistence layer.
**Alternative**: NSPersistentCloudKitContainer for Core Data integration.

## Initialization

Initialize early at app launch to handle background push notifications:

```swift
actor MySyncManager: CKSyncEngineDelegate {
    var syncEngine: CKSyncEngine!
    private var localPersistence: LocalPersistence
    
    init(container: CKContainer, persistence: LocalPersistence) async {
        self.localPersistence = persistence
        
        let config = CKSyncEngine.Configuration(
            database: container.privateCloudDatabase,
            stateSerialization: persistence.loadSyncEngineState(),
            delegate: self
        )
        self.syncEngine = CKSyncEngine(config)
    }
}
```

**Critical**: Always persist and restore `stateSerialization`. The sync engine uses this to track:
- Change tokens for incremental fetches
- Pending changes not yet sent
- Internal scheduling state

## Sending Changes

### 1. Add Pending Changes

```swift
// When local data changes
func recordDidChange(_ recordID: CKRecord.ID) {
    syncEngine.state.add(pendingRecordZoneChanges: [.save(recordID)])
}

func recordWasDeleted(_ recordID: CKRecord.ID) {
    syncEngine.state.add(pendingRecordZoneChanges: [.delete(recordID)])
}

// Zone operations
func zoneWasCreated(_ zoneID: CKRecordZone.ID) {
    syncEngine.state.add(pendingDatabaseChanges: [.save(zoneID)])
}

func zoneWasDeleted(_ zoneID: CKRecordZone.ID) {
    syncEngine.state.add(pendingDatabaseChanges: [.delete(zoneID)])
}
```

### 2. Provide Change Batches

The sync engine asks for changes in batches:

```swift
func nextRecordZoneChangeBatch(
    _ context: CKSyncEngine.SendChangesContext,
    syncEngine: CKSyncEngine
) async -> CKSyncEngine.RecordZoneChangeBatch? {
    
    // Filter to only the zones the engine is currently processing
    let pendingChanges = syncEngine.state.pendingRecordZoneChanges.filter {
        context.options.zoneIDs.contains($0.recordID.zoneID)
    }
    
    guard !pendingChanges.isEmpty else { return nil }
    
    // Create batch with record provider closure
    return await CKSyncEngine.RecordZoneChangeBatch(
        pendingChanges: pendingChanges
    ) { recordID in
        // Return nil for deletions, record for saves
        return self.buildCKRecord(for: recordID)
    }
}

private func buildCKRecord(for recordID: CKRecord.ID) -> CKRecord? {
    guard let localObject = localPersistence.object(for: recordID) else {
        return nil
    }
    
    let record = CKRecord(recordType: localObject.recordType, recordID: recordID)
    record["title"] = localObject.title
    record["content"] = localObject.content
    record["modifiedAt"] = localObject.modifiedAt
    return record
}
```

### 3. Handle Send Results

```swift
case .sentRecordZoneChanges(let sentChanges):
    // Handle successful saves
    for savedRecord in sentChanges.savedRecords {
        localPersistence.updateChangeTag(
            for: savedRecord.recordID,
            tag: savedRecord.recordChangeTag
        )
    }
    
    // Handle successful deletes
    for deletedID in sentChanges.deletedRecordIDs {
        localPersistence.confirmDeletion(for: deletedID)
    }
    
    // Handle failures
    for failure in sentChanges.failedRecordSaves {
        await handleSendFailure(failure)
    }
```

## Fetching Changes

Fetching is automatic via push notifications. Handle results in events:

```swift
case .fetchedRecordZoneChanges(let changes):
    for modification in changes.modifications {
        let record = modification.record
        localPersistence.saveOrUpdate(from: record)
    }
    
    for deletion in changes.deletions {
        localPersistence.delete(recordID: deletion.recordID)
    }

case .fetchedDatabaseChanges(let changes):
    for modification in changes.modifications {
        localPersistence.addZone(modification.zoneID)
    }
    
    for deletion in changes.deletions {
        localPersistence.deleteZone(deletion.zoneID)
    }
```

### Manual Fetch

For pull-to-refresh or ensuring latest data:

```swift
func fetchNow() async throws {
    try await syncEngine.fetchChanges()
}

func sendNow() async throws {
    try await syncEngine.sendChanges()
}
```

**Note**: Prefer automatic scheduling. Manual sync should be rare.

## Event Handling

Complete event handler template:

```swift
func handleEvent(_ event: CKSyncEngine.Event, syncEngine: CKSyncEngine) async {
    switch event {
        
    // State management
    case .stateUpdate(let stateUpdate):
        localPersistence.saveSyncEngineState(stateUpdate.stateSerialization)
        
    // Fetch lifecycle
    case .willFetchChanges:
        // Optional: prepare for incoming changes
        break
        
    case .fetchedDatabaseChanges(let changes):
        handleDatabaseChanges(changes)
        
    case .fetchedRecordZoneChanges(let changes):
        handleRecordZoneChanges(changes)
        
    case .didFetchChanges:
        // Optional: cleanup after fetch
        localPersistence.save()
        
    // Send lifecycle
    case .willSendChanges:
        // Optional: prepare for sending
        break
        
    case .sentDatabaseChanges(let sentChanges):
        handleSentDatabaseChanges(sentChanges)
        
    case .sentRecordZoneChanges(let sentChanges):
        handleSentRecordZoneChanges(sentChanges)
        
    case .didSendChanges:
        // Optional: cleanup after send
        break
        
    // Account
    case .accountChange(let event):
        await handleAccountChange(event)
        
    @unknown default:
        break
    }
}
```

## Account Changes

```swift
private func handleAccountChange(_ event: CKSyncEngine.Event.AccountChange) async {
    switch event.changeType {
    case .signIn:
        // New account, may need to merge or replace local data
        // Fetch server data to populate local store
        break
        
    case .signOut:
        // User signed out
        // Option 1: Keep local data, disable sync
        // Option 2: Clear local data
        localPersistence.clearAllData()
        
    case .switchAccounts:
        // Different account than before
        // Must clear old data and prepare for new account
        localPersistence.clearAllData()
        // Sync engine will automatically fetch for new account
        
    @unknown default:
        break
    }
}
```

## Testing

### Simulating Multi-Device Sync

```swift
func testSyncConflict() async throws {
    // Disable auto sync for controlled testing
    let configA = CKSyncEngine.Configuration(
        database: container.privateCloudDatabase,
        stateSerialization: nil,
        delegate: delegateA
    )
    configA.automaticallySync = false
    let engineA = CKSyncEngine(configA)
    
    let configB = CKSyncEngine.Configuration(
        database: container.privateCloudDatabase,
        stateSerialization: nil,
        delegate: delegateB
    )
    configB.automaticallySync = false
    let engineB = CKSyncEngine(configB)
    
    // Device A saves
    delegateA.setValue("A")
    engineA.state.add(pendingRecordZoneChanges: [.save(recordID)])
    try await engineA.sendChanges()
    
    // Device B saves before fetching A's changes (conflict)
    delegateB.setValue("B")
    engineB.state.add(pendingRecordZoneChanges: [.save(recordID)])
    
    // This should fail with serverRecordChanged
    try await engineB.sendChanges()
    
    // Verify conflict was resolved
    XCTAssertEqual(delegateB.value, "A") // Server wins
}
```

### Log Predicates for Debugging

```bash
# Application logs
log stream --predicate 'process = "YourApp" AND (sender = "CloudKit")'

# CloudKit server communication
log stream --predicate 'process = "cloudd" AND message contains "iCloud.com.yourapp"'

# Scheduling
log stream --predicate 'process = "dasd" AND message contains "com.apple.coredata.cloudkit"'

# Push notifications
log stream --predicate 'process = "apsd" AND message contains "YourApp"'
```

## Error Handling in CKSyncEngine

The sync engine automatically retries transient errors:
- `.networkFailure`
- `.networkUnavailable`
- `.serviceUnavailable`
- `.requestRateLimited`

You must handle:

```swift
private func handleSendFailure(_ failure: CKSyncEngine.RecordZoneChangeBatch.FailedRecordSave) async {
    let recordID = failure.record.recordID
    let error = failure.error
    
    switch error.code {
    case .serverRecordChanged:
        // Conflict resolution required
        if let serverRecord = error.serverRecord {
            let mergedRecord = mergeRecords(local: failure.record, server: serverRecord)
            localPersistence.save(mergedRecord)
            syncEngine.state.add(pendingRecordZoneChanges: [.save(recordID)])
        }
        
    case .zoneNotFound:
        // Zone doesn't exist, create it first
        syncEngine.state.add(pendingDatabaseChanges: [.save(recordID.zoneID)])
        syncEngine.state.add(pendingRecordZoneChanges: [.save(recordID)])
        
    case .unknownItem:
        // Record doesn't exist on server (maybe deleted by another device)
        localPersistence.delete(recordID: recordID)
        
    case .assetFileNotFound:
        // Asset file missing, regenerate if possible
        if let regeneratedAsset = regenerateAsset(for: recordID) {
            let record = failure.record
            record["asset"] = regeneratedAsset
            syncEngine.state.add(pendingRecordZoneChanges: [.save(recordID)])
        }
        
    default:
        // Log and potentially notify user
        print("Unhandled sync error: \(error)")
    }
}
```

## Multiple Databases

For private and shared databases, create separate sync engines:

```swift
actor MultiDatabaseSyncManager {
    var privateSyncEngine: CKSyncEngine!
    var sharedSyncEngine: CKSyncEngine!
    
    init(container: CKContainer) async {
        let privateConfig = CKSyncEngine.Configuration(
            database: container.privateCloudDatabase,
            stateSerialization: loadState(for: .private),
            delegate: self
        )
        privateSyncEngine = CKSyncEngine(privateConfig)
        
        let sharedConfig = CKSyncEngine.Configuration(
            database: container.sharedCloudDatabase,
            stateSerialization: loadState(for: .shared),
            delegate: self
        )
        sharedSyncEngine = CKSyncEngine(sharedConfig)
    }
    
    func handleEvent(_ event: CKSyncEngine.Event, syncEngine: CKSyncEngine) async {
        let scope: CKDatabase.Scope = syncEngine === privateSyncEngine ? .private : .shared
        // Route events based on database scope
    }
}
```
