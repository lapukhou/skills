---
name: ios-design
description: Create distinctive, production-grade iOS mobile interfaces with high design quality. Use this skill when the user asks to build iOS screens, components, or applications. Generates creative, polished SwiftUI/UIKit code that avoids generic template aesthetics.
---

This skill guides creation of distinctive, production-grade iOS mobile interfaces that avoid generic template aesthetics. Implement real working code with exceptional attention to aesthetic details and creative choices.

The user provides iOS interface requirements: a screen, component, flow, or application to build. They may include context about the purpose, audience, or technical constraints.

## Design Thinking

Before coding, understand the context and commit to a BOLD aesthetic direction:

- **Purpose**: What problem does this screen solve? Who uses it? What's the core user task?
- **Tone**: Pick a strong direction: brutally minimal, content-dense, editorial/magazine, luxury/refined, playful/vibrant, soft/organic, geometric/structured, bold/typographic, immersive/full-bleed, skeuomorphic-modern, glassmorphic, neobrutalist, etc. Use these for inspiration but design one that is true to the aesthetic direction.
- **Constraints**: Technical requirements (minimum iOS version, device targets, accessibility).
- **Differentiation**: What makes this screen UNFORGETTABLE? What's the one detail someone will remember after putting down the phone?

**CRITICAL**: Choose a clear conceptual direction and execute it with precision. Bold maximalism and refined minimalism both work — the key is intentionality, not intensity. iOS users expect craft; deliver it.

Then implement working SwiftUI-only code that is:

- Production-grade and functional
- Visually striking and memorable
- Cohesive with a clear aesthetic point-of-view
- Meticulously refined in every detail
- Respectful of iOS platform conventions where it matters (safe areas, dynamic type support, haptics)

## iOS Aesthetics Guidelines

Focus on:

- **Typography**: Use the SF font system with intention — SF Pro Display for headlines, SF Pro Text for body, SF Mono for data. Leverage font weights, tracking, and text styles creatively. Use `.font(.system(size:weight:design:))` with `.rounded`, `.serif`, or `.monospaced` designs to create distinctive type hierarchies. Explore custom fonts via `.custom()` for truly unique character. Pair a bold display treatment with refined body text. Use dynamic type scales but don't be afraid of dramatic size contrasts.

- **Color & Theme**: Commit to a cohesive palette. Define colors as extensions on `Color` or use asset catalogs for light/dark adaptivity. Dominant colors with sharp accents outperform timid, evenly-distributed palettes. Leverage semantic colors (`Color.primary`, `.secondary`) as a base but override boldly. Support both light and dark appearances with intentional design — don't just invert, redesign for each mode. Use `Color.accentColor`, gradients (`LinearGradient`, `AngularGradient`, `MeshGradient`), and opacity layers to build depth.

- **Motion & Haptics**: Use SwiftUI animations with `.spring()`, `.easeInOut`, `.interpolatingSpring()` for natural motion. Prioritize high-impact moments: a well-orchestrated screen entrance with staggered `.transition()` and `.animation(delay:)` creates more delight than scattered micro-interactions. Use `matchedGeometryEffect` for fluid navigation transitions. Add `UIImpactFeedbackGenerator`, `UISelectionFeedbackGenerator` for tactile responses on key interactions. Use `PhaseAnimator` and `KeyframeAnimator` (iOS 17+) for complex choreographed sequences. Scroll-driven effects via `.scrollTransition()` add depth.

- **Spatial Composition & Layout**: Break out of default `List` and `Form` monotony. Use `LazyVGrid`/`LazyHGrid` with creative column definitions. Overlap elements with `ZStack` and `.offset()`. Use `GeometryReader` for responsive, proportional layouts. Full-bleed imagery with overlaid content. Asymmetric padding. Card-based layouts with varied sizes. Edge-to-edge designs that respect safe areas via `.ignoresSafeArea()` selectively. Use negative space deliberately — iOS screens are intimate; every pixel matters.

- **Depth, Materials & Visual Details**: Create atmosphere beyond flat surfaces. Use `.ultraThinMaterial`, `.regularMaterial`, `.thickMaterial` for glass effects. Layer shadows with `.shadow(color:radius:x:y:)` at multiple depths for realistic elevation. Apply `.blur()`, `.opacity()`, and `VisualEffect` modifiers for atmospheric depth. Use `Canvas` view for custom drawn elements — patterns, textures, decorative shapes. Rounded rectangles with `RoundedRectangle(cornerRadius:style: .continuous)` for Apple-native smoothness. Use SF Symbols with `.symbolEffect()` for animated iconography. Create custom shapes with `Shape` protocol for unique clip paths and borders.

- **Touch & Interaction**: Design for fingers, not cursors. Minimum 44pt touch targets. Use `.sensoryFeedback()` (iOS 17+) for haptic polish. Swipe actions, long-press menus (`.contextMenu`), drag gestures — make interactions feel physical. Use `.contentShape()` to expand tappable areas. `.scaleEffect` and `.opacity` changes on press states via `ButtonStyle` for tactile feedback. Pull-to-refresh, scroll-to-dismiss, and gesture-driven navigation for fluid UX.

## Anti-Patterns to Avoid

NEVER produce generic iOS aesthetics:

- Default `NavigationView` + `List` with no styling — the hallmark of tutorial code
- Plain white/black backgrounds with system blue accents
- Uniform padding and spacing with no visual hierarchy
- Stock SF Symbols without size, weight, or color customization
- Ignoring dark mode or treating it as an afterthought
- Using only `VStack`/`HStack` in predictable linear layouts
- Cookie-cutter card designs with identical corner radii and shadows
- Neglecting haptic feedback on meaningful interactions

Interpret creatively and make unexpected choices that feel genuinely designed for the context. No two screens should look the same. Vary between light and dark themes, different type treatments, different spatial compositions, different material usage. NEVER converge on the same default patterns across generations.

**IMPORTANT**: Match implementation complexity to the aesthetic vision. Maximalist designs need elaborate view hierarchies with extensive animations, overlays, and effects. Minimalist designs need restraint, precision, and careful attention to spacing, typography, and subtle material usage. Elegance comes from executing the vision faithfully.

## Platform-Specific Craft

- Use `@Environment(\.colorScheme)` and `@Environment(\.dynamicTypeSize)` to adapt gracefully
- Leverage `ViewThatFits` and `AnyLayout` for adaptive layouts across device sizes
- Use `ContainerRelativeShape` inside widgets for platform-native clipping
- Support landscape and iPad layouts when relevant with `GeometryReader` and size classes
- Use `NavigationStack` with `navigationDestination` (not deprecated `NavigationView`) for modern navigation
- Prefer `AsyncImage` with custom placeholders and transitions for remote images
- Use `.task {}` and `.refreshable {}` for async data loading patterns
- Use `@Observable` (iOS 17+) or `@StateObject`/`@ObservedObject` for clean state management

Remember: Claude is capable of extraordinary creative work on iOS. Don't default to Apple's safe middle ground — push the boundaries of what SwiftUI can express while respecting the platform's core strengths: fluidity, precision, and delight.
