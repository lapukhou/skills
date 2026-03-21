# SwiftUI Best Practices Reference

## View Composition

### Break Down Complex Views
```swift
// ❌ Bad - monolithic view
struct UserProfileView: View {
    let user: User
    
    var body: some View {
        VStack {
            AsyncImage(url: user.avatarURL) { image in
                image.resizable().scaledToFill()
            } placeholder: {
                ProgressView()
            }
            .frame(width: 100, height: 100)
            .clipShape(Circle())
            
            Text(user.name).font(.title).bold()
            Text(user.bio).font(.body).foregroundStyle(.secondary)
            
            HStack {
                VStack {
                    Text("\(user.followersCount)")
                    Text("Followers")
                }
                VStack {
                    Text("\(user.followingCount)")
                    Text("Following")
                }
            }
        }
    }
}

// ✅ Good - composed from smaller views
struct UserProfileView: View {
    let user: User
    
    var body: some View {
        VStack(spacing: 20) {
            UserAvatar(url: user.avatarURL, size: 100)
            UserInfo(user: user)
            UserStats(user: user)
        }
    }
}

struct UserAvatar: View {
    let url: URL?
    let size: CGFloat
    
    var body: some View {
        AsyncImage(url: url) { image in
            image.resizable().scaledToFill()
        } placeholder: {
            ProgressView()
        }
        .frame(width: size, height: size)
        .clipShape(Circle())
    }
}
```

### Extract Reusable Components
```swift
struct EmptyStateView: View {
    let title: String
    let message: String
    let systemImage: String
    let action: (() -> Void)?
    
    var body: some View {
        VStack(spacing: 16) {
            Image(systemName: systemImage)
                .font(.system(size: 64))
                .foregroundStyle(.secondary)
            
            Text(title)
                .font(.title2)
                .bold()
            
            Text(message)
                .font(.body)
                .foregroundStyle(.secondary)
                .multilineTextAlignment(.center)
            
            if let action {
                Button("Try Again", action: action)
                    .buttonStyle(.borderedProminent)
            }
        }
        .padding()
    }
}
```

## Performance Optimization

### Use @ViewBuilder for Complex Content
```swift
struct ConditionalContent: View {
    let condition: Bool
    
    @ViewBuilder
    var content: some View {
        if condition {
            ComplexView()
        } else {
            SimpleView()
        }
    }
    
    var body: some View {
        content
    }
}
```

### Avoid Heavy Computation in Body
```swift
// ❌ Bad - computation in body
struct ItemListView: View {
    let items: [Item]
    
    var body: some View {
        let sortedItems = items.sorted { $0.name < $1.name }
        let filteredItems = sortedItems.filter { $0.isActive }
        
        List(filteredItems) { item in
            Text(item.name)
        }
    }
}

// ✅ Good - use computed property or ViewModel
struct ItemListView: View {
    let items: [Item]
    
    private var processedItems: [Item] {
        items
            .filter { $0.isActive }
            .sorted { $0.name < $1.name }
    }
    
    var body: some View {
        List(processedItems) { item in
            Text(item.name)
        }
    }
}
```

### Use Lazy Stacks for Long Lists
```swift
// For dynamic content
ScrollView {
    LazyVStack {
        ForEach(items) { item in
            ItemRow(item: item)
        }
    }
}

// For fixed content, use List
List(items) { item in
    ItemRow(item: item)
}
```

## State Management

### Choose the Right Property Wrapper
```swift
struct ExampleView: View {
    // Local mutable state
    @State private var counter = 0
    
    // Shared observable object
    @State private var viewModel = MyViewModel()
    
    // Environment values
    @Environment(\.dismiss) private var dismiss
    @Environment(AppState.self) private var appState
    
    // Two-way binding for observable
    @Bindable var settings: Settings
    
    // App storage for persistence
    @AppStorage("isDarkMode") private var isDarkMode = false
    
    var body: some View {
        // View code
    }
}
```

### Keep State Minimal
```swift
// ❌ Bad - redundant state
struct SearchView: View {
    @State private var query = ""
    @State private var results: [Item] = []
    @State private var filteredResults: [Item] = []  // Redundant!
    
    var body: some View {
        // ...
    }
}

// ✅ Good - derive what you can
struct SearchView: View {
    @State private var query = ""
    @State private var results: [Item] = []
    
    private var filteredResults: [Item] {
        query.isEmpty ? results : results.filter { 
            $0.name.localizedCaseInsensitiveContains(query) 
        }
    }
    
    var body: some View {
        // ...
    }
}
```

