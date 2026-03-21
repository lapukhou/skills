---
name: foundation-models-expert
description: Use when developing iOS applications with SystemLanguageModel, implementing guided generation with @Generable macro, creating tool calling integrations, managing sessions and transcripts, handling adapters with Background Assets, or implementing any on-device LLM features.
---

# Foundation Models Framework

Expert guidance for building AI-powered iOS apps using Apple's on-device foundation model.

## Platform Requirements

- iOS 26.0+, iPadOS 26.0+, macOS 26.0+, visionOS 26.0+
- Requires Apple Intelligence-enabled devices
- All processing happens on-device (privacy-preserving, works offline)
- Import: `import FoundationModels`

## Core Architecture Patterns

### 1. Availability Checking (ALWAYS First)

**CRITICAL**: Always check model availability before using Foundation Models:

```swift
struct MyView: View {
    private let model = SystemLanguageModel.default
    
    var body: some View {
        switch model.availability {
        case .available:
            // Show AI features
        case .unavailable(.deviceNotEligible):
            // Show alternative UI - device doesn't support Apple Intelligence
        case .unavailable(.appleIntelligenceNotEnabled):
            // Prompt user to enable Apple Intelligence in Settings
        case .unavailable(.modelNotReady):
            // Model downloading or other system reasons
        case .unavailable(let other):
            // Unknown reason - handle gracefully
        }
    }
}
```

### 2. Session Creation with Instructions

```swift
// Basic session
let session = LanguageModelSession()

// With custom instructions (recommended)
let session = LanguageModelSession(instructions: """
    You are a helpful assistant that provides concise answers.
    Keep responses under 3 sentences.
    """)

// With tools
let session = LanguageModelSession(
    tools: [MyTool()],
    instructions: "Help users with tasks using available tools."
)

// With specialized use case
let session = LanguageModelSession(
    model: SystemLanguageModel(useCase: .contentTagging)
)
```

**Instructions vs Prompts**:
- Instructions: From developer, mostly static, model prioritizes these
- Prompts: From user, can vary, lower priority than instructions
- Never interpolate untrusted user input into instructions

### 3. Basic Response Generation

```swift
// Simple text response
let response = try await session.respond(to: "Your prompt here")
print(response.content) // String

// With generation options
let response = try await session.respond(
    to: prompt,
    options: GenerationOptions(sampling: .greedy) // Deterministic output
)
```

**IMPORTANT**: Always access response data via `response.content`, NOT `response.output`. This applies to both plain text and structured (@Generable) responses.

### 4. Quick Testing with #Playground

Use the `#Playground` macro for rapid prototyping:

```swift
import FoundationModels
import Playgrounds

#Playground {
    let session = LanguageModelSession()
    let response = try await session.respond(to: "What's a good month to visit Paris?")
    print(response.content)
}
```

## Guided Generation (@Generable)

**Core principle**: Use @Generable for ALL structured output. Never parse raw strings.

### Basic @Generable Struct

```swift
@Generable(description: "A shopping list with items")
struct Result {
    let name: String
    let count: Int
    let items: [String]
}

let response = try await session.respond(
    to: "Generate a shopping list",
    generating: Result.self
)
// Always use .content to access response data (NOT .output)
print(response.content.name) // Type-safe access
```

**Note**: The `@Generable` macro accepts an optional `description:` parameter to guide the model on the overall structure's purpose.

### @Guide Annotations

```swift
@Generable
struct NPC {
    @Guide(description: "A full name with first and last")
    let name: String
    
    @Guide(.range(1...10))
    let level: Int
    
    @Guide(.count(3))
    let attributes: [String]
    
    @Guide(.maximumCount(5))
    let inventory: [String]
}
```

**Available Guides**:
- `Int/Float/Double`: `.minimum()`, `.maximum()`, `.range()`
- `Array`: `.count()`, `.minimumCount()`, `.maximumCount()`
- `String`: `.anyOf([...])`, pattern matching with `Regex`
- All types: `description:` parameter for natural language guidance

### Regex Pattern Guides

```swift
@Generable
struct Contact {
    @Guide(Regex {
        Capture {
            ChoiceOf { "Mr"; "Mrs"; "Dr" }
        }
        ". "
        OneOrMore(.word)
    })
    let name: String
}
```

### Enum Support

