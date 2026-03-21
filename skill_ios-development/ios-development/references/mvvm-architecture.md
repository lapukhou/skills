# MVVM Architecture Reference

## MVVM Components

### Model
Pure data structures representing your domain entities. No business logic, no dependencies.

```swift
struct User: Identifiable, Codable {
    let id: UUID
    var name: String
    var email: String
    var profileImageURL: URL?
    var createdAt: Date
}

struct Article: Identifiable, Codable {
    let id: UUID
    var title: String
    var content: String
    var author: User
    var publishedAt: Date
    var tags: [String]
}
```

### View
SwiftUI views that declare UI structure. Views are passive - they display data and forward user actions to ViewModels.

```swift
struct ArticleListView: View {
    @State private var viewModel = ArticleListViewModel()
    
    var body: some View {
        NavigationStack {
            Group {
                if viewModel.isLoading {
                    ProgressView()
                } else if viewModel.articles.isEmpty {
                    EmptyStateView()
                } else {
                    ArticleList(articles: viewModel.articles)
                }
            }
            .navigationTitle("Articles")
            .toolbar {
                Button("Refresh") {
                    Task { await viewModel.refresh() }
                }
            }
            .task {
                await viewModel.loadArticles()
            }
        }
    }
}
```

### ViewModel
Observable classes that manage state and business logic. Bridge between Model and View.

```swift
@Observable
class ArticleListViewModel {
    var articles: [Article] = []
    var isLoading = false
    var errorMessage: String?
    
    private let repository: ArticleRepository
    
    init(repository: ArticleRepository = ArticleRepository()) {
        self.repository = repository
    }
    
    @MainActor
    func loadArticles() async {
        isLoading = true
        errorMessage = nil
        
        defer { isLoading = false }
        
        do {
            articles = try await repository.fetchArticles()
        } catch {
            errorMessage = error.localizedDescription
        }
    }
    
    @MainActor
    func refresh() async {
        articles = []
        await loadArticles()
    }
    
    func deleteArticle(_ article: Article) {
        articles.removeAll { $0.id == article.id }
    }
}
```

## Layer Separation

### Service Layer
Handles external operations like networking, database, etc.

```swift
protocol ArticleService {
    func fetchArticles() async throws -> [Article]
    func fetchArticle(id: UUID) async throws -> Article
    func createArticle(_ article: Article) async throws -> Article
}

class NetworkArticleService: ArticleService {
    private let baseURL = URL(string: "https://api.example.com")!
    
    func fetchArticles() async throws -> [Article] {
        let url = baseURL.appendingPathComponent("articles")
        let (data, _) = try await URLSession.shared.data(from: url)
        return try JSONDecoder().decode([Article].self, from: data)
    }
    
    func fetchArticle(id: UUID) async throws -> Article {
        let url = baseURL.appendingPathComponent("articles/\(id)")
        let (data, _) = try await URLSession.shared.data(from: url)
        return try JSONDecoder().decode(Article.self, from: data)
    }
    
    func createArticle(_ article: Article) async throws -> Article {
        let url = baseURL.appendingPathComponent("articles")
        var request = URLRequest(url: url)
        request.httpMethod = "POST"
        request.setValue("application/json", forHTTPHeaderField: "Content-Type")
        request.httpBody = try JSONEncoder().encode(article)
        
        let (data, _) = try await URLSession.shared.data(for: request)
        return try JSONDecoder().decode(Article.self, from: data)
    }
}
```

### Repository Layer
Abstracts data sources and provides clean API to ViewModels.

```swift
class ArticleRepository {
    private let networkService: ArticleService
    private let cacheService: CacheService
    
    init(
        networkService: ArticleService = NetworkArticleService(),
        cacheService: CacheService = CacheService()
    ) {
        self.networkService = networkService
        self.cacheService = cacheService
    }
    
    func fetchArticles() async throws -> [Article] {
        // Try cache first
        if let cached = await cacheService.getArticles(), !cached.isEmpty {
            return cached
        }
        
        // Fetch from network
        let articles = try await networkService.fetchArticles()
        
        // Update cache
        await cacheService.setArticles(articles)
        
        return articles
    }
    
    func fetchArticle(id: UUID) async throws -> Article {
        try await networkService.fetchArticle(id: id)
    }
    
    func createArticle(_ article: Article) async throws -> Article {
        let created = try await networkService.createArticle(article)
        await cacheService.invalidateArticles()
        return created
    }
}
```

## Complete Example: User Profile Feature

### Model
```swift
struct UserProfile: Identifiable, Codable {
    let id: UUID
    var name: String
    var bio: String
    var avatarURL: URL?
    var followersCount: Int
    var followingCount: Int
}

enum ProfileError: LocalizedError {
    case notFound
    case unauthorized
    case networkError(Error)
    
    var errorDescription: String? {
        switch self {
        case .notFound: "User not found"
        case .unauthorized: "Unauthorized access"
        case .networkError(let error): error.localizedDescription
        }
    }
}
```

