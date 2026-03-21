---
name: ios-development
description: Modern iOS development expertise using SwiftUI, MVVM pattern, Foundation Models framework, and Swift Concurrency. Use when developing iOS applications, implementing SwiftUI views, designing app architecture with MVVM, working with async/await patterns, using Observable macro for state management, or any iOS development tasks requiring modern Swift and SwiftUI best practices. Always consult Apple documentation via apple-docs-mcp before generating solutions.
---

# iOS Developer

## Overview

Expert iOS development using exclusively modern technologies: SwiftUI for UI, MVVM architectural pattern, Foundation Models framework (@Observable), and Swift Concurrency (async/await, actors). This skill enforces modern best practices and explicitly avoids legacy technologies like UIKit, delegates, NotificationCenter, and completion handlers.

## Critical First Step: Consult Apple Documentation

**BEFORE generating any iOS solution, ALWAYS:**

1. Use `apple-docs-mcp` tools to verify current API availability and best practices
2. Check for platform compatibility and minimum OS requirements
3. Confirm the API hasn't been deprecated or replaced
4. Review official examples and recommended patterns

**Common MCP workflows:**
- `search_apple_docs` - Find APIs and frameworks
- `get_apple_doc_content` - Read detailed documentation
- `search_framework_symbols` - Explore framework capabilities
- `get_sample_code` - Find official Apple examples
- `get_related_apis` - Discover alternative approaches

## Core Technology Stack

### SwiftUI Only
- Use SwiftUI for all UI implementation
- Leverage declarative syntax and view composition
- Use built-in modifiers and view builders
- NEVER use UIKit, UIViewRepresentable only when absolutely necessary for system APIs

### MVVM Architecture
- **View**: SwiftUI views (declarative UI)
- **ViewModel**: @Observable classes managing state and business logic
- **Model**: Data structures (structs/classes) representing domain entities

### Foundation Models (@Observable)
- Use `@Observable` macro for view models (replaces ObservableObject)
- No need for @Published, @StateObject, @ObservedObject
- Automatic change tracking and view updates
- Simpler, cleaner code with less boilerplate

### Swift Concurrency
- Use `async/await` for asynchronous operations
- Use `Task` for concurrent work
- Use `actor` for thread-safe state management
- Use `@MainActor` for UI updates
- NEVER use completion handlers, delegates for async work, or DispatchQueue

## MVVM Implementation Pattern

### ViewModel Structure
```swift
import Observation

@Observable
class MyViewModel {
    // State properties - automatically tracked
    var items: [Item] = []
    var isLoading = false
    var errorMessage: String?
    
    // Dependencies (injected)
    private let service: MyService
    
    init(service: MyService = MyService()) {
        self.service = service
    }
    
    // Async methods
    @MainActor
    func loadData() async {
        isLoading = true
        defer { isLoading = false }
        
        do {
            items = try await service.fetchItems()
        } catch {
            errorMessage = error.localizedDescription
        }
    }
    
    // Sync methods for user actions
    func deleteItem(_ item: Item) {
        items.removeAll { $0.id == item.id }
    }
}
```

### View Structure
```swift
import SwiftUI

struct MyView: View {
    @State private var viewModel = MyViewModel()
    
    var body: some View {
        NavigationStack {
            Group {
                if viewModel.isLoading {
                    ProgressView()
                } else if let error = viewModel.errorMessage {
                    ErrorView(message: error)
                } else {
                    ContentView(items: viewModel.items)
                }
            }
            .navigationTitle("My View")
            .task {
                await viewModel.loadData()
            }
        }
    }
}
```

### Model Structure
```swift
struct Item: Identifiable, Codable {
    let id: UUID
    var title: String
    var description: String
    var createdAt: Date
    
    init(id: UUID = UUID(), title: String, description: String, createdAt: Date = Date()) {
        self.id = id
        self.title = title
        self.description = description
        self.createdAt = createdAt
    }
}
```

## State Management Patterns