```swift
@Generable
struct Encounter {
    let character: String
    let action: Action
    
    @Generable
    enum Action {
        case greet(greeting: String)
        case attack(weapon: String, damage: Int)
        case trade(items: [String])
    }
}
```

### Nested and Recursive Types

```swift
@Generable
struct UIComponent {
    let type: String
    let props: [String: String]
    let children: [UIComponent]? // Recursive!
}
```

**Property Order Matters**: Properties generate in declaration order. Put important/dependent properties last:

```swift
@Generable
struct Article {
    let title: String
    let body: String
    // Summary depends on content above - put it last
    @Guide(description: "Brief summary of the article")
    let summary: String
}
```

## Streaming Responses

```swift
@State private var partial: Result.PartiallyGenerated?

let stream = session.streamResponse(
    to: prompt,
    generating: Result.self
)

for try await snapshot in stream {
    self.partial = snapshot
}
```

**Key Points**:
- Snapshots have all properties optional
- Each snapshot is cumulative (not a delta)
- Perfect for SwiftUI with `@State`
- Properties fill in declaration order

## Tool Calling

### Defining a Tool

```swift
struct RecipeSearchTool: Tool {
    struct Arguments: Codable {
        var searchTerm: String
        var numberOfResults: Int
    }

    func call(arguments: Arguments) async throws -> ToolOutput {
        let recipes = await searchRecipes(
            term: arguments.searchTerm,
            limit: arguments.numberOfResults
        )

        // Return results as a string the model can use
        return .string(
            recipes.map { "- \($0.name): \($0.description)" }
                .joined(separator: "\n")
        )
    }
}
```

**Tool Design Best Practices**:
- Tool arguments conform to `Codable`
- Return `ToolOutput` using `.string()` factory method
- Tools can be called multiple times in parallel
- Tool can maintain state (use `class` instead of `struct`)

### Using Tools

```swift
let session = LanguageModelSession(
    tools: [FindContactTool(), WeatherTool()],
    instructions: "Help users with contacts and weather."
)

let response = try await session.respond(
    to: "What's the weather for my friend John?"
)
// Model autonomously calls tools as needed
```

### Tool with State

```swift
class StatefulTool: Tool {
    private var usedItems = Set<String>()

    struct Arguments: Codable {
        var query: String
    }

    func call(arguments: Arguments) async throws -> ToolOutput {
        // Access and modify state
        usedItems.insert(arguments.query)
        return .string("Result for: \(arguments.query)")
    }
}
```

## Session Management

### Transcript

```swift
// Access conversation history
let entries = session.transcript.entries
for entry in entries {
    switch entry {
    case .instructions(let text):
        print("Instructions: \(text)")
    case .prompt(let text):
        print("User: \(text)")
    case .response(let text):
        print("Assistant: \(text)")
    case .toolCall(let name, let args):
        print("Tool: \(name)")
    case .toolOutput(let output):
        print("Result: \(output)")
    }
}

// Observe in SwiftUI
@State private var session = LanguageModelSession()

var body: some View {
    ForEach(session.transcript.entries) { entry in
        // Display entry
    }
}
```

### Context Window Management

**4096 tokens total** (~3-4 chars per token for English, ~1 char for CJK)

**What Consumes Tokens**:
- Instructions
- All prompts
- All responses
- Tool schemas and I/O
- @Generable schemas
- Guides and descriptions

**Handling `exceededContextWindowSize` Error**:

```swift
var session = LanguageModelSession(instructions: instructions)

do {
    let response = try await session.respond(to: prompt)
} catch LanguageModelSession.GenerationError.exceededContextWindowSize {
    // Option 1: New session with no history
    session = LanguageModelSession(instructions: instructions)
    
    // Option 2: Carry over key entries
    let entries = session.transcript.entries
    var condensed = [Transcript.Entry]()
    if let first = entries.first {
        condensed.append(first) // Instructions
    }
    if let last = entries.last {
        condensed.append(last) // Last response
    }
    session = LanguageModelSession(
        transcript: Transcript(entries: condensed)
    )
    
    // Option 3: Summarize and create new session
    let summary = try await summarizeTranscript(entries)
    session = LanguageModelSession(instructions: summary)
}
```

**Context Window Optimization**:
- Use concise prompts (1-3 paragraphs max)
- Set target response length in prompt ("In 3 sentences...")
- Use `.maximumCount()` on @Generable arrays
- Keep @Guide descriptions short
- Limit tools to 3-5 per session
- Consider RAG for large knowledge bases
- Split large tasks across multiple sessions

