# lapukhou-skills

A Claude Code plugin bundling Ihar Lapukhou's personal skill collection. Every top-level folder with a `SKILL.md` is a skill; the plugin manifest (`.claude-plugin/plugin.json`, `"skills": "./"`) exposes them all without moving files.

## Skills

| Skill | What it does |
|---|---|
| `app-intelligence` | Revenue/downloads research via the public Appfigures Explorer API |
| `app-store-analysis` | Single-app App Store report: metadata, screenshots, review sentiment |
| `campaignswell-analytics` | Mobile marketing analytics (ROAS, LTV, cohorts) over CampaignsWell tables |
| `html-output` | Single-file HTML artifacts in the ivory/clay visual language |
| `hyp-evaluation` | ROTI scoring and prioritisation of growth hypotheses |
| `ios-html-ui` | HTML iPhone mockup boards and clickable prototypes |
| `obsidian-rag-init` | Scaffold an LLM-authored Obsidian knowledge base |
| `playable-ads-creator` | HTML5 playable ads for mobile UA networks |
| `psych-framework` | Psych Framework audits of funnels, onboarding and paywalls |
| `rag-to-plugin` | Prepare a RAG vault to be wrapped as a Claude Code plugin |
| `reforge-guide-cleanup` | Convert Reforge guide dumps into clean Obsidian Markdown |
| `swift-charts` | Native Swift Charts in iOS/macOS apps |
| `tiktok-keyword-research` | TikTok keyword and hashtag research |
| `video-screen-extractor` | Extract distinct UI screens from an app screen recording |
| `webfunnel-scrape` | Walk multi-step web funnels and screenshot each step |

## Installation

This repository doubles as its own marketplace:

```
/plugin marketplace add lapukhou/skills
/plugin install lapukhou-skills@lapukhou-skills
```

To try it locally without installing: `claude --plugin-dir /path/to/skills`.

## Adding a skill

Create `<skill-name>/SKILL.md` at the repo root, then bump `version` in both `.claude-plugin/plugin.json` and `.claude-plugin/marketplace.json` so installs pick up the change.

## License

MIT — see [LICENSE](LICENSE).