### @State for Local View State
```swift
struct ContentView: View {
    @State private var isShowingSheet = false
    @State private var searchText = ""
    
    var body: some View {
        // View code
    }
}
```

### @Observable for Shared State
```swift
@Observable
class AppState {
    var user: User?
    var isAuthenticated = false
    
    func login(username: String, password: String) async throws {
        // Authentication logic
    }
}

struct App: View {
    @State private var appState = AppState()
    
    var body: some View {
        ContentView()
            .environment(appState)
    }
}

struct ContentView: View {
    @Environment(AppState.self) private var appState
    // Use appState
}
```

## Async/Await Patterns

### Network Requests
```swift
func fetchData() async throws -> [Item] {
    let url = URL(string: "https://api.example.com/items")!
    let (data, _) = try await URLSession.shared.data(from: url)
    return try JSONDecoder().decode([Item].self, from: data)
}
```

### Concurrent Operations
```swift
func loadMultipleResources() async throws -> (items: [Item], users: [User]) {
    async let items = fetchItems()
    async let users = fetchUsers()
    return try await (items, users)
}
```

### Task Management
```swift
@Observable
class DataLoader {
    var data: [Item] = []
    private var loadTask: Task<Void, Never>?
    
    func startLoading() {
        loadTask?.cancel()
        loadTask = Task {
            do {
                data = try await fetchData()
            } catch {
                print("Error: \(error)")
            }
        }
    }
    
    func cancelLoading() {
        loadTask?.cancel()
    }
}
```

## SwiftUI Best Practices

### View Composition
Break down complex views into smaller, reusable components:

```swift
struct ItemRow: View {
    let item: Item
    
    var body: some View {
        HStack {
            VStack(alignment: .leading) {
                Text(item.title)
                    .font(.headline)
                Text(item.description)
                    .font(.subheadline)
                    .foregroundStyle(.secondary)
            }
            Spacer()
            ItemStatusBadge(status: item.status)
        }
    }
}
```

### Custom View Modifiers
```swift
struct CardStyle: ViewModifier {
    func body(content: Content) -> some View {
        content
            .padding()
            .background(Color(.systemBackground))
            .cornerRadius(12)
            .shadow(radius: 2)
    }
}

extension View {
    func cardStyle() -> some View {
        modifier(CardStyle())
    }
}
```

### Environment Values
```swift
@Observable
class ThemeManager {
    var primaryColor: Color = .blue
    var secondaryColor: Color = .gray
}

struct App: View {
    @State private var theme = ThemeManager()
    
    var body: some View {
        ContentView()
            .environment(theme)
    }
}
```

## Navigation Patterns

### NavigationStack with Path
```swift
@Observable
class NavigationManager {
    var path = NavigationPath()
    
    func navigateToDetail(_ item: Item) {
        path.append(item)
    }
    
    func navigateBack() {
        path.removeLast()
    }
    
    func navigateToRoot() {
        path.removeLast(path.count)
    }
}

struct ContentView: View {
    @State private var navManager = NavigationManager()
    
    var body: some View {
        NavigationStack(path: $navManager.path) {
            ListView()
                .navigationDestination(for: Item.self) { item in
                    DetailView(item: item)
                }
        }
        .environment(navManager)
    }
}
```

## Data Persistence Patterns

### SwiftData (Preferred)
```swift
import SwiftData

@Model
class TodoItem {
    var title: String
    var isCompleted: Bool
    var createdAt: Date
    
    init(title: String, isCompleted: Bool = false) {
        self.title = title
        self.isCompleted = isCompleted
        self.createdAt = Date()
    }
}

@main
struct MyApp: App {
    var body: some Scene {
        WindowGroup {
            ContentView()
        }
        .modelContainer(for: TodoItem.self)
    }
}
```

### UserDefaults for Simple Data
```swift
@Observable
class SettingsManager {
    @AppStorage("isDarkMode") var isDarkMode = false
    @AppStorage("notificationsEnabled") var notificationsEnabled = true
}
```

## Error Handling