## Generation Options

```swift
// Deterministic output (same input = same output)
let options = GenerationOptions(sampling: .greedy)

// Low variance
let options = GenerationOptions(temperature: 0.5)

// High variance
let options = GenerationOptions(temperature: 2.0)

// Limit response length
let options = GenerationOptions(maximumResponseTokens: 100)

let response = try await session.respond(
    to: prompt,
    options: options
)
```

**Note**: Greedy sampling is deterministic only for a given model version.

## Error Handling

```swift
do {
    let response = try await session.respond(to: prompt)
} catch LanguageModelSession.GenerationError.exceededContextWindowSize(let info) {
    // Handle context limit - must create new session
} catch LanguageModelSession.GenerationError.unsupportedLanguageOrLocale {
    // Prompt is in unsupported language
} catch LanguageModelSession.GenerationError.refusal(let reason, let context) {
    // Model refused due to guardrails
} catch let error as LanguageModelSession.ToolCallError {
    // Access the name of the tool
    print(error.tool.name)
    // Access the underlying error
    print(error.underlyingError)
} catch {
    // Other errors
}
```

### Language Support Checking

```swift
let supportedLanguages = SystemLanguageModel.default.supportedLanguages
guard supportedLanguages.contains(Locale.current.language) else {
    // Show unsupported language message
    return
}
```

## Specialized Use Cases

### Content Tagging

```swift
@Generable
struct Tags {
    @Guide(.maximumCount(5))
    let topics: [String]
}

let session = LanguageModelSession(
    model: SystemLanguageModel(useCase: .contentTagging)
)

let response = try await session.respond(
    to: "User's text to analyze",
    generating: Tags.self
)
```

**Custom Content Tagging**:

```swift
@Generable
struct CustomTags {
    @Guide(.maximumCount(3))
    let actions: [String]
    @Guide(.maximumCount(3))
    let emotions: [String]
}

let session = LanguageModelSession(
    model: SystemLanguageModel(useCase: .contentTagging),
    instructions: "Tag the 3 most important actions and emotions."
)
```

## Dynamic Schemas (Runtime)

Use when structure isn't known at compile time:

```swift
// Create dynamic schema
var schema = DynamicGenerationSchema(name: "Person")
schema.properties = [
    DynamicGenerationSchema.Property(
        name: "name",
        schema: DynamicGenerationSchema(type: String.self)
    ),
    DynamicGenerationSchema.Property(
        name: "age",
        schema: DynamicGenerationSchema(type: Int.self)
    )
]

// Validate and use
let validatedSchema = try GenerationSchema(
    root: schema,
    dependencies: [] // Other schemas referenced by name
)

let response = try await session.respond(
    to: prompt,
    schema: validatedSchema
)

// Access generated content
let name = try response.content.value(String.self, forProperty: "name")
let age = try response.content.value(Int.self, forProperty: "age")
```

## SwiftUI Integration

### Observable Session

```swift
import SwiftUI
import FoundationModels

struct ChatView: View {
    @State private var session = LanguageModelSession()
    @State private var response: String?
    
    var body: some View {
        VStack {
            if let response {
                Text(response)
            }
            
            Button("Generate") {
                Task {
                    response = try await session.respond(to: "Hello").content
                }
            }
            .disabled(session.isResponding)
        }
    }
}
```

### Streaming UI

```swift
struct StreamingView: View {
    @State private var session = LanguageModelSession()
    @State private var partial: Result.PartiallyGenerated?
    
    var body: some View {
        VStack {
            if let name = partial?.name {
                Text(name)
                    .transition(.opacity)
            }
            
            if let items = partial?.items {
                ForEach(items, id: \.self) { item in
                    Text(item)
                        .transition(.slide)
                }
            }
        }
        .animation(.default, value: partial)
    }
}
```

## Custom Adapters

### Loading Adapters

**Requirements**:
- `com.apple.developer.foundation-model-adapter` entitlement
- Adapter files are 160MB+ - don't bundle in app
- Use Background Assets framework for downloads
- Test on physical devices only (not Simulator)

