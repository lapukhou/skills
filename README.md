# lapukhou-skills

A Claude Code plugin bundling Ihar Lapukhou's personal skill collection. Every top-level folder with a `SKILL.md` is a skill; the plugin manifest (`.claude-plugin/plugin.json`, `"skills": "./"`) exposes them all without moving files.

## Skills

| Skill | What it does |
|---|---|
| `appfigures-explorer` | Market intelligence (revenue & downloads estimates) via the public Appfigures Explorer API |
| `campaignswell-analytics` | Mobile marketing analytics (ROAS, LTV, cohorts) over CampaignsWell tables |
| `delete-project` | Delete a project folder together with all Claude Code state for it |
| `html-output` | Single-file HTML artifacts in the ivory/clay visual language |
| `hyp-evaluation` | ROTI scoring and prioritisation of growth hypotheses |
| `iphone-duo-adaptation` | Audit, design, and adapt SwiftUI/UIKit iOS apps for foldable iPhone Duo (iOS 27.1+) |
| `lateral-thinking` | de Bono lateral thinking techniques for generating genuinely different ideas |
| `move-project` | Rename or move a project folder (or its repo) while keeping its Claude state working |
| `offline-site-mirror` | Self-contained offline copy of a web page or deck, reusing the browser session |
| `psych-framework` | Psych Framework audits of funnels, onboarding and paywalls |
| `reforge-guide-cleanup` | Convert Reforge guide dumps into clean Obsidian Markdown |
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