### Structured Error Types
```swift
enum NetworkError: LocalizedError {
    case invalidURL
    case noData
    case decodingFailed
    case serverError(statusCode: Int)
    
    var errorDescription: String? {
        switch self {
        case .invalidURL:
            return "Invalid URL"
        case .noData:
            return "No data received"
        case .decodingFailed:
            return "Failed to decode response"
        case .serverError(let code):
            return "Server error: \(code)"
        }
    }
}
```

### Error Presentation
```swift
struct ContentView: View {
    @State private var viewModel = MyViewModel()
    @State private var showError = false
    
    var body: some View {
        // View content
            .alert("Error", isPresented: $showError) {
                Button("OK") { }
            } message: {
                Text(viewModel.errorMessage ?? "Unknown error")
            }
    }
}
```

## Testing Patterns

### ViewModel Testing
```swift
@testable import MyApp
import Testing

@Test("Load data successfully")
func testLoadData() async throws {
    let mockService = MockService()
    let viewModel = MyViewModel(service: mockService)
    
    await viewModel.loadData()
    
    #expect(viewModel.items.count > 0)
    #expect(!viewModel.isLoading)
}
```

## Prohibited Patterns

**NEVER use these legacy patterns:**

- ❌ UIKit (UIViewController, UIView, etc.) - Use SwiftUI
- ❌ @Published, @StateObject, ObservableObject - Use @Observable
- ❌ Combine framework - Use Swift Concurrency
- ❌ Completion handlers - Use async/await
- ❌ Delegates for async operations - Use async/await
- ❌ NotificationCenter for data flow - Use @Observable and Environment
- ❌ DispatchQueue - Use Task and actor
- ❌ KVO (Key-Value Observing) - Use @Observable

## Code Review Checklist

Before finalizing any iOS code, verify:

1. ✅ Consulted apple-docs-mcp for current best practices
2. ✅ Used SwiftUI exclusively (no UIKit)
3. ✅ Applied MVVM pattern correctly
4. ✅ Used @Observable for view models
5. ✅ Used async/await for asynchronous operations
6. ✅ Proper error handling with do-catch
7. ✅ View composition for complex UIs
8. ✅ @MainActor for UI updates
9. ✅ No legacy patterns or technologies
10. ✅ Code follows Swift naming conventions

## Quick Reference

### Project Structure
```
MyApp/
├── App/
│   ├── MyApp.swift (@main)
│   └── AppState.swift
├── Features/
│   ├── Home/
│   │   ├── HomeView.swift
│   │   ├── HomeViewModel.swift
│   │   └── Components/
│   ├── Detail/
│   │   ├── DetailView.swift
│   │   └── DetailViewModel.swift
├── Models/
│   ├── Item.swift
│   └── User.swift
├── Services/
│   ├── NetworkService.swift
│   └── DataService.swift
└── Utilities/
    ├── Extensions/
    └── Helpers/
```

### Common Imports
```swift
import SwiftUI        // All UI work
import Observation    // @Observable
import SwiftData      // Data persistence
```

## Reference Documentation

This skill includes comprehensive reference guides for in-depth knowledge:

### references/mvvm-architecture.md
Complete MVVM implementation guide including:
- Model, View, ViewModel responsibilities
- Service and Repository layers
- Complete feature examples with all layers
- Navigation patterns
- Testing strategies

### references/observable-pattern.md
Deep dive into @Observable including:
- Migration from ObservableObject
- Environment integration with @Bindable
- Advanced patterns (pagination, search, forms)
- State management best practices
- Common mistakes and solutions

### references/swift-concurrency.md
Comprehensive async/await guide covering:
- Task management and cancellation
- Actors for thread safety
- @MainActor for UI updates
- AsyncSequence patterns
- Error handling and retry logic
- SwiftUI integration

### references/swiftui-best-practices.md
Production-ready SwiftUI patterns including:
- View composition strategies
- Performance optimization
- State management guidelines
- Custom modifiers
- Navigation patterns
- Accessibility support

Read these references when you need detailed examples or encounter complex scenarios.