### Service
```swift
protocol ProfileService {
    func fetchProfile(userId: UUID) async throws -> UserProfile
    func updateProfile(_ profile: UserProfile) async throws -> UserProfile
}

class NetworkProfileService: ProfileService {
    func fetchProfile(userId: UUID) async throws -> UserProfile {
        // Network implementation
        let url = URL(string: "https://api.example.com/users/\(userId)")!
        let (data, _) = try await URLSession.shared.data(from: url)
        return try JSONDecoder().decode(UserProfile.self, from: data)
    }
    
    func updateProfile(_ profile: UserProfile) async throws -> UserProfile {
        // Network implementation
        let url = URL(string: "https://api.example.com/users/\(profile.id)")!
        var request = URLRequest(url: url)
        request.httpMethod = "PUT"
        request.httpBody = try JSONEncoder().encode(profile)
        
        let (data, _) = try await URLSession.shared.data(for: request)
        return try JSONDecoder().decode(UserProfile.self, from: data)
    }
}
```

### Repository
```swift
class ProfileRepository {
    private let service: ProfileService
    
    init(service: ProfileService = NetworkProfileService()) {
        self.service = service
    }
    
    func fetchProfile(userId: UUID) async throws -> UserProfile {
        try await service.fetchProfile(userId: userId)
    }
    
    func updateProfile(_ profile: UserProfile) async throws -> UserProfile {
        try await service.updateProfile(profile)
    }
}
```

### ViewModel
```swift
@Observable
class ProfileViewModel {
    // State
    var profile: UserProfile?
    var isLoading = false
    var errorMessage: String?
    var isEditing = false
    
    // Edit state
    var editedName = ""
    var editedBio = ""
    
    private let repository: ProfileRepository
    private let userId: UUID
    
    init(
        userId: UUID,
        repository: ProfileRepository = ProfileRepository()
    ) {
        self.userId = userId
        self.repository = repository
    }
    
    @MainActor
    func loadProfile() async {
        isLoading = true
        errorMessage = nil
        
        defer { isLoading = false }
        
        do {
            profile = try await repository.fetchProfile(userId: userId)
            setupEditState()
        } catch {
            errorMessage = error.localizedDescription
        }
    }
    
    func startEditing() {
        setupEditState()
        isEditing = true
    }
    
    func cancelEditing() {
        isEditing = false
        setupEditState()
    }
    
    @MainActor
    func saveProfile() async {
        guard var profile = profile else { return }
        
        profile.name = editedName
        profile.bio = editedBio
        
        isLoading = true
        errorMessage = nil
        
        defer { isLoading = false }
        
        do {
            self.profile = try await repository.updateProfile(profile)
            isEditing = false
        } catch {
            errorMessage = error.localizedDescription
        }
    }
    
    private func setupEditState() {
        editedName = profile?.name ?? ""
        editedBio = profile?.bio ?? ""
    }
    
    var canSave: Bool {
        !editedName.isEmpty && 
        (editedName != profile?.name || editedBio != profile?.bio)
    }
}
```

### View
```swift
struct ProfileView: View {
    @State private var viewModel: ProfileViewModel
    
    init(userId: UUID) {
        self._viewModel = State(initialValue: ProfileViewModel(userId: userId))
    }
    
    var body: some View {
        Group {
            if viewModel.isLoading {
                ProgressView()
            } else if let profile = viewModel.profile {
                ProfileContent(profile: profile)
            } else if let error = viewModel.errorMessage {
                ErrorView(message: error)
            }
        }
        .task {
            await viewModel.loadProfile()
        }
        .sheet(isPresented: $viewModel.isEditing) {
            ProfileEditView(viewModel: viewModel)
        }
    }
}

struct ProfileContent: View {
    let profile: UserProfile
    
    var body: some View {
        VStack(spacing: 16) {
            if let avatarURL = profile.avatarURL {
                AsyncImage(url: avatarURL) { image in
                    image
                        .resizable()
                        .scaledToFill()
                } placeholder: {
                    ProgressView()
                }
                .frame(width: 100, height: 100)
                .clipShape(Circle())
            }
            
            Text(profile.name)
                .font(.title)
            
            Text(profile.bio)
                .font(.body)
                .foregroundStyle(.secondary)
            
            HStack(spacing: 32) {
                StatView(value: profile.followersCount, label: "Followers")
                StatView(value: profile.followingCount, label: "Following")
            }
        }
        .padding()
    }
}

struct ProfileEditView: View {
    @Bindable var viewModel: ProfileViewModel
    
    var body: some View {
        NavigationStack {
            Form {
                TextField("Name", text: $viewModel.editedName)
                TextField("Bio", text: $viewModel.editedBio, axis: .vertical)
                    .lineLimit(3...6)
            }
            .navigationTitle("Edit Profile")
            .navigationBarTitleDisplayMode(.inline)
            .toolbar {
                ToolbarItem(placement: .cancellationAction) {
                    Button("Cancel") {
                        viewModel.cancelEditing()
                    }
                }
                ToolbarItem(placement: .confirmationAction) {
                    Button("Save") {
                        Task { await viewModel.saveProfile() }
                    }
                    .disabled(!viewModel.canSave)
                }
            }
        }
    }
}
```