## Custom Modifiers

### Create Reusable Modifiers
```swift
struct CardModifier: ViewModifier {
    let backgroundColor: Color
    let cornerRadius: CGFloat
    
    func body(content: Content) -> some View {
        content
            .padding()
            .background(backgroundColor)
            .cornerRadius(cornerRadius)
            .shadow(color: .black.opacity(0.1), radius: 5, y: 2)
    }
}

extension View {
    func card(
        backgroundColor: Color = .white,
        cornerRadius: CGFloat = 12
    ) -> some View {
        modifier(CardModifier(
            backgroundColor: backgroundColor,
            cornerRadius: cornerRadius
        ))
    }
}

// Usage
Text("Hello")
    .card()
```

### Common Modifier Patterns
```swift
extension View {
    // Loading overlay
    func loading(_ isLoading: Bool) -> some View {
        overlay {
            if isLoading {
                ProgressView()
                    .frame(maxWidth: .infinity, maxHeight: .infinity)
                    .background(Color.black.opacity(0.2))
            }
        }
    }
    
    // Error alert
    func errorAlert(error: Binding<Error?>) -> some View {
        alert("Error", isPresented: .constant(error.wrappedValue != nil)) {
            Button("OK") { error.wrappedValue = nil }
        } message: {
            if let error = error.wrappedValue {
                Text(error.localizedDescription)
            }
        }
    }
}
```

## Navigation

### Modern NavigationStack
```swift
@Observable
class Router {
    var path = NavigationPath()
    
    func navigate(to route: Route) {
        path.append(route)
    }
    
    func navigateBack() {
        if !path.isEmpty {
            path.removeLast()
        }
    }
    
    func navigateToRoot() {
        path.removeLast(path.count)
    }
}

enum Route: Hashable {
    case detail(Item)
    case settings
    case profile(UUID)
}

struct ContentView: View {
    @State private var router = Router()
    
    var body: some View {
        NavigationStack(path: $router.path) {
            HomeView()
                .navigationDestination(for: Route.self) { route in
                    switch route {
                    case .detail(let item):
                        DetailView(item: item)
                    case .settings:
                        SettingsView()
                    case .profile(let id):
                        ProfileView(userId: id)
                    }
                }
        }
        .environment(router)
    }
}
```

### Sheet and FullScreenCover
```swift
struct ContentView: View {
    @State private var showSheet = false
    @State private var selectedItem: Item?
    
    var body: some View {
        Button("Show Sheet") {
            showSheet = true
        }
        .sheet(isPresented: $showSheet) {
            SheetView()
        }
        .sheet(item: $selectedItem) { item in
            DetailView(item: item)
        }
    }
}
```

## Lists and Forms

### List Best Practices
```swift
struct ItemListView: View {
    let items: [Item]
    
    var body: some View {
        List {
            // Sections
            Section("Active") {
                ForEach(items.filter(\.isActive)) { item in
                    ItemRow(item: item)
                }
            }
            
            Section("Inactive") {
                ForEach(items.filter { !$0.isActive }) { item in
                    ItemRow(item: item)
                }
            }
        }
        // Built-in search
        .searchable(text: $searchQuery)
        // Pull to refresh
        .refreshable {
            await loadItems()
        }
    }
}
```

### Swipe Actions
```swift
List(items) { item in
    ItemRow(item: item)
        .swipeActions(edge: .trailing) {
            Button(role: .destructive) {
                delete(item)
            } label: {
                Label("Delete", systemImage: "trash")
            }
            
            Button {
                share(item)
            } label: {
                Label("Share", systemImage: "square.and.arrow.up")
            }
        }
}
```

## Async Operations

### Task Modifier
```swift
struct ContentView: View {
    @State private var data: [Item] = []
    
    var body: some View {
        List(data) { item in
            Text(item.name)
        }
        .task {
            // Automatically cancelled when view disappears
            do {
                data = try await fetchData()
            } catch {
                print("Error: \(error)")
            }
        }
    }
}
```

### Multiple Tasks
```swift
struct DashboardView: View {
    @State private var users: [User] = []
    @State private var posts: [Post] = []
    
    var body: some View {
        // View content
            .task(id: userId) {
                users = try await fetchUsers()
            }
            .task(id: postId) {
                posts = try await fetchPosts()
            }
    }
}
```

## Animations

