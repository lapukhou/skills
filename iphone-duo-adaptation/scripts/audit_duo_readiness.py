#!/usr/bin/env python3
"""Read-only iPhone Duo readiness scanner for iOS (Swift / Objective-C / Xcode) projects.

Inspects Info.plist, .pbxproj, .xcconfig, and Swift/Obj-C source files for:
- Project prerequisites (deployment target, launch screen, UIRequiresFullScreen, orientations)
- Resizability blockers (UIScreen.main, interfaceOrientation, userInterfaceIdiom, layout guides)
- Asymmetric safe-area & layout hazards
- Bar / toolbar / navigation / sheet surfaces requiring vertical-bar audit
- Already-adopted iPhone Duo / iOS 26-27.1 APIs

Zero third-party dependencies (Python 3 stdlib only). Never modifies project files.
"""

from __future__ import annotations

import argparse
import json
import os
import plistlib
import re
import sys
from collections import defaultdict
from pathlib import Path
from typing import Any

SKIP_DIRS = {
    ".git",
    ".build",
    ".swiftpm",
    "DerivedData",
    "Pods",
    "Carthage",
    "SourcePackages",
    "node_modules",
    "build",
    ".xcodeproj",  # handled explicitly for project.pbxproj
    ".xcworkspace",
    ".xcassets",
    ".framework",
    ".xcframework",
}

SOURCE_EXTS = {".swift", ".m", ".mm", ".h"}

LAUNCH_KEYS = {
    "UILaunchScreen",
    "UILaunchScreens",
    "UILaunchStoryboardName",
    "UILaunchStoryboards",
    "INFOPLIST_KEY_UILaunchScreen_Generation",
}