## Navigation with MVVM

### Navigation ViewModel
```swift
@Observable
class NavigationManager {
    var path = NavigationPath()
    
    func navigate(to destination: Destination) {
        path.append(destination)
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

enum Destination: Hashable {
    case profile(UUID)
    case article(UUID)
    case settings
}
```

### Using Navigation
```swift
struct ContentView: View {
    @State private var navManager = NavigationManager()
    
    var body: some View {
        NavigationStack(path: $navManager.path) {
            HomeView()
                .navigationDestination(for: Destination.self) { destination in
                    switch destination {
                    case .profile(let userId):
                        ProfileView(userId: userId)
                    case .article(let articleId):
                        ArticleDetailView(articleId: articleId)
                    case .settings:
                        SettingsView()
                    }
                }
        }
        .environment(navManager)
    }
}
```

## Testing MVVM

### ViewModel Tests
```swift
@testable import MyApp
import Testing

@Test("Profile loads successfully")
func testProfileLoad() async throws {
    let mockService = MockProfileService()
    let repository = ProfileRepository(service: mockService)
    let viewModel = ProfileViewModel(
        userId: UUID(),
        repository: repository
    )
    
    await viewModel.loadProfile()
    
    #expect(viewModel.profile != nil)
    #expect(!viewModel.isLoading)
    #expect(viewModel.errorMessage == nil)
}

@Test("Profile edit validation")
func testProfileEditValidation() {
    let viewModel = ProfileViewModel(userId: UUID())
    viewModel.profile = UserProfile(
        id: UUID(),
        name: "John",
        bio: "Developer"
    )
    
    viewModel.startEditing()
    #expect(!viewModel.canSave) // No changes yet
    
    viewModel.editedName = "Jane"
    #expect(viewModel.canSave) // Changed name
    
    viewModel.editedName = ""
    #expect(!viewModel.canSave) // Empty name invalid
}
```

### Mock Services
```swift
class MockProfileService: ProfileService {
    var shouldFail = false
    var mockProfile = UserProfile(
        id: UUID(),
        name: "Test User",
        bio: "Test bio"
    )
    
    func fetchProfile(userId: UUID) async throws -> UserProfile {
        if shouldFail {
            throw ProfileError.networkError(NSError(domain: "", code: -1))
        }
        return mockProfile
    }
    
    func updateProfile(_ profile: UserProfile) async throws -> UserProfile {
        if shouldFail {
            throw ProfileError.networkError(NSError(domain: "", code: -1))
        }
        return profile
    }
}
```

## Best Practices

1. **ViewModels should be testable** - Inject dependencies
2. **Keep Views dumb** - Minimal logic, just presentation
3. **Models are passive** - No business logic in models
4. **Use @MainActor for UI updates** - Ensure thread safety
5. **One ViewModel per View** - Clear responsibility
6. **Repository pattern for data** - Abstract data sources
7. **Service layer for external operations** - Network, database, etc.

## Common Patterns

### Pull-to-Refresh
```swift
struct ArticleListView: View {
    @State private var viewModel = ArticleListViewModel()
    
    var body: some View {
        List(viewModel.articles) { article in
            ArticleRow(article: article)
        }
        .refreshable {
            await viewModel.refresh()
        }
    }
}
```

### Search
```swift
@Observable
class SearchViewModel {
    var query = ""
    var results: [Item] = []
    var isSearching = false
    
    private var searchTask: Task<Void, Never>?
    
    @MainActor
    func search() async {
        searchTask?.cancel()
        
        guard !query.isEmpty else {
            results = []
            return
        }
        
        searchTask = Task {
            try? await Task.sleep(for: .milliseconds(300))
            guard !Task.isCancelled else { return }
            
            isSearching = true
            defer { isSearching = false }
            
            results = await performSearch(query)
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
    
    var emailError: String? {
        guard !email.isEmpty else { return nil }
        return email.contains("@") ? nil : "Invalid email"
    }
    
    var passwordError: String? {
        guard !password.isEmpty else { return nil }
        return password.count >= 8 ? nil : "Too short"
    }
    
    var isValid: Bool {
        emailError == nil && 
        passwordError == nil &&
        !email.isEmpty && 
        !password.isEmpty
    }
}
```
