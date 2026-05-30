"""Pass 1: upload video to Gemini Files API and ask it to DESCRIBE the video.

This is the "eyes" pass. It does not propose hypotheses — that's Claude's job
in the calling skill. The model just describes what it sees: screens, copy,
mechanics, timestamps.

Usage:
    python analyze_video.py <video_path> [--project-root <path>]

Env (from project .env): GEMINI_API_KEY

Stdout: JSON, schema described in the prompt.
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

DESCRIBE_PROMPT = """Ты UX-аналитик. Тебе показано видео-запись экрана конкурентного мобильного приложения (обычно iOS). Опиши ВСЁ, что ты видишь, в формате JSON. НЕ ПРЕДЛАГАЙ ГИПОТЕЗЫ — только описание. Гипотезы потом сформулирует другой человек на основе твоего описания.

Структура ответа:
{
  "app_summary": "общее описание приложения по видео — позиционирование, тон, target audience, продуктовая категория",
  "language": "язык интерфейса (en/ru/etc)",
  "platform": "iOS | Android | web | unknown",
  "funnel_type": "onboarding | paywall-only | core-flow | mixed | other",
  "screens": [
    {
      "timestamp_seconds": <int — целое число секунд от начала>,
      "screen_name": "короткое kebab-case имя",
      "type": "splash | welcome | quiz | loader | storytelling | paywall | upsell | core | settings | other",
      "description": "что именно на экране — layout, ключевые элементы, фон",
      "copy": "ключевой текст / заголовки на оригинальном языке (дословно)",
      "interactions": "что делает пользователь (тапает, свайпает, заполняет поле)",
      "psychological_lever": "FOMO | social_proof | curiosity_gap | commitment | scarcity | authority | framing | personalization | future_self | gamification | reciprocity | none",
      "notable_ui_pattern": "если есть необычный/сильный/нестандартный UI/UX-паттерн — опиши коротко. null если ничего особенного"
    }
  ],
  "funnel_structure": "общая структура воронки человеческим языком: сколько шагов, как сгруппированы (квиз → лоадер → пейволл и т.д.)",
  "pricing": "что показано на пейволле(ах): валюта, цены, триал/без, скидки, фрейминг",
  "standout_mechanics": [
    "список 3-10 самых ярких/уникальных/нестандартных механик что отличают это приложение от типового. Например: 'выбор персоны коуча карточками', 'wheel of fortune после пейволла', 'таймлайн с конкретными датами под пользователя', 'overlay-карточки с метриками поверх фото'. Каждый элемент — короткая фраза-handle."
  ]
}

Будь конкретен:
- timestamp_seconds — целое число секунд (не MM:SS).
- copy — дословно, на языке интерфейса. Если на английском — оставляй на английском, не переводи.
- standout_mechanics — это handles для последующего извлечения скриншотов. Каждый должен соответствовать ОДНОМУ конкретному экрану в видео, а не общей теме.
- НЕ предлагай как это применить к другому продукту. Только описание.
- НЕ выдумывай экраны которых нет. Если чего-то не видел — не упоминай.
- timestamp_seconds должен лежать ВНУТРИ длительности видео. Если не уверен — оставь поле, но не выдумывай число вне диапазона.

Видео может содержать переходы и анимации — это нормально, описывай только sustained-экраны (которые показаны хотя бы 0.5-1 секунду).

ОБРАТИ ОСОБОЕ ВНИМАНИЕ на промежуток между экраном-лоадером ("AI is analysing", "Customizing your program") и финальным пейволлом — конкуренты часто стэкают туда самые нестандартные конверсионные приёмы: social proof карточки с фейковыми отзывами, нативные Apple Review Request диалоги поверх онбординга, объяснение как работает триал ("Today: unlock / In 2 days: reminder / In 3 days: charge"), trust badges, FOMO-таймеры. Эти экраны — приоритет для standout_mechanics, даже если они длятся всего 1-2 секунды."""


def upload_and_wait(client, video_path: Path, mime: str = "video/mp4"):
    """Upload, then poll until ACTIVE.

    Prints `GEMINI_FILE_NAME=...` to stderr the moment the file becomes ACTIVE
    so a caller wrapping this script can recover from a later transient failure
    without re-uploading the (often 200+ MB) source video.
    """
    print(f"Uploading {video_path.name}...", file=sys.stderr)
    f = client.files.upload(file=str(video_path), config={"mime_type": mime})
    while True:
        f = client.files.get(name=f.name)
        if f.state.name == "ACTIVE":
            print(f"File ACTIVE: {f.name}", file=sys.stderr)
            print(f"GEMINI_FILE_NAME={f.name}", file=sys.stderr)
            return f
        if f.state.name == "FAILED":
            print(f"File processing FAILED: {f.name}", file=sys.stderr)
            sys.exit(2)
        print(f"  state={f.state.name}, waiting...", file=sys.stderr)
        time.sleep(3)


def call_with_retry(callable_fn, *, max_attempts: int = 6, base_delay: float = 4.0,
                    label: str = "Gemini call"):
    """Run callable_fn() with exponential backoff on transient Gemini errors.

    Treats any exception whose message mentions 503, UNAVAILABLE, RESOURCE_EXHAUSTED,
    429, or DEADLINE_EXCEEDED as retryable. Other errors propagate immediately.
    Backoff: base * 2**attempt, capped at 60s.
    """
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


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("video_path")
    ap.add_argument("--project-root", default=DEFAULT_PROJECT_ROOT)
    args = ap.parse_args()

    load_dotenv(Path(args.project_root) / ".env")

    try:
        from google import genai
    except ImportError:
        print("ERROR: install google-genai >= 1.55.0 (`pip install -U google-genai python-dotenv`)", file=sys.stderr)
        return 3

    api_key = os.environ.get("GEMINI_API_KEY")
    if not api_key:
        print("ERROR: GEMINI_API_KEY not in environment (check project .env)", file=sys.stderr)
        return 4

    video_path = Path(args.video_path)
    if not video_path.exists():
        print(f"ERROR: {video_path} does not exist", file=sys.stderr)
        return 5

    mime = "video/mp4" if video_path.suffix.lower() in (".mp4", ".m4v") else "video/quicktime"

    client = genai.Client(api_key=api_key)
    f = upload_and_wait(client, video_path, mime)

    print("Calling gemini-3.1-flash-lite-preview for description...", file=sys.stderr)
    resp = call_with_retry(
        lambda: client.models.generate_content(
            model="gemini-3.1-flash-lite-preview",
            contents=[f, DESCRIBE_PROMPT],
            config={
                "response_mime_type": "application/json",
                "thinking_config": {"thinking_level": "high"},
            },
        ),
        label="describe-video",
    )

    # Validate JSON before printing (model occasionally returns malformed JSON).
    try:
        parsed = json.loads(resp.text)
    except json.JSONDecodeError as e:
        print(f"ERROR: model returned non-JSON: {e}", file=sys.stderr)
        print(resp.text, file=sys.stderr)
        return 6

    # GEMINI_FILE_NAME=... was already printed to stderr right after ACTIVE,
    # so callers can recover even if the model call failed transiently.
    print(json.dumps(parsed, ensure_ascii=False, indent=2))
    return 0


if __name__ == "__main__":
    sys.exit(main())