PATTERNS: dict[str, list[tuple[str, re.Pattern[str], str]]] = {
    "resizability_blockers": [
        (
            "UIScreen.main",
            re.compile(r"\bUIScreen\.main\b|\[\s*UIScreen\s+mainScreen\s*\]"),
            "Ambiguous on dual-display iPhone Duo; replace with GeometryProxy/traitCollection/view.bounds or windowScene.screen",
        ),
        (
            "interfaceOrientation",
            re.compile(r"\b(?:interfaceOrientation|statusBarOrientation|UIDevice\.current\.orientation)\b"),
            "Inner display ignores orientation locks; replace layout checks with size classes or container aspect ratio",
        ),
        (
            "userInterfaceIdiom",
            re.compile(r"\b(?:userInterfaceIdiom|UI_USER_INTERFACE_IDIOM)\b"),
            "iPhone Duo inner display is .phone idiom with regular width; use horizontalSizeClass/verticalSizeClass for layout",
        ),
        (
            "legacy_layout_guides",
            re.compile(r"\b(?:topLayoutGuide|bottomLayoutGuide)\b"),
            "Replace deprecated layout guides with safeAreaLayoutGuide / safeAreaInsets",
        ),
    ],
    "asymmetry_hazards": [
        (
            "symmetric_safe_area_math",
            re.compile(
                r"max\s*\([^)]*safeAreaInsets\.(?:left|right|leading|trailing)|"
                r"safeAreaInsets\.(?:left|leading)\s*==\s*[^;\n]*safeAreaInsets\.(?:right|trailing)"
            ),
            "Safe areas on iPhone Duo are asymmetric (and flip sides in 50/50 Split View); handle each edge independently",
        ),
        (
            "hardcoded_status_bar_frame",
            re.compile(r"\bstatusBarFrame\b"),
            "Status bar moves vertically to the side on iPhone Duo; rely on safeAreaInsets / safeAreaLayoutGuide",
        ),
        (
            "hardcoded_classic_iphone_width",
            re.compile(r"\.frame\s*\([^)]*\bwidth\s*:\s*(?:375|390|393|414|428|430)(?:\.0)?\b"),
            "Avoid fixed classic iPhone widths; use flexible frames and horizontal size classes",
        ),
    ],
    "bar_and_navigation_audit": [
        (
            "standalone_uikit_bar",
            re.compile(
                r"\b(?:UIToolbar|UINavigationBar|UITabBar)\s*\(|"
                r"\[\s*(?:UIToolbar|UINavigationBar|UITabBar)\s+alloc\s*\]"
            ),
            "Standalone UIKit bars do NOT participate in iPhone Duo vertical bars; migrate to UINavigationController / UITabBarController or handle via ReservedRegion",
        ),
        (
            "uibarbuttonitem_custom_view",
            re.compile(r"UIBarButtonItem\s*\([^)]*customView\s*:|initWithCustomView\s*:"),
            "Custom view bar items stay horizontal by default; adapt width/metrics and opt in with axisBehavior = .verticalPreferred if appropriate",
        ),
        (
            "leftItemsSupplementBackButton_true",
            re.compile(r"leftItemsSupplementBackButton\s*=\s*(?:true|YES)"),
            "Verify custom Back/Close ordering at top of vertical bar (Apple recommends false for custom Back/Close items)",
        ),
        (
            "ipad_only_tab_placement",
            re.compile(r"\bdefaultAdaptableTabBarPlacement\s*\("),
            "defaultAdaptableTabBarPlacement(_:) is iPadOS-only and ignored on iPhone Duo; also add defaultTabBarPlacement(.sidebar) for iPhone Duo",
        ),
        (
            "sheet_source_view",
            re.compile(r"sheetPresentationController\??\.sourceView\s*="),
            "Reminder: UISheetPresentationController.preferredPlacement is ignored whenever sourceView is non-nil",
        ),
    ],
    "ui_surfaces": [
        ("swiftui_toolbar", re.compile(r"\.toolbar\s*(?:\(|\{)"), "SwiftUI toolbar (audit symbol+title, badges, axisBehavior, visibilityPriority, overflow)"),
        ("uikit_toolbar_items", re.compile(r"\b(?:setToolbarItems|toolbarItems|rightBarButtonItems?|leftBarButtonItems?|trailingItemGroups|leadingItemGroups)\b"), "UIKit navigation/toolbar items"),
        ("split_view", re.compile(r"\b(?:NavigationSplitView|UISplitViewController)\b"), "Split view (detail column participates in vertical bar; sidebar/supplementary stay horizontal)"),
        ("tab_container", re.compile(r"\b(?:TabView|UITabBarController)\b"), "Tab container (verify vertical tab bar, compression behavior, and optional inner sidebar)"),
        ("sheet_presentation", re.compile(r"\.sheet\s*\(|\bUISheetPresentationController\b"), "Sheet presentation (verify outer vertical toolbar vs opt-out, inner placement, fold nudging)"),
    ],
    "adopted_duo_apis": [
        (
            "vertical_bar_apis",
            re.compile(
                r"\b(?:toolbarVerticalBehavior|preferredVerticalBarBehavior|childForPreferredVerticalBarBehavior|"
                r"axisBehavior|toolbarVerticalCompressionBehavior|verticalBarCompressionBehavior|"
                r"toolbarVerticalEdge|verticalBarEdge|systemTraitsAffectingVerticalBarEdge)\b"
            ),
            "iOS 27.1 vertical bar API",
        ),
        (
            "overflow_and_priority_apis",
            re.compile(
                r"\b(?:visibilityPriority|ToolbarOverflowMenu|toolbarOverflowMenu|"
                r"additionalOverflowItems|topBarPinnedTrailing|pinnedTrailingGroup)\b"
            ),
            "Toolbar overflow / priority API",
        ),
        (
            "fold_and_region_apis",
            re.compile(r"\b(?:ReservedRegion|reservedRegions|ArrangementView|UIArrangementViewController)\b"),
            "iOS 27.1 ReservedRegion / ArrangementView API",
        ),
        (
            "concentric_and_placement_apis",
            re.compile(
                r"\b(?:ConcentricRectangle|cornerConfiguration|containerConcentric|"
                r"defaultTabBarPlacement|presentationPlacement|UISceneAccessory|sceneAccessory)\b"
            ),
            "Concentricity / Duo sidebar / sheet placement / scene accessory API",
        ),
    ],
}


def strip_line_comment(line: str) -> str:
    idx = line.find("//")
    if idx != -1 and "://" not in line[: idx + 3]:
        return line[:idx]
    return line


