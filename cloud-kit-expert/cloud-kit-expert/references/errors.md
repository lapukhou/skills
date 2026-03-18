# CloudKit Error Reference

Complete guide to CKError codes and recovery strategies.

## Table of Contents

1. [Error Structure](#error-structure)
2. [Transient Errors (Auto-Retry)](#transient-errors)
3. [Conflict Errors](#conflict-errors)
4. [Account Errors](#account-errors)
5. [Permission Errors](#permission-errors)
6. [Resource Errors](#resource-errors)
7. [Data Errors](#data-errors)
8. [Error Handling Pattern](#error-handling-pattern)

## Error Structure

CloudKit errors provide rich information:

```swift
func handleError(_ error: Error) {
    guard let ckError = error as? CKError else {
        // Not a CloudKit error
        return
    }
    
    // Error code
    let code = ckError.code
    
    // Retry information
    let retryAfter = ckError.userInfo[CKErrorRetryAfterKey] as? Double
    
    // Partial failure details
    let partialErrors = ckError.userInfo[CKPartialErrorsByItemIDKey] as? [CKRecord.ID: Error]
    
    // Conflict resolution
    let serverRecord = ckError.serverRecord     // Server's version
    let clientRecord = ckError.clientRecord     // Your version
    let ancestorRecord = ckError.ancestorRecord // Common ancestor
}
```

## Transient Errors

These errors are temporary. CKSyncEngine handles automatically; for manual operations, retry with backoff.

| Error Code | Description | Recovery |
|------------|-------------|----------|
| `.networkUnavailable` | No network connection | Wait for connectivity |
| `.networkFailure` | Network request failed | Retry with backoff |
| `.serviceUnavailable` | CloudKit server unavailable | Retry after delay |
| `.requestRateLimited` | Rate limit exceeded | Honor `retryAfterSeconds` |
| `.zoneBusy` | Zone temporarily locked | Retry after delay |
| `.accountTemporarilyUnavailable` | iCloud account temporarily unavailable | Retry after delay |

```swift
case .networkUnavailable, .networkFailure, .serviceUnavailable, 
     .requestRateLimited, .zoneBusy, .accountTemporarilyUnavailable:
    
    let retryAfter = ckError.userInfo[CKErrorRetryAfterKey] as? Double ?? 3.0
    DispatchQueue.main.asyncAfter(deadline: .now() + retryAfter) {
        self.retryOperation()
    }
```

### Exponential Backoff Pattern

```swift
func retryWithBackoff(attempt: Int, maxAttempts: Int = 5, operation: @escaping () async throws -> Void) async {
    guard attempt < maxAttempts else {
        // Max retries exceeded
        return
    }
    
    do {
        try await operation()
    } catch let error as CKError {
        let retryAfter: Double
        
        if let suggested = error.userInfo[CKErrorRetryAfterKey] as? Double {
            retryAfter = suggested
        } else {
            // Exponential backoff: 1s, 2s, 4s, 8s, 16s
            retryAfter = pow(2.0, Double(attempt))
        }
        
        try? await Task.sleep(nanoseconds: UInt64(retryAfter * 1_000_000_000))
        await retryWithBackoff(attempt: attempt + 1, maxAttempts: maxAttempts, operation: operation)
    }
}
```

## Conflict Errors

### `.serverRecordChanged`

Server has a newer version than the one you're saving.

```swift
case .serverRecordChanged:
    guard let serverRecord = ckError.serverRecord,
          let clientRecord = ckError.clientRecord else {
        return
    }
    
    // Option 1: Server wins
    applyServerRecord(serverRecord)
    
    // Option 2: Client wins (overwrite)
    clientRecord.setValuesForKeys(from: serverRecord) // Update system fields
    saveWithPolicy(.allKeys)
    
    // Option 3: Merge
    let merged = mergeRecords(client: clientRecord, server: serverRecord)
    saveRecord(merged)
```

### Three-Way Merge

```swift
func mergeRecords(client: CKRecord, server: CKRecord, ancestor: CKRecord?) -> CKRecord {
    // Start with server record (has latest change tag)
    let merged = server
    
    for key in client.allKeys() {
        let clientValue = client[key]
        let serverValue = server[key]
        let ancestorValue = ancestor?[key]
        
        // If client changed but server didn't, use client value
        if clientValue != ancestorValue && serverValue == ancestorValue {
            merged[key] = clientValue
        }
        // If server changed, keep server value (already set)
        // If both changed, conflict - implement your resolution strategy
    }
    
    return merged
}
```

## Account Errors

| Error Code | Description | Recovery |
|------------|-------------|----------|
| `.notAuthenticated` | No iCloud account | Prompt user to sign in |
| `.managedAccountRestricted` | MDM restrictions | Show message, disable sync |
| `.userDeletedZone` | User deleted zone via Settings | Recreate zone or clear data |
| `.changeTokenExpired` | Sync token invalid | Full re-sync required |

```swift
case .notAuthenticated:
    showSignInPrompt()
    
case .managedAccountRestricted:
    showMessage("iCloud is restricted by your organization")
    disableCloudSync()
    
case .userDeletedZone:
    // User cleared iCloud data in Settings
    clearLocalData()
    createZoneAndResync()
    
case .changeTokenExpired:
    // Token too old, need full fetch
    clearLocalChangeToken()
    performFullSync()
```

## Permission Errors

| Error Code | Description | Recovery |
|------------|-------------|----------|
| `.permissionFailure` | Insufficient permissions | Check share permissions |
| `.participantMayNeedVerification` | Participant not verified | Prompt to verify |
| `.missingEntitlement` | App missing entitlement | Fix in Xcode capabilities |

```swift
case .permissionFailure:
    // Check if trying to write to read-only share
    if isSharedRecord {
        showMessage("You don't have permission to edit this")
    }
    
case .participantMayNeedVerification:
    showMessage("Please verify your iCloud account")
```

## Resource Errors

| Error Code | Description | Recovery |
|------------|-------------|----------|
| `.quotaExceeded` | User's iCloud storage full | Prompt to free space |
| `.limitExceeded` | Operation too large | Reduce batch size |
| `.assetFileNotFound` | Asset file missing | Regenerate or remove |
| `.assetNotAvailable` | Asset not downloaded | Download first |
| `.tooManyParticipants` | Share participant limit | Remove participants |

```swift
case .quotaExceeded:
    showMessage("iCloud storage is full. Free up space to continue syncing.")
    
case .limitExceeded:
    // Reduce batch size and retry
    reduceBatchSize()
    retryOperation()
    
case .assetFileNotFound:
    if canRegenerateAsset {
        regenerateAssetAndRetry()
    } else {
        removeAssetField()
    }
```

### CloudKit Limits

| Resource | Limit |
|----------|-------|
| Record size | 1 MB |
| Asset size | 250 MB |
| Records per operation | 400 |
| Request size | 2 MB |
| Share participants | ~100 |

## Data Errors

| Error Code | Description | Recovery |
|------------|-------------|----------|
| `.unknownItem` | Record/zone doesn't exist | Create it or remove local |
| `.zoneNotFound` | Zone doesn't exist | Create zone first |
| `.invalidArguments` | Invalid operation parameters | Fix parameters |
| `.incompatibleVersion` | Schema mismatch | Update app/schema |
| `.constraintViolation` | Unique constraint violated | Resolve duplicate |
| `.referenceViolation` | Invalid reference | Fix reference |

```swift
case .unknownItem:
    // Record was deleted on another device
    deleteLocalRecord(recordID)
    
case .zoneNotFound:
    // Zone doesn't exist, create it
    createZone(zoneID)
    retryOperation()
    
case .invalidArguments:
    // Log for debugging - likely a code bug
    logError("Invalid arguments: \(ckError)")
```

## Error Handling Pattern

Complete error handler template:

```swift
func handleCloudKitError(_ error: Error, context: OperationContext) async {
    guard let ckError = error as? CKError else {
        // Generic error
        logError(error)
        return
    }
    
    switch ckError.code {
        
    // === TRANSIENT (auto-retry) ===
    case .networkUnavailable, .networkFailure:
        queueForRetryWhenOnline(context)
        
    case .serviceUnavailable, .requestRateLimited, .zoneBusy:
        let delay = ckError.retryAfterSeconds ?? 3.0
        scheduleRetry(after: delay, context: context)
        
    // === CONFLICTS ===
    case .serverRecordChanged:
        resolveConflict(
            server: ckError.serverRecord,
            client: ckError.clientRecord,
            ancestor: ckError.ancestorRecord
        )
        
    // === ACCOUNT ===
    case .notAuthenticated:
        await MainActor.run { showSignInRequired() }
        
    case .userDeletedZone:
        await resetAndResync()
        
    case .changeTokenExpired:
        await performFullSync()
        
    // === PARTIAL FAILURE ===
    case .partialFailure:
        if let partialErrors = ckError.partialErrorsByItemID {
            for (itemID, itemError) in partialErrors {
                await handleCloudKitError(itemError, context: context.forItem(itemID))
            }
        }
        
    // === RESOURCES ===
    case .quotaExceeded:
        await MainActor.run { showStorageFullAlert() }
        pauseSync()
        
    case .limitExceeded:
        reduceBatchSize()
        retryOperation(context)
        
    // === DATA ===
    case .unknownItem:
        handleDeletedItem(context.recordID)
        
    case .zoneNotFound:
        createZoneAndRetry(context.zoneID)
        
    // === PERMISSIONS ===
    case .permissionFailure:
        await MainActor.run { showPermissionDenied() }
        
    // === OTHER ===
    case .operationCancelled:
        // User or system cancelled, don't retry
        break
        
    case .internalError, .serverRejectedRequest:
        logError("Server error: \(ckError)")
        // May need manual intervention
        
    default:
        logError("Unhandled CloudKit error: \(ckError.code)")
    }
}
```

## Useful Extensions

```swift
extension CKError {
    var retryAfterSeconds: Double? {
        userInfo[CKErrorRetryAfterKey] as? Double
    }
    
    var partialErrorsByItemID: [AnyHashable: Error]? {
        userInfo[CKPartialErrorsByItemIDKey] as? [AnyHashable: Error]
    }
    
    var isTransient: Bool {
        switch code {
        case .networkUnavailable, .networkFailure, .serviceUnavailable,
             .requestRateLimited, .zoneBusy, .accountTemporarilyUnavailable:
            return true
        default:
            return false
        }
    }
    
    var shouldRetry: Bool {
        isTransient || code == .serverRecordChanged
    }
}
```