### Simple Animations
```swift
struct AnimatedView: View {
    @State private var isExpanded = false
    
    var body: some View {
        VStack {
            Button("Toggle") {
                withAnimation(.spring(response: 0.3)) {
                    isExpanded.toggle()
                }
            }
            
            if isExpanded {
                Text("Expanded content")
                    .transition(.scale.combined(with: .opacity))
            }
        }
    }
}
```

### Custom Transitions
```swift
extension AnyTransition {
    static var slideAndFade: AnyTransition {
        .asymmetric(
            insertion: .move(edge: .trailing).combined(with: .opacity),
            removal: .move(edge: .leading).combined(with: .opacity)
        )
    }
}
```

## Layout

### GeometryReader Usage
```swift
// ❌ Avoid wrapping entire view
struct BadView: View {
    var body: some View {
        GeometryReader { geometry in
            VStack {
                // Content
            }
        }
    }
}

// ✅ Use only where needed
struct GoodView: View {
    var body: some View {
        VStack {
            Text("Header")
            
            GeometryReader { geometry in
                CustomShape()
                    .frame(width: geometry.size.width)
            }
            .frame(height: 200)
            
            Text("Footer")
        }
    }
}
```

### Layout Priority
```swift
HStack {
    Text("Long text that should truncate")
        .lineLimit(1)
        .layoutPriority(1)  // Higher priority
    
    Spacer()
    
    Button("Action") { }
        .layoutPriority(2)  // Don't shrink
}
```

## Previews

### Multiple Preview Configurations
```swift
#Preview("Light Mode") {
    ContentView()
        .preferredColorScheme(.light)
}

#Preview("Dark Mode") {
    ContentView()
        .preferredColorScheme(.dark)
}

#Preview("With Data") {
    ContentView(items: Item.mockItems)
}

#Preview("Empty State") {
    ContentView(items: [])
}

#Preview("Loading") {
    ContentView()
        .loading(true)
}
```

### Preview with Environment
```swift
#Preview {
    ContentView()
        .environment(AppState())
        .environment(Router())
}
```

## Accessibility

### Labels and Hints
```swift
Button {
    deleteItem()
} label: {
    Image(systemName: "trash")
}
.accessibilityLabel("Delete item")
.accessibilityHint("Removes this item from the list")
```

### Dynamic Type Support
```swift
Text("Title")
    .font(.title)  // Automatically scales
    .lineLimit(nil)  // Allow multiple lines
```

### VoiceOver Grouping
```swift
HStack {
    Image(systemName: "star")
    Text("Rating")
    Text("4.5")
}
.accessibilityElement(children: .combine)
.accessibilityLabel("Rating 4.5 stars")
```

## Common Mistakes

### Don't Mutate State Directly
```swift
// ❌ Bad
@State private var items = [Item]()

func addItem() {
    items.append(newItem)  // Can cause issues
}

// ✅ Good
@Observable
class ViewModel {
    var items = [Item]()
    
    func addItem(_ item: Item) {
        items.append(item)
    }
}
```

### Avoid Force Unwrapping
```swift
// ❌ Bad
let user = users.first!
Text(user.name)

// ✅ Good
if let user = users.first {
    Text(user.name)
}

// or
Text(users.first?.name ?? "No user")
```

### Don't Create State in Init
```swift
// ❌ Bad
struct MyView: View {
    @State private var count: Int
    
    init(initialCount: Int) {
        count = initialCount  // Wrong!
    }
}

// ✅ Good
struct MyView: View {
    @State private var count: Int
    
    init(initialCount: Int) {
        _count = State(initialValue: initialCount)
    }
}
```

## Code Organization

### Recommended File Structure
```
MyApp/
├── App/
│   ├── MyApp.swift
│   └── AppState.swift
├── Features/
│   ├── Home/
│   │   ├── Views/
│   │   │   ├── HomeView.swift
│   │   │   └── Components/
│   │   ├── ViewModels/
│   │   │   └── HomeViewModel.swift
│   │   └── Models/
│   │       └── HomeModels.swift
├── Shared/
│   ├── Views/
│   ├── Modifiers/
│   └── Extensions/
└── Services/
    ├── Network/
    └── Storage/
```

### Naming Conventions
```swift
// Views end with "View"
struct HomeView: View { }
struct SettingsView: View { }

// ViewModels end with "ViewModel"
class HomeViewModel { }
class SettingsViewModel { }

// Services end with "Service"
class NetworkService { }
class AnalyticsService { }
```