def inspect_plists_and_build_settings(root: Path) -> dict[str, Any]:
    launch_sources: list[str] = []
    requires_full_screen: list[str] = []
    requires_full_screen_ignored: list[str] = []
    orientations_iphone: list[tuple[str, Any]] = []
    orientations_ipad: list[tuple[str, Any]] = []
    deployment_targets: dict[str, set[str]] = defaultdict(set)

    for dirpath, dirnames, filenames in os.walk(root):
        rel_dir = Path(dirpath)
        # Allow descending into *.xcodeproj to read project.pbxproj, skip other excluded dirs
        pruned = []
        for d in dirnames:
            if d.endswith(".xcodeproj"):
                pruned.append(d)
            elif d in SKIP_DIRS or any(d.endswith(ext) for ext in (".xcworkspace", ".xcassets", ".framework", ".xcframework")):
                continue
            else:
                pruned.append(d)
        dirnames[:] = pruned

        for fn in filenames:
            path = rel_dir / fn
            rel = str(path.relative_to(root))

            if fn.endswith(".plist") and "Test" not in rel:
                try:
                    with path.open("rb") as f:
                        data = plistlib.load(f)
                    if isinstance(data, dict):
                        for k in LAUNCH_KEYS:
                            if k in data:
                                launch_sources.append(f"{rel} ({k})")
                        if data.get("UIRequiresFullScreen") is True:
                            requires_full_screen.append(f"{rel} (UIRequiresFullScreen = true)")
                        if "UIRequiresFullScreenIgnoredStartingWithVersion" in data:
                            val = data["UIRequiresFullScreenIgnoredStartingWithVersion"]
                            requires_full_screen_ignored.append(f"{rel} (= {val})")
                        if "UISupportedInterfaceOrientations" in data:
                            orientations_iphone.append((rel, data["UISupportedInterfaceOrientations"]))
                        if "UISupportedInterfaceOrientations~ipad" in data:
                            orientations_ipad.append((rel, data["UISupportedInterfaceOrientations~ipad"]))
                except Exception:
                    pass

            elif fn == "project.pbxproj" or fn.endswith(".xcconfig"):
                try:
                    text = path.read_text(encoding="utf-8", errors="ignore")
                except Exception:
                    continue

                for m in re.finditer(r"IPHONEOS_DEPLOYMENT_TARGET\s*=\s*\"?([0-9]+(?:\.[0-9]+)?)\"?", text):
                    deployment_targets[m.group(1)].add(rel)

                if re.search(r"INFOPLIST_KEY_UILaunchScreen_Generation\s*=\s*(?:YES|true)", text):
                    launch_sources.append(f"{rel} (INFOPLIST_KEY_UILaunchScreen_Generation = YES)")
                for k in ("INFOPLIST_KEY_UILaunchStoryboardName", "INFOPLIST_KEY_UILaunchScreen"):
                    if re.search(rf"{k}\s*=\s*[^;\n]+", text):
                        launch_sources.append(f"{rel} ({k})")

                if re.search(r"INFOPLIST_KEY_UIRequiresFullScreen\s*=\s*(?:YES|true)", text):
                    requires_full_screen.append(f"{rel} (INFOPLIST_KEY_UIRequiresFullScreen = YES)")

                for m in re.finditer(r"INFOPLIST_KEY_UISupportedInterfaceOrientations(?:_iPhone)?\s*=\s*\"?([^;\n\"]+)\"?", text):
                    orientations_iphone.append((rel, m.group(1).strip().split()))
                for m in re.finditer(r"INFOPLIST_KEY_UISupportedInterfaceOrientations_iPad\s*=\s*\"?([^;\n\"]+)\"?", text):
                    orientations_ipad.append((rel, m.group(1).strip().split()))

    sorted_targets = sorted(deployment_targets.keys(), key=lambda v: tuple(int(p) for p in v.split(".")))
    min_target = sorted_targets[0] if sorted_targets else None

    needs_27_0_gate = False
    needs_27_1_gate = False
    if min_target:
        parts = tuple(int(p) for p in min_target.split("."))
        padded = parts + (0,) * (2 - len(parts))
        needs_27_0_gate = padded < (27, 0)
        needs_27_1_gate = padded < (27, 1)

    return {
        "deployment_targets": {k: sorted(v) for k, v in deployment_targets.items()},
        "min_deployment_target": min_target,
        "needs_ios_27_0_availability_gate": needs_27_0_gate,
        "needs_ios_27_1_availability_gate": needs_27_1_gate,
        "launch_screen_declarations": sorted(set(launch_sources)),
        "requires_full_screen": sorted(set(requires_full_screen)),
        "requires_full_screen_ignored": sorted(set(requires_full_screen_ignored)),
        "orientations_iphone": orientations_iphone,
        "orientations_ipad": orientations_ipad,
    }


def scan_sources(root: Path, max_per_rule: int) -> dict[str, Any]:
    findings: dict[str, list[dict[str, Any]]] = {k: [] for k in PATTERNS}
    counts: dict[str, dict[str, int]] = {k: defaultdict(int) for k in PATTERNS}
    files_scanned = 0

    for dirpath, dirnames, filenames in os.walk(root):
        dirnames[:] = [
            d
            for d in dirnames
            if d not in SKIP_DIRS
            and not any(d.endswith(ext) for ext in (".xcodeproj", ".xcworkspace", ".xcassets", ".framework", ".xcframework"))
        ]
        for fn in filenames:
            path = Path(dirpath) / fn
            if path.suffix not in SOURCE_EXTS:
                continue
            files_scanned += 1
            try:
                lines = path.read_text(encoding="utf-8", errors="ignore").splitlines()
            except Exception:
                continue
            rel = str(path.relative_to(root))

            for lineno, raw_line in enumerate(lines, start=1):
                code = strip_line_comment(raw_line)
                if not code.strip():
                    continue
                for category, rules in PATTERNS.items():
                    for rule_id, regex, note in rules:
                        if regex.search(code):
                            counts[category][rule_id] += 1
                            if counts[category][rule_id] <= max_per_rule:
                                findings[category].append(
                                    {
                                        "rule": rule_id,
                                        "file": rel,
                                        "line": lineno,
                                        "snippet": raw_line.strip()[:140],
                                        "note": note,
                                    }
                                )

    return {
        "files_scanned": files_scanned,
        "counts": {k: dict(v) for k, v in counts.items()},
        "findings": findings,
    }


