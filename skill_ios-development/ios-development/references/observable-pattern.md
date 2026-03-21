# @Observable Pattern Reference

## Overview

The `@Observable` macro (introduced in iOS 17) is the modern replacement for `ObservableObject` protocol. It provides automatic change tracking with less boilerplate and better performance.

## Basic Usage

### Simple Observable Class
```swift
import Observation

@Observable
class CounterViewModel {
    var count = 0
    var isEnabled = true
    
    func increment() {
        count += 1
    }
    
    func reset() {
        count = 0
    }
}
```

### Using in SwiftUI
```swift
struct ContentView: View {
    @State private var viewModel = CounterViewModel()
    
    var body: some View {
        VStack {
            Text("Count: \(viewModel.count)")
            Button("Increment") {
                viewModel.increment()
            }
        }
    }
}
```

## Key Differences from ObservableObject

### Old Way (ObservableObject)
```swift
class OldViewModel: ObservableObject {
    @Published var count = 0
    @Published var name = ""
}

struct OldView: View {
    @StateObject private var viewModel = OldViewModel()
    // or @ObservedObject var viewModel: OldViewModel
}
```

### New Way (@Observable)
```swift
@Observable
class NewViewModel {
    var count = 0  // No @Published needed
    var name = ""
}

struct NewView: View {
    @State private var viewModel = NewViewModel()
    // Just @State, simpler!
}
```

## Advanced Patterns

### Computed Properties
```swift
@Observable
class UserViewModel {
    var firstName = ""
    var lastName = ""
    
    // Computed property - automatically tracked
    var fullName: String {
        "\(firstName) \(lastName)"
    }
}
```

### Private Properties
```swift
@Observable
class DataViewModel {
    // Private stored properties are still observable
    private(set) var data: [Item] = []
    
    // Private computed properties
    private var internalCache: [String: Any] = [:]
    
    func updateData(_ newData: [Item]) {
        data = newData
    }
}
```

### Async Operations
```swift
@Observable
class NetworkViewModel {
    var items: [Item] = []
    var isLoading = false
    var errorMessage: String?
    
    @MainActor
    func fetchItems() async {
        isLoading = true
        errorMessage = nil
        
        defer { isLoading = false }
        
        do {
            items = try await networkService.fetchItems()
        } catch {
            errorMessage = error.localizedDescription
        }
    }
}
```

## Environment Integration

### Providing Observable to Environment
```swift
@Observable
class AppState {
    var user: User?
    var isAuthenticated = false
}

@main
struct MyApp: App {
    @State private var appState = AppState()
    
    var body: some Scene {
        WindowGroup {
            ContentView()
                .environment(appState)
        }
    }
}
```

### Accessing from Environment
```swift
struct ContentView: View {
    @Environment(AppState.self) private var appState
    
    var body: some View {
        if appState.isAuthenticated {
            HomeView()
        } else {
            LoginView()
        }
    }
}
```

### Bindable for Two-Way Binding
```swift
struct SettingsView: View {
    @Environment(AppState.self) private var appState
    
    var body: some View {
        // For read-only access
        Text(appState.user?.name ?? "Guest")
        
        // For two-way binding
        @Bindable var appState = appState
        Toggle("Notifications", isOn: $appState.notificationsEnabled)
    }
}
```

## Common Patterns

### ViewModel with Dependencies
```swift
@Observable
class ItemListViewModel {
    var items: [Item] = []
    var isLoading = false
    
    private let repository: ItemRepository
    private let analytics: AnalyticsService
    
    init(
        repository: ItemRepository = ItemRepository(),
        analytics: AnalyticsService = AnalyticsService()
    ) {
        self.repository = repository
        self.analytics = analytics
    }
    
    @MainActor
    func loadItems() async {
        isLoading = true
        defer { isLoading = false }
        
        analytics.track("items_loading_started")
        items = await repository.fetchItems()
        analytics.track("items_loading_completed")
    }
}
```

### State Machine Pattern
```swift
@Observable
class LoadingViewModel {
    enum State {
        case idle
        case loading
        case loaded([Item])
        case error(Error)
    }
    
    var state: State = .idle
    
    @MainActor
    func load() async {
        state = .loading
        
        do {
            let items = try await fetchItems()
            state = .loaded(items)
        } catch {
            state = .error(error)
        }
    }
}

struct ContentView: View {
    @State private var viewModel = LoadingViewModel()
    
    var body: some View {
        Group {
            switch viewModel.state {
            case .idle:
                Button("Load") { Task { await viewModel.load() } }
            case .loading:
                ProgressView()
            case .loaded(let items):
                List(items) { item in Text(item.name) }
            case .error(let error):
                ErrorView(error: error)
            }
        }
    }
}
```

### Pagination
```swift
@Observable
class PaginatedListViewModel {
    var items: [Item] = []
    var isLoading = false
    var canLoadMore = true
    
    private var currentPage = 0
    private let pageSize = 20
    
    @MainActor
    func loadInitial() async {
        guard !isLoading else { return }
        
        isLoading = true
        items = []
        currentPage = 0
        
        await loadPage()
    }
    
    @MainActor
    func loadMore() async {
        guard !isLoading, canLoadMore else { return }
        
        isLoading = true
        currentPage += 1
        
        await loadPage()
    }
    
    private func loadPage() async {
        defer { isLoading = false }
        
        do {
            let newItems = try await fetchItems(
                page: currentPage,
                size: pageSize
            )
            
            if currentPage == 0 {
                items = newItems
            } else {
                items.append(contentsOf: newItems)
            }
            
            canLoadMore = newItems.count == pageSize
        } catch {
            canLoadMore = false
        }
    }
}
```

