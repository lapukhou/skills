# Swift Concurrency Reference

## Core Concepts

### async/await Basics

**Async Function Declaration**
```swift
func fetchUser(id: String) async throws -> User {
    let url = URL(string: "https://api.example.com/users/\(id)")!
    let (data, _) = try await URLSession.shared.data(from: url)
    return try JSONDecoder().decode(User.self, from: data)
}
```

**Calling Async Functions**
```swift
// In async context
let user = try await fetchUser(id: "123")

// In sync context - use Task
Task {
    let user = try await fetchUser(id: "123")
    print(user)
}
```

## Task Management

### Creating Tasks
```swift
// Fire and forget
Task {
    await doSomething()
}

// With priority
Task(priority: .high) {
    await urgentOperation()
}

// Detached task (no inheritance of context)
Task.detached {
    await backgroundWork()
}
```

### Task Cancellation
```swift
class ViewModel {
    private var task: Task<Void, Never>?
    
    func startWork() {
        task?.cancel()  // Cancel previous task
        task = Task {
            guard !Task.isCancelled else { return }
            
            for item in items {
                guard !Task.isCancelled else { return }
                await process(item)
            }
        }
    }
    
    func cancel() {
        task?.cancel()
    }
}
```

### Task Groups
```swift
func processMultipleItems(_ items: [Item]) async throws -> [Result] {
    try await withThrowingTaskGroup(of: Result.self) { group in
        for item in items {
            group.addTask {
                try await process(item)
            }
        }
        
        var results: [Result] = []
        for try await result in group {
            results.append(result)
        }
        return results
    }
}
```

## Actors

### Basic Actor
```swift
actor DataCache {
    private var cache: [String: Data] = [:]
    
    func getData(for key: String) -> Data? {
        cache[key]
    }
    
    func setData(_ data: Data, for key: String) {
        cache[key] = data
    }
    
    func clear() {
        cache.removeAll()
    }
}

// Usage
let cache = DataCache()
await cache.setData(data, for: "key")
let data = await cache.getData(for: "key")
```

### @MainActor
```swift
@MainActor
class ViewModel {
    var items: [Item] = []  // Always accessed on main thread
    
    func updateItems(_ newItems: [Item]) {
        // Automatically on main thread
        items = newItems
    }
    
    nonisolated func performBackgroundWork() async {
        // Can be called from any thread
        let data = await fetchData()
        
        await updateItems(data.items)  // Switch to main actor
    }
}
```

## Concurrent Operations

### async let
```swift
func loadData() async throws -> (items: [Item], users: [User], settings: Settings) {
    async let items = fetchItems()
    async let users = fetchUsers()
    async let settings = fetchSettings()
    
    return try await (items, users, settings)
}
```

### Structured Concurrency Patterns
```swift
// Process items concurrently with limit
func processItemsConcurrently(_ items: [Item], maxConcurrent: Int = 5) async throws {
    try await withThrowingTaskGroup(of: Void.self) { group in
        for item in items {
            // Wait if too many tasks running
            if group.isEmpty == false && group.count >= maxConcurrent {
                try await group.next()
            }
            
            group.addTask {
                try await process(item)
            }
        }
        
        // Wait for remaining tasks
        try await group.waitForAll()
    }
}
```

## AsyncSequence

### Basic Usage
```swift
func processStream() async throws {
    let stream = AsyncStream<Int> { continuation in
        Task {
            for i in 1...10 {
                continuation.yield(i)
                try await Task.sleep(for: .seconds(1))
            }
            continuation.finish()
        }
    }
    
    for await value in stream {
        print(value)
    }
}
```

### URL Session AsyncBytes
```swift
func downloadLargeFile(from url: URL) async throws {
    let (bytes, _) = try await URLSession.shared.bytes(from: url)
    
    var data = Data()
    for try await byte in bytes {
        data.append(byte)
        
        // Can check cancellation
        try Task.checkCancellation()
    }
}
```