def render_markdown(root: Path, prereqs: dict[str, Any], scan: dict[str, Any], max_per_rule: int) -> str:
    out: list[str] = []
    out.append(f"# iPhone Duo Readiness Audit: `{root.name}`")
    out.append(f"\nScanned **{scan['files_scanned']}** Swift/Obj-C source files.\n")

    out.append("## 1. Project Prerequisites (Read-Only)")
    min_t = prereqs["min_deployment_target"] or "unknown"
    out.append(f"- **Min `IPHONEOS_DEPLOYMENT_TARGET`:** `{min_t}`")
    if prereqs["needs_ios_27_1_availability_gate"]:
        out.append("  - **Action:** Gate iOS 27.1 APIs (`toolbarVerticalBehavior`, `axisBehavior`, `toolbarVerticalCompressionBehavior`, `toolbarVerticalEdge`, `ReservedRegion`, `ArrangementView`) with `#available(iOS 27.1, *)`." + (" Gate iOS 27.0 APIs with `#available(iOS 27.0, *)`." if prereqs["needs_ios_27_0_availability_gate"] else ""))

    if prereqs["launch_screen_declarations"]:
        out.append(f"- **Launch screen:** OK ({', '.join(prereqs['launch_screen_declarations'])})")
    else:
        out.append("- **Launch screen:** NOT FOUND — iOS 27 rejects uploads without a launch screen (`ITMS-90870`; see TN3208).")

    if prereqs["requires_full_screen"]:
        ignored = f" (override present: {', '.join(prereqs['requires_full_screen_ignored'])})" if prereqs["requires_full_screen_ignored"] else ""
        out.append(f"- **`UIRequiresFullScreen`:** SET ({', '.join(prereqs['requires_full_screen'])}){ignored} — do NOT delete until all screens resize cleanly; see TN3192.")
    else:
        out.append("- **`UIRequiresFullScreen`:** Absent (good — app can resize freely).")

    if prereqs["orientations_iphone"]:
        has_landscape = any(
            any("Landscape" in str(o) for o in (vals if isinstance(vals, list) else [vals]))
            for _, vals in prereqs["orientations_iphone"]
        )
        note = "supports landscape (enables outer tent pose)" if has_landscape else "portrait-only on outer display (consider adding landscape for tent pose; inner display ignores orientation locks)"
        out.append(f"- **iPhone orientations:** {note}")
    else:
        out.append("- **iPhone orientations:** Not explicitly restricted.")

    sections = [
        ("2. Resizability Blockers (Fix First)", "resizability_blockers"),
        ("3. Asymmetric Safe-Area & Layout Hazards", "asymmetry_hazards"),
        ("4. Vertical Bar & Navigation Audit Points", "bar_and_navigation_audit"),
        ("5. UI Surfaces Inventory", "ui_surfaces"),
        ("6. Already-Adopted iPhone Duo / iOS 26–27.1 APIs", "adopted_duo_apis"),
    ]

    for title, key in sections:
        out.append(f"\n## {title}")
        cat_counts = scan["counts"].get(key, {})
        if not cat_counts:
            out.append("- None detected.")
            continue
        for rule_id, cnt in sorted(cat_counts.items()):
            trunc = f" (showing first {max_per_rule})" if cnt > max_per_rule else ""
            out.append(f"- **`{rule_id}`**: {cnt} match(es){trunc}")
        if key != "ui_surfaces":
            out.append("")
            for item in scan["findings"][key]:
                out.append(f"  - `{item['file']}:{item['line']}` (`{item['rule']}`): `{item['snippet']}`")
                out.append(f"    - {item['note']}")

    return "\n".join(out) + "\n"


def main() -> int:
    parser = argparse.ArgumentParser(description="Audit an iOS project for iPhone Duo readiness.")
    parser.add_argument("path", help="Path to iOS project root directory")
    parser.add_argument("--json", action="store_true", help="Output JSON instead of Markdown")
    parser.add_argument("--max-per-rule", type=int, default=20, help="Max sample occurrences printed per rule (default: 20)")
    args = parser.parse_args()

    root = Path(args.path).expanduser().resolve()
    if not root.is_dir():
        print(f"Error: directory not found: {root}", file=sys.stderr)
        return 1

    prereqs = inspect_plists_and_build_settings(root)
    scan = scan_sources(root, args.max_per_rule)

    if args.json:
        print(json.dumps({"root": str(root), "prerequisites": prereqs, "scan": scan}, indent=2))
    else:
        print(render_markdown(root, prereqs, scan, args.max_per_rule))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