### Search with Debouncing
```swift
@Observable
class SearchViewModel {
    var searchQuery = "" {
        didSet {
            Task { await performSearch() }
        }
    }
    
    var results: [Item] = []
    var isSearching = false
    
    private var searchTask: Task<Void, Never>?
    
    @MainActor
    private func performSearch() async {
        // Cancel previous search
        searchTask?.cancel()
        
        guard !searchQuery.isEmpty else {
            results = []
            return
        }
        
        searchTask = Task {
            // Debounce
            try? await Task.sleep(for: .milliseconds(300))
            guard !Task.isCancelled else { return }
            
            isSearching = true
            defer { isSearching = false }
            
            do {
                results = try await searchService.search(searchQuery)
            } catch {
                results = []
            }
        }
    }
}
```

### Form Validation
```swift
@Observable
class FormViewModel {
    var email = ""
    var password = ""
    var confirmPassword = ""
    
    var emailError: String? {
        guard !email.isEmpty else { return nil }
        return email.contains("@") ? nil : "Invalid email"
    }
    
    var passwordError: String? {
        guard !password.isEmpty else { return nil }
        return password.count >= 8 ? nil : "Password too short"
    }
    
    var confirmPasswordError: String? {
        guard !confirmPassword.isEmpty else { return nil }
        return password == confirmPassword ? nil : "Passwords don't match"
    }
    
    var isValid: Bool {
        emailError == nil &&
        passwordError == nil &&
        confirmPasswordError == nil &&
        !email.isEmpty &&
        !password.isEmpty
    }
}
```

## Working with Collections

### Observable Collection Changes
```swift
@Observable
class TodoListViewModel {
    var todos: [Todo] = []
    
    func addTodo(_ title: String) {
        let todo = Todo(title: title)
        todos.append(todo)  // SwiftUI updates automatically
    }
    
    func removeTodo(_ todo: Todo) {
        todos.removeAll { $0.id == todo.id }
    }
    
    func toggleTodo(_ todo: Todo) {
        if let index = todos.firstIndex(where: { $0.id == todo.id }) {
            todos[index].isCompleted.toggle()
        }
    }
}
```

### Filtering and Sorting
```swift
@Observable
class FilteredListViewModel {
    var allItems: [Item] = []
    var filterText = ""
    var sortOrder: SortOrder = .ascending
    
    var filteredItems: [Item] {
        let filtered = filterText.isEmpty 
            ? allItems 
            : allItems.filter { $0.name.localizedCaseInsensitiveContains(filterText) }
        
        return filtered.sorted { 
            sortOrder == .ascending 
                ? $0.name < $1.name 
                : $0.name > $1.name 
        }
    }
}
```

## Testing Observables

### Basic Testing
```swift
@testable import MyApp
import Testing

@Test("Counter increments correctly")
func testCounterIncrement() {
    let viewModel = CounterViewModel()
    
    viewModel.increment()
    #expect(viewModel.count == 1)
    
    viewModel.increment()
    #expect(viewModel.count == 2)
}

@Test("Loading state updates correctly")
func testLoadingState() async {
    let viewModel = DataViewModel()
    
    #expect(!viewModel.isLoading)
    
    await viewModel.loadData()
    
    #expect(!viewModel.isLoading)
    #expect(viewModel.items.count > 0)
}
```

## Best Practices

1. **Use @State in views** - For @Observable objects, use `@State` not `@StateObject`
2. **Use @MainActor for UI updates** - Mark async functions that update UI properties
3. **Keep ViewModels focused** - One ViewModel per feature/screen
4. **Use computed properties** - For derived state, they're automatically tracked
5. **Dependency injection** - Pass dependencies through initializer
6. **Private(set) for internal state** - Expose read-only when appropriate
7. **Use Environment for shared state** - For app-wide state

## Migration from ObservableObject

### Before (ObservableObject)
```swift
class OldViewModel: ObservableObject {
    @Published var name = ""
    @Published var items: [Item] = []
    
    private var cancellables = Set<AnyCancellable>()
}

struct OldView: View {
    @StateObject private var viewModel = OldViewModel()
}
```

### After (@Observable)
```swift
@Observable
class NewViewModel {
    var name = ""
    var items: [Item] = []
}

struct NewView: View {
    @State private var viewModel = NewViewModel()
}
```

## Common Mistakes

❌ **Using @Published**
```swift
@Observable
class ViewModel {
    @Published var count = 0  // Not needed!
}
```

✅ **Just declare the property**
```swift
@Observable
class ViewModel {
    var count = 0  // Automatically observable
}
```

❌ **Using @StateObject**
```swift
struct View: View {
    @StateObject private var viewModel = ViewModel()
}
```

✅ **Use @State**
```swift
struct View: View {
    @State private var viewModel = ViewModel()
}
```

❌ **Forgetting @MainActor for UI updates**
```swift
@Observable
class ViewModel {
    var items: [Item] = []
    
    func loadItems() async {
        items = try await fetch()  // May not update UI!
    }
}
```

✅ **Use @MainActor**
```swift
@Observable
class ViewModel {
    var items: [Item] = []
    
    @MainActor
    func loadItems() async {
        items = try await fetch()  // Guaranteed on main thread
    }
}
```