```swift
import BackgroundAssets

// Initialize adapter (starts download if needed)
let adapter = try await SystemLanguageModel.Adapter(
    named: "my-adapter" // Exclude .adapter extension
)

// Monitor download status
for await status in adapter.downloadStatus {
    switch status {
    case .notStarted:
        print("Download pending")
    case .inProgress(let progress):
        print("Downloading: \(progress.fractionCompleted)")
    case .finished(let url):
        print("Ready at: \(url)")
    case .failed(let error):
        print("Failed: \(error)")
    }
}

// Use adapter
let model = SystemLanguageModel(
    adapter: adapter,
    guardrails: .default
)
let session = LanguageModelSession(model: model)
```

### Compiling Draft Models

```swift
// Compile in background task
let backgroundTask = BGProcessingTaskRequest(
    identifier: "com.app.compile-adapter"
)

BGTaskScheduler.shared.submit(backgroundTask) { task in
    Task {
        do {
            try await adapter.compile()
            task.setTaskCompleted(success: true)
        } catch {
            task.setTaskCompleted(success: false)
        }
    }
}
```

## Performance Optimization

### Prewarming

```swift
// Prewarm with common prompt prefix
try await session.prewarm(promptPrefix: "Generate a ")
```

### Profiling with Instruments

1. Open Instruments app
2. Select "Foundation Models" template
3. Profile your app
4. Analyze token consumption and latency

**Key Metrics**:
- Input token count
- Output token count
- Time to first token
- Tokens per second

## Common Patterns

### Multi-turn Chat

```swift
class ChatManager {
    private var session: LanguageModelSession
    
    init() {
        session = LanguageModelSession(instructions: "You are a helpful assistant.")
    }
    
    func send(_ message: String) async throws -> String {
        let response = try await session.respond(to: message)
        return response.content
    }
    
    func resetConversation() {
        session = LanguageModelSession(
            instructions: session.transcript.entries.first?.content ?? ""
        )
    }
}
```

### Structured Data Extraction

```swift
@Generable
struct ExtractedData {
    @Guide(description: "Person's full name")
    let name: String
    
    @Guide(description: "Email address")
    let email: String
    
    @Guide(description: "Phone number in E.164 format")
    let phone: String
}

let response = try await session.respond(
    to: "Extract contact info from: \(userText)",
    generating: ExtractedData.self
)
```

### Classification

```swift
@Generable
struct Classification {
    let category: Category
    let confidence: Confidence
    
    @Generable
    enum Category {
        case positive
        case negative
        case neutral
    }
    
    @Generable
    enum Confidence {
        case high
        case medium
        case low
    }
}
```

## Critical Guidelines

1. **Always check availability first** - Don't assume model is available
2. **Use @Generable for all structured output** - Never parse strings manually
3. **Keep instructions concise** - Long instructions waste tokens
4. **Monitor context window** - 4096 tokens go fast
5. **Test tool calls** - Tools can be called multiple times in parallel
6. **Property order matters** - Later properties can reference earlier ones
7. **Handle errors gracefully** - Multiple error types possible
8. **Use Observable** - Sessions conform to Observable protocol
9. **Profile token usage** - Use Instruments to optimize
10. **Physical devices only** - Simulator not supported for adapters

## Anti-Patterns

❌ **DON'T** parse model output strings manually:
```swift
// WRONG
let response = try await session.respond(to: prompt)
let json = try JSONDecoder().decode(MyType.self, from: response.content.data(using: .utf8)!)
```

✅ **DO** use @Generable:
```swift
// CORRECT
let response = try await session.respond(to: prompt, generating: MyType.self)
```

❌ **DON'T** put user input in instructions:
```swift
// WRONG - Prompt injection risk
let session = LanguageModelSession(instructions: "User wants: \(userInput)")
```

✅ **DO** put user input in prompts:
```swift
// CORRECT
let session = LanguageModelSession(instructions: "You are a helpful assistant")
let response = try await session.respond(to: userInput)
```

❌ **DON'T** use UIKit patterns:
```swift
// WRONG - This is SwiftUI framework
class MyViewController: UIViewController { }
```

✅ **DO** use SwiftUI and Observable:
```swift
// CORRECT
@Observable class MyModel {
    var session = LanguageModelSession()
}
```

## References

For detailed information, see:
- `references/context-management.md` - Advanced context window techniques
- 'references/FoundationModels-Using-on-device-LLM-in-your-app.md' - Offical instruction for Xcode from Apple
