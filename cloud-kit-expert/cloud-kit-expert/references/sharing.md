# CloudKit Sharing Reference

Complete guide for sharing CloudKit data with other iCloud users.

## Table of Contents

1. [Overview](#overview)
2. [Share Types](#share-types)
3. [Creating Shares](#creating-shares)
4. [Sharing UI](#sharing-ui)
5. [Accepting Shares](#accepting-shares)
6. [Managing Participants](#managing-participants)
7. [Permissions](#permissions)

## Overview

CloudKit sharing enables users to collaborate on data stored in their private databases. Key concepts:

- **Owner**: User who creates and manages the share
- **Participant**: Users invited to access shared data
- **CKShare**: Special record type that manages sharing metadata
- **Root Record**: The record (or zone) being shared

**Requirements**:
- Records must be in a custom record zone (not default zone)
- iCloud account required for all participants
- Only private database records can be shared

## Share Types

### Record Hierarchy Sharing

Share a specific record and its children (via `parent` property):

```swift
// Child record references parent
childRecord.setParent(parentRecord)

// Share starts at root, includes all descendants
let share = CKShare(rootRecord: parentRecord)
```

### Zone-Wide Sharing

Share all records in a custom zone:

```swift
let zoneID = CKRecordZone.ID(zoneName: "SharedZone", ownerName: CKCurrentUserDefaultName)
let share = CKShare(recordZoneID: zoneID)
```

**Note**: Zone must have `.zoneWideSharing` capability.

## Creating Shares

### Basic Share Creation

```swift
func createShare(for record: CKRecord) async throws -> CKShare {
    // Create share with root record
    let share = CKShare(rootRecord: record)
    
    // Configure share metadata
    share[CKShare.SystemFieldKey.title] = "My Shared Document"
    share[CKShare.SystemFieldKey.shareType] = "com.example.document"
    
    // Set thumbnail (optional)
    if let thumbnailData = generateThumbnail(for: record) {
        share[CKShare.SystemFieldKey.thumbnailImageData] = thumbnailData
    }
    
    // Set public permission
    share.publicPermission = .readOnly // .none, .readOnly, .readWrite
    
    // Save share and root record together
    let operation = CKModifyRecordsOperation(
        recordsToSave: [record, share],
        recordIDsToDelete: nil
    )
    operation.savePolicy = .changedKeys
    
    return try await withCheckedThrowingContinuation { continuation in
        operation.modifyRecordsResultBlock = { result in
            switch result {
            case .success:
                continuation.resume(returning: share)
            case .failure(let error):
                continuation.resume(throwing: error)
            }
        }
        CKContainer.default().privateCloudDatabase.add(operation)
    }
}
```

## Sharing UI

### UICloudSharingController (iOS/iPadOS)

For existing share (record already shared):

```swift
func presentSharingUI(for rootRecord: CKRecord) async throws {
    guard let shareReference = rootRecord.share else {
        throw SharingError.notShared
    }
    
    // Fetch the share record
    let share = try await database.record(for: shareReference.recordID) as! CKShare
    
    // Create and present controller
    let sharingController = UICloudSharingController(share: share, container: container)
    sharingController.delegate = self
    sharingController.availablePermissions = [.allowReadOnly, .allowReadWrite]
    
    present(sharingController, animated: true)
}
```

For new share (record not yet shared):

```swift
func presentNewShareUI(for record: CKRecord) {
    let sharingController = UICloudSharingController { controller, completion in
        // Create share in preparation handler
        let share = CKShare(rootRecord: record)
        share[CKShare.SystemFieldKey.title] = record["title"] as? String
        
        let operation = CKModifyRecordsOperation(recordsToSave: [record, share])
        operation.modifyRecordsResultBlock = { result in
            switch result {
            case .success:
                completion(share, container, nil)
            case .failure(let error):
                completion(nil, nil, error)
            }
        }
        self.database.add(operation)
    }
    
    sharingController.delegate = self
    present(sharingController, animated: true)
}
```

### UICloudSharingControllerDelegate

```swift
extension ViewController: UICloudSharingControllerDelegate {
    
    func cloudSharingController(_ csc: UICloudSharingController, 
                                 failedToSaveShareWithError error: Error) {
        // Handle save failure
        showError(error)
    }
    
    func cloudSharingControllerDidSaveShare(_ csc: UICloudSharingController) {
        // Share saved successfully
        // Fetch changes to update local cache
        fetchChanges()
    }
    
    func cloudSharingControllerDidStopSharing(_ csc: UICloudSharingController) {
        // Owner stopped sharing or participant left
        // Update local state
        fetchChanges()
    }
    
    func itemTitle(for csc: UICloudSharingController) -> String? {
        return "Shared Document"
    }
    
    func itemThumbnailData(for csc: UICloudSharingController) -> Data? {
        return thumbnailData
    }
}
```

### NSSharingService (macOS)

```swift
func presentSharingUI(for share: CKShare) {
    let itemProvider = NSItemProvider()
    itemProvider.registerCloudKitShare(share, container: container)
    
    let sharingService = NSSharingService(named: .cloudSharing)
    sharingService?.delegate = self
    sharingService?.perform(withItems: [itemProvider])
}
```

## Accepting Shares

### Handle Share URL

Configure scene delegate or app delegate to receive share URLs:

```swift
// SceneDelegate (iOS 13+)
func windowScene(_ windowScene: UIWindowScene, 
                 userDidAcceptCloudKitShareWith cloudKitShareMetadata: CKShare.Metadata) {
    acceptShare(metadata: cloudKitShareMetadata)
}

// AppDelegate (fallback)
func application(_ application: UIApplication, 
                 userDidAcceptCloudKitShareWith cloudKitShareMetadata: CKShare.Metadata) {
    acceptShare(metadata: cloudKitShareMetadata)
}
```

### Accept the Share

```swift
func acceptShare(metadata: CKShare.Metadata) {
    let operation = CKAcceptSharesOperation(shareMetadatas: [metadata])
    
    operation.perShareResultBlock = { metadata, result in
        switch result {
        case .success:
            print("Accepted share: \(metadata.share.recordID)")
        case .failure(let error):
            print("Failed to accept: \(error)")
        }
    }
    
    operation.acceptSharesResultBlock = { result in
        switch result {
        case .success:
            // Fetch shared records from shared database
            self.fetchSharedRecords()
        case .failure(let error):
            self.handleError(error)
        }
    }
    
    CKContainer(identifier: metadata.containerIdentifier).add(operation)
}
```

### SwiftUI Share Acceptance

```swift
@main
struct MyApp: App {
    @UIApplicationDelegateAdaptor(AppDelegate.self) var appDelegate
    
    var body: some Scene {
        WindowGroup {
            ContentView()
        }
    }
}

class AppDelegate: NSObject, UIApplicationDelegate {
    func application(_ application: UIApplication,
                     configurationForConnecting connectingSceneSession: UISceneSession,
                     options: UIScene.ConnectionOptions) -> UISceneConfiguration {
        let config = UISceneConfiguration(name: nil, sessionRole: connectingSceneSession.role)
        config.delegateClass = SceneDelegate.self
        return config
    }
}

class SceneDelegate: NSObject, UIWindowSceneDelegate {
    func windowScene(_ windowScene: UIWindowScene,
                     userDidAcceptCloudKitShareWith cloudKitShareMetadata: CKShare.Metadata) {
        // Handle share acceptance
    }
}
```

## Managing Participants

### Fetch Participants

```swift
func fetchParticipant(email: String) async throws -> CKShare.Participant {
    let lookupInfo = CKUserIdentity.LookupInfo(emailAddress: email)
    
    return try await withCheckedThrowingContinuation { continuation in
        container.fetchShareParticipant(withEmailAddress: email) { participant, error in
            if let participant = participant {
                continuation.resume(returning: participant)
            } else {
                continuation.resume(throwing: error ?? CKError(.unknownItem))
            }
        }
    }
}
```

### Add Participant to Share

```swift
func addParticipant(_ participant: CKShare.Participant, 
                    to share: CKShare,
                    permission: CKShare.ParticipantPermission = .readWrite) async throws {
    
    participant.permission = permission
    share.addParticipant(participant)
    
    try await database.save(share)
}
```

### Remove Participant

```swift
func removeParticipant(_ participant: CKShare.Participant, 
                       from share: CKShare) async throws {
    share.removeParticipant(participant)
    try await database.save(share)
}
```

### Leave Share (as Participant)

```swift
func leaveShare(_ share: CKShare) async throws {
    // Delete the share from participant's shared database
    try await CKContainer.default().sharedCloudDatabase.deleteRecord(withID: share.recordID)
}
```

### Stop Sharing (as Owner)

```swift
func stopSharing(_ share: CKShare) async throws {
    // Delete the share record
    try await database.deleteRecord(withID: share.recordID)
    
    // Or delete the root record (also removes share)
    // try await database.deleteRecord(withID: rootRecord.recordID)
}
```

## Permissions

### Permission Levels

| Permission | Read | Write | Manage |
|------------|------|-------|--------|
| `.none` | ❌ | ❌ | ❌ |
| `.readOnly` | ✅ | ❌ | ❌ |
| `.readWrite` | ✅ | ✅ | ❌ |
| `.owner` | ✅ | ✅ | ✅ |

### Public Permission

Controls what users with the share URL (but no explicit invitation) can do:

```swift
share.publicPermission = .none      // Invitation required
share.publicPermission = .readOnly  // Anyone with URL can view
share.publicPermission = .readWrite // Anyone with URL can edit
```

### Check Participant Role

```swift
func checkAccess(for share: CKShare) -> CKShare.ParticipantRole {
    if let currentUser = share.currentUserParticipant {
        return currentUser.role
    }
    return .unknown
}

// Role values: .owner, .privateUser, .publicUser, .unknown
```

### Determine If User Can Edit

```swift
func canUserEdit(share: CKShare) -> Bool {
    guard let participant = share.currentUserParticipant else {
        return share.publicPermission == .readWrite
    }
    
    return participant.permission == .readWrite || participant.role == .owner
}
```

## Info.plist Configuration

Add to enable CloudKit sharing:

```xml
<key>CKSharingSupported</key>
<true/>
```

## Common Pitfalls

1. **Default zone**: Sharing only works with custom zones
2. **Parent relationships**: Set `parent` property for hierarchy sharing
3. **Save order**: Save share and root record together
4. **Fetch metadata**: Always fetch share before presenting UI
5. **Handle notifications**: Implement `UICloudSharingControllerDelegate`
6. **Shared database**: Participants access via `sharedCloudDatabase`
