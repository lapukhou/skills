# CloudKit Query Predicates Reference

NSPredicate patterns for CKQuery operations.

## Table of Contents

1. [Supported Operators](#supported-operators)
2. [Field Comparisons](#field-comparisons)
3. [String Operations](#string-operations)
4. [Collection Operations](#collection-operations)
5. [Location Queries](#location-queries)
6. [Reference Queries](#reference-queries)
7. [Full-Text Search](#full-text-search)
8. [Compound Predicates](#compound-predicates)
9. [Best Practices](#best-practices)

## Supported Operators

CloudKit supports a subset of NSPredicate:

| Operator | Example | Notes |
|----------|---------|-------|
| `=`, `==` | `title == "Hello"` | Equality |
| `!=`, `<>` | `status != "archived"` | Inequality |
| `<`, `>`, `<=`, `>=` | `count > 5` | Comparison |
| `BEGINSWITH` | `name BEGINSWITH "A"` | String prefix |
| `IN` | `status IN {"active", "pending"}` | Value in set |
| `CONTAINS` | `tags CONTAINS "swift"` | Array contains |
| `AND`, `&&` | `a == 1 AND b == 2` | Logical AND |
| `OR`, `\|\|` | `a == 1 OR b == 2` | Logical OR |
| `NOT`, `!` | `NOT archived` | Logical NOT |

**Not Supported**: `ENDSWITH`, `LIKE`, `MATCHES`, regular expressions, subqueries

## Field Comparisons

### Equality

```swift
// String equality (case-insensitive)
NSPredicate(format: "title == %@", "Hello World")

// Number comparison
NSPredicate(format: "count == %d", 42)
NSPredicate(format: "price >= %f", 9.99)

// Date comparison
NSPredicate(format: "createdAt > %@", oneWeekAgo)
NSPredicate(format: "dueDate <= %@", Date())

// Boolean
NSPredicate(format: "isActive == %@", NSNumber(value: true))
NSPredicate(format: "isActive == YES")
NSPredicate(format: "isActive == 1")
```

### Nil Checks

```swift
// Check for nil
NSPredicate(format: "deletedAt == nil")

// Check for non-nil
NSPredicate(format: "imageAsset != nil")
```

### Range

```swift
// Between (using AND)
NSPredicate(format: "price >= %f AND price <= %f", minPrice, maxPrice)

// BETWEEN operator (alternative)
NSPredicate(format: "price BETWEEN %@", [minPrice, maxPrice])
```

## String Operations

### Prefix Matching (BEGINSWITH)

```swift
// Case-sensitive
NSPredicate(format: "title BEGINSWITH %@", "Hello")

// Case-insensitive
NSPredicate(format: "title BEGINSWITH[c] %@", "hello")

// Using key path substitution
NSPredicate(format: "%K BEGINSWITH %@", "title", searchTerm)
```

**Note**: Only `BEGINSWITH` is supported. Use full-text search for other string matching.

## Collection Operations

### IN Operator

```swift
// Value in list
let statuses = ["active", "pending", "review"]
NSPredicate(format: "status IN %@", statuses)

// Record ID in list
let recordIDs = [id1, id2, id3].map { $0.recordName }
NSPredicate(format: "recordID.recordName IN %@", recordIDs)
```

### CONTAINS (Array Fields)

```swift
// Array field contains value
NSPredicate(format: "tags CONTAINS %@", "swift")

// ANY syntax
NSPredicate(format: "ANY tags == %@", "swift")

// Multiple values (AND)
NSPredicate(format: "tags CONTAINS %@ AND tags CONTAINS %@", "swift", "ios")

// Multiple values (OR)
NSPredicate(format: "ANY %@ IN tags", ["swift", "ios"])
```

## Location Queries

### Distance-Based Query

```swift
import CoreLocation

let centerLocation = CLLocation(latitude: 37.7749, longitude: -122.4194)
let radiusKm: Double = 10.0

// distanceToLocation:fromLocation: function
let predicate = NSPredicate(
    format: "distanceToLocation:fromLocation:(location, %@) < %f",
    centerLocation,
    radiusKm * 1000 // Convert to meters
)

let query = CKQuery(recordType: "Place", predicate: predicate)
```

### Sort by Distance

```swift
let sortDescriptor = CKLocationSortDescriptor(
    key: "location",
    relativeLocation: centerLocation
)
query.sortDescriptors = [sortDescriptor]
```

## Reference Queries

### Match by Reference

```swift
// Find records referencing a specific record
let parentReference = CKRecord.Reference(
    recordID: parentRecordID,
    action: .none
)
NSPredicate(format: "parent == %@", parentReference)

// Find children of a record
NSPredicate(format: "parentRef == %@", parentReference)
```

### Match by Record ID

```swift
// Match specific record
NSPredicate(format: "recordID == %@", targetRecordID)

// Match by record name
NSPredicate(format: "recordID.recordName == %@", "unique-record-name")
```

## Full-Text Search

### Token Search with `self`

Searches all indexed string fields:

```swift
// Single token
NSPredicate(format: "self CONTAINS %@", "swift")

// Multiple tokens (OR - matches either)
NSPredicate(format: "self CONTAINS %@", "swift ios") // Matches "swift" OR "ios"

// Multiple tokens (AND - matches all)
NSPredicate(format: "self CONTAINS %@ AND self CONTAINS %@", "swift", "ios")
```

### Tokenization Notes

- Tokens are case-insensitive
- Tokens are diacritic-insensitive
- Stop words are ignored (a, the, is, etc.)
- Minimum token length applies

### Configure Full-Text Search

In CloudKit Console:
1. Select record type
2. Click field settings
3. Enable "Searchable" for string fields

## Compound Predicates

### Using NSCompoundPredicate

```swift
// AND
let predicate1 = NSPredicate(format: "status == %@", "active")
let predicate2 = NSPredicate(format: "priority > %d", 5)
let andPredicate = NSCompoundPredicate(andPredicateWithSubpredicates: [predicate1, predicate2])

// OR
let orPredicate = NSCompoundPredicate(orPredicateWithSubpredicates: [predicate1, predicate2])

// NOT
let notPredicate = NSCompoundPredicate(notPredicateWithSubpredicate: predicate1)
```

### Complex Example

```swift
// (status == "active" AND priority > 5) OR (status == "urgent")
let activePriority = NSCompoundPredicate(andPredicateWithSubpredicates: [
    NSPredicate(format: "status == %@", "active"),
    NSPredicate(format: "priority > %d", 5)
])
let urgent = NSPredicate(format: "status == %@", "urgent")
let finalPredicate = NSCompoundPredicate(orPredicateWithSubpredicates: [activePriority, urgent])
```

## Best Practices

### 1. Use Indexes

Ensure queried fields are indexed in CloudKit Console. Un-indexed queries are slow.

```swift
// Good: indexed field
NSPredicate(format: "status == %@", "active")

// Bad: querying computed or un-indexed field
NSPredicate(format: "LOWER(title) == %@", "hello") // LOWER not supported anyway
```

### 2. Fetch All Records

```swift
// TRUEPREDICATE returns all records of type
let predicate = NSPredicate(format: "TRUEPREDICATE")
let query = CKQuery(recordType: "Note", predicate: predicate)
```

### 3. Pagination with Cursors

```swift
func fetchAllRecords(query: CKQuery) async throws -> [CKRecord] {
    var allRecords: [CKRecord] = []
    var cursor: CKQueryOperation.Cursor? = nil
    
    repeat {
        let (records, nextCursor) = try await database.records(
            matching: query,
            desiredKeys: nil,
            resultsLimit: CKQueryOperation.maximumResults
        )
        
        for (_, result) in records {
            if case .success(let record) = result {
                allRecords.append(record)
            }
        }
        
        cursor = nextCursor
    } while cursor != nil
    
    return allRecords
}
```

### 4. Limit Returned Fields

```swift
let operation = CKQueryOperation(query: query)
operation.desiredKeys = ["title", "status", "createdAt"] // Only fetch needed fields
```

### 5. Avoid Complex Predicates

CloudKit has predicate complexity limits. Simplify when possible:

```swift
// Instead of many OR conditions
// Bad: status IN {"a", "b", "c", "d", "e", "f", "g", "h", "i", "j"}

// Better: Use fewer conditions or multiple queries
let activeQuery = CKQuery(recordType: "Item", predicate: NSPredicate(format: "isActive == YES"))
```

### 6. Safe Format Strings

```swift
// Use %K for key names to avoid injection
let fieldName = "title"
let value = userInput
NSPredicate(format: "%K == %@", fieldName, value)

// Never interpolate user input directly
// Bad: NSPredicate(format: "\(userInput) == 'value'")
```

## Common Patterns

### Recent Items

```swift
let oneWeekAgo = Calendar.current.date(byAdding: .day, value: -7, to: Date())!
NSPredicate(format: "modifiedAt > %@", oneWeekAgo as NSDate)
```

### Unread Items

```swift
NSPredicate(format: "readAt == nil AND createdAt > %@", lastReadDate as NSDate)
```

### User's Items

```swift
// Using creator reference
NSPredicate(format: "creatorUserRecordID == %@", userRecordID)
```

### Search with Filter

```swift
let searchPredicate = NSPredicate(format: "self CONTAINS %@", searchTerm)
let filterPredicate = NSPredicate(format: "status == %@", "active")
let combined = NSCompoundPredicate(andPredicateWithSubpredicates: [searchPredicate, filterPredicate])
```
