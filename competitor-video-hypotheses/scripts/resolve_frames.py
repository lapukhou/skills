"""Pass 2: ask Gemini for precise primary + backup timestamps for named mechanics.

The first-pass description gives a coarse timestamp per screen, but those are
often a few seconds off (caught on transitions, animations). This pass asks
Gemini specifically "where is mechanic <X> visible cleanly" with primary +
backup, so the caller can extract a clean frame on first try.

If a mechanic is not actually visible in the video, Gemini returns null —
that handle should be dropped from the candidate list.

Usage:
    python resolve_frames.py <video_path> <mechanic_handle> [<mechanic_handle> ...]

Optionally re-uses an existing Gemini Files API upload via --gemini-file-name
(captured from analyze_video.py's stderr) to avoid double upload.

Stdout: JSON {<mechanic_handle>: {"primary": <int|null>, "backup": <int|null>}, ...}
"""

from __future__ import annotations

import argparse
import json
import os
import sys
import time
from pathlib import Path

from dotenv import load_dotenv

DEFAULT_PROJECT_ROOT = "/Users/macbook/Documents/repo/projects/backlog_app"


def find_or_upload(client, video_path: Path, gemini_file_name: str | None):
    if gemini_file_name:
        try:
            f = client.files.get(name=gemini_file_name)
            if f.state.name == "ACTIVE":
                return f
        except Exception:
            pass  # fall through to re-upload
    print(f"Uploading {video_path.name}...", file=sys.stderr)
    f = client.files.upload(file=str(video_path), config={"mime_type": "video/mp4"})
    while True:
        f = client.files.get(name=f.name)
        if f.state.name == "ACTIVE":
            print(f"GEMINI_FILE_NAME={f.name}", file=sys.stderr)
            return f
        if f.state.name == "FAILED":
            print("File processing FAILED", file=sys.stderr)
            sys.exit(2)
        time.sleep(3)


def call_with_retry(callable_fn, *, max_attempts: int = 6, base_delay: float = 4.0,
                    label: str = "Gemini call"):
    """Exponential backoff on transient Gemini errors. See analyze_video.py."""
    transient = ("503", "UNAVAILABLE", "RESOURCE_EXHAUSTED", "429", "DEADLINE_EXCEEDED")
    last_err: Exception | None = None
    for attempt in range(max_attempts):
        try:
            return callable_fn()
        except Exception as e:  # noqa: BLE001
            msg = str(e)
            if not any(t in msg for t in transient):
                raise
            last_err = e
            wait = min(base_delay * (2 ** attempt), 60.0)
            print(f"{label}: transient error (attempt {attempt + 1}/{max_attempts}): "
                  f"{msg[:160]}...  retrying in {wait:.0f}s", file=sys.stderr)
            time.sleep(wait)
    raise RuntimeError(f"{label}: gave up after {max_attempts} attempts; last error: {last_err}")


def build_prompt(mechanics: list[str], duration_hint: int | None) -> str:
    duration_line = f"\nВидео длится примерно {duration_hint} секунд." if duration_hint else ""
    bullet_list = "\n".join(f"- {m}" for m in mechanics)
    return f"""Внимательно просмотри видео.{duration_line}

Для КАЖДОЙ из этих механик / экранов найди ЛУЧШИЙ момент в видео где она ВИДНА ЦЕЛИКОМ И ЧЁТКО (без переходов / fade / motion blur). Лучше выбрать кадр на 1–3 секунды позже начала экрана, чтобы анимация уже завершилась.

Список механик (handles даны как они есть, не интерпретируй их):
{bullet_list}

Для каждой верни ДВА варианта таймкода в секундах от начала видео — primary и backup. Если механика НЕ присутствует в видео (handle описывает что-то чего нет на экранах), верни null для обоих.

Верни ТОЛЬКО JSON, без пояснений и без markdown-обёртки:
{{
  "<handle-1>": {{"primary": <int_seconds | null>, "backup": <int_seconds | null>}},
  "<handle-2>": {{"primary": <int_seconds | null>, "backup": <int_seconds | null>}},
  ...
}}
"""


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("video_path")
    ap.add_argument("mechanics", nargs="+")
    ap.add_argument("--project-root", default=DEFAULT_PROJECT_ROOT)
    ap.add_argument("--gemini-file-name", default=None,
                    help="Reuse a previous Gemini Files API upload (e.g. files/abc123).")
    ap.add_argument("--duration", type=int, default=None,
                    help="Optional: video duration in seconds, helps the model bound its guesses.")
    args = ap.parse_args()

    load_dotenv(Path(args.project_root) / ".env")

    try:
        from google import genai
    except ImportError:
        print("ERROR: install google-genai >= 1.55.0", file=sys.stderr)
        return 3

    api_key = os.environ.get("GEMINI_API_KEY")
    if not api_key:
        print("ERROR: GEMINI_API_KEY missing", file=sys.stderr)
        return 4

    video_path = Path(args.video_path)
    if not video_path.exists():
        print(f"ERROR: {video_path} does not exist", file=sys.stderr)
        return 5

    client = genai.Client(api_key=api_key)
    f = find_or_upload(client, video_path, args.gemini_file_name)

    prompt = build_prompt(args.mechanics, args.duration)
    print(f"Resolving timestamps for {len(args.mechanics)} mechanic(s)...", file=sys.stderr)
    resp = call_with_retry(
        lambda: client.models.generate_content(
            model="gemini-3.1-flash-lite-preview",
            contents=[f, prompt],
            config={
                "response_mime_type": "application/json",
                "thinking_config": {"thinking_level": "high"},
            },
        ),
        label="resolve-frames",
    )

    try:
        parsed = json.loads(resp.text)
    except json.JSONDecodeError as e:
        print(f"ERROR: model returned non-JSON: {e}", file=sys.stderr)
        print(resp.text, file=sys.stderr)
        return 6

    print(json.dumps(parsed, ensure_ascii=False, indent=2))
    return 0


if __name__ == "__main__":
    sys.exit(main())