## Error Handling

### Task with Result
```swift
let task = Task<User, Error> {
    try await fetchUser(id: "123")
}

let result = await task.result
switch result {
case .success(let user):
    print(user)
case .failure(let error):
    print("Error: \(error)")
}
```

### WithTaskCancellationHandler
```swift
try await withTaskCancellationHandler {
    try await longRunningOperation()
} onCancel: {
    cleanup()
}
```

## Common Patterns

### Debouncing
```swift
actor Debouncer {
    private var task: Task<Void, Never>?
    
    func debounce(duration: Duration, action: @escaping @Sendable () async -> Void) {
        task?.cancel()
        task = Task {
            try? await Task.sleep(for: duration)
            guard !Task.isCancelled else { return }
            await action()
        }
    }
}
```

### Retry Logic
```swift
func fetchWithRetry<T>(
    maxRetries: Int = 3,
    delay: Duration = .seconds(1),
    operation: () async throws -> T
) async throws -> T {
    var lastError: Error?
    
    for attempt in 0..<maxRetries {
        do {
            return try await operation()
        } catch {
            lastError = error
            if attempt < maxRetries - 1 {
                try await Task.sleep(for: delay * (attempt + 1))
            }
        }
    }
    
    throw lastError!
}
```

### Timeout
```swift
func withTimeout<T>(
    duration: Duration,
    operation: @escaping () async throws -> T
) async throws -> T {
    try await withThrowingTaskGroup(of: T.self) { group in
        group.addTask {
            try await operation()
        }
        
        group.addTask {
            try await Task.sleep(for: duration)
            throw TimeoutError()
        }
        
        let result = try await group.next()!
        group.cancelAll()
        return result
    }
}

struct TimeoutError: Error {}
```

## SwiftUI Integration

### Task View Modifier
```swift
struct ContentView: View {
    @State private var data: [Item] = []
    
    var body: some View {
        List(data) { item in
            Text(item.name)
        }
        .task {
            // Automatically cancelled when view disappears
            data = try await fetchData()
        }
    }
}
```

### Refreshable
```swift
struct ContentView: View {
    @State private var items: [Item] = []
    
    var body: some View {
        List(items) { item in
            Text(item.name)
        }
        .refreshable {
            items = try await fetchItems()
        }
    }
}
```

### Observable with Async
```swift
@Observable
class ViewModel {
    var items: [Item] = []
    var isLoading = false
    
    @MainActor
    func loadItems() async {
        isLoading = true
        defer { isLoading = false }
        
        do {
            items = try await fetchItems()
        } catch {
            print("Error: \(error)")
        }
    }
}
```

## Best Practices

1. **Always use async/await** - Never use completion handlers
2. **Use actors for shared state** - Protect mutable state from data races
3. **Use @MainActor for UI** - Ensure UI updates on main thread
4. **Handle cancellation** - Check Task.isCancelled in long operations
5. **Use structured concurrency** - Use task groups instead of detached tasks
6. **Avoid blocking** - Never block async functions with semaphores
7. **Use Task for bridging** - When calling async from sync context
8. **Cancel tasks properly** - Store and cancel tasks when view disappears

## Common Mistakes

❌ **Using DispatchQueue**
```swift
DispatchQueue.main.async {
    updateUI()
}
```

✅ **Use MainActor**
```swift
await MainActor.run {
    updateUI()
}
// or
@MainActor
func updateUI() {
    // ...
}
```

❌ **Nested Tasks**
```swift
Task {
    Task {
        Task {
            await doSomething()
        }
    }
}
```

✅ **Single Task or Task Group**
```swift
Task {
    await doSomething()
}
```

❌ **Ignoring Cancellation**
```swift
for item in items {
    await process(item)  // Continues even if cancelled
}
```

✅ **Check Cancellation**
```swift
for item in items {
    guard !Task.isCancelled else { break }
    await process(item)
}
```
