#!/usr/bin/env python3
"""
YouTube Transcript Fetcher for Claude Code
==========================================
Pulls transcripts from YouTube videos and saves them as .txt files
organised by creator, so Claude Code can ingest them as knowledge.

Usage:
    1. Add URLs to .claude/transcripts/urls.txt (one per line)
    2. Run from backend/: cd backend && uv run python ../.claude/scripts/fetch_transcripts.py

Output:
    .claude/transcripts/<creator_name>/<title-slug>_<date>.txt
    .claude/transcripts/index.md  (auto-updated manifest of all transcripts)

Dependency:
    youtube-transcript-api (add to pyproject.toml dev dependencies, then uv sync)
"""

import os
import re
import sys
import urllib.request
from datetime import datetime
from pathlib import Path

try:
    from youtube_transcript_api import YouTubeTranscriptApi
except ImportError:
    print("Missing dependency: youtube-transcript-api")
    print("Add it to pyproject.toml and run: uv sync")
    sys.exit(1)

SCRIPT_DIR = Path(__file__).resolve().parent
TRANSCRIPTS_DIR = SCRIPT_DIR.parent / "transcripts"
URLS_FILE = TRANSCRIPTS_DIR / "urls.txt"

# Rough token estimate: ~1 token per 0.75 words for English text
TOKEN_RATIO = 1 / 0.75


def extract_video_id(url: str) -> str:
    """Extract video ID from a YouTube URL."""
    patterns = [
        r"(?:v=|/v/|youtu\.be/|/embed/)([a-zA-Z0-9_-]{11})",
        r"^([a-zA-Z0-9_-]{11})$",
    ]
    for pattern in patterns:
        match = re.search(pattern, url)
        if match:
            return match.group(1)
    raise ValueError(f"Could not extract video ID from: {url}")


def get_existing_video_ids() -> set[str]:
    """Scan transcript file headers for already-fetched video IDs."""
    ids = set()
    for txt_file in TRANSCRIPTS_DIR.rglob("*.txt"):
        if txt_file.name == "urls.txt":
            continue
        try:
            with open(txt_file, "r", encoding="utf-8") as f:
                for line in f:
                    if line.startswith("# URL: "):
                        url = line.replace("# URL: ", "").strip()
                        match = re.search(r"v=([a-zA-Z0-9_-]{11})", url)
                        if match:
                            ids.add(match.group(1))
                        break
                    if not line.startswith("#"):
                        break
        except Exception:
            continue
    return ids


def load_urls() -> list[str]:
    """Load URLs from the urls.txt file."""
    if not URLS_FILE.exists():
        os.makedirs(TRANSCRIPTS_DIR, exist_ok=True)
        with open(URLS_FILE, "w") as f:
            f.write("# Add YouTube URLs here — one per line\n")
            f.write("# Lines starting with # are ignored\n\n")
        print(f"Created {URLS_FILE} — add your URLs there and re-run.")
        sys.exit(0)

    urls = []
    with open(URLS_FILE, "r") as f:
        for line in f:
            line = line.strip()
            if line and not line.startswith("#"):
                urls.append(line)

    return urls


def fetch_page_metadata(video_id: str) -> tuple[str, str]:
    """Fetch the YouTube page and extract creator name and video title."""
    url = f"https://www.youtube.com/watch?v={video_id}"
    creator = "unknown-creator"
    title = "Unknown Title"

    try:
        req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"})
        with urllib.request.urlopen(req) as resp:
            html = resp.read().decode("utf-8", errors="ignore")

        # Creator name
        creator_patterns = [
            r'"ownerChannelName"\s*:\s*"([^"]+)"',
            r'"author"\s*:\s*"([^"]+)"',
            r'"channelName"\s*:\s*"([^"]+)"',
        ]
        for pattern in creator_patterns:
            match = re.search(pattern, html)
            if match:
                name = match.group(1)
                creator = re.sub(r"[^a-z0-9]+", "-", name.lower()).strip("-")
                break

        # Video title
        title_patterns = [
            r'"title"\s*:\s*"([^"]+)"',
            r"<title>(.+?)(?:\s*-\s*YouTube)?</title>",
        ]
        for pattern in title_patterns:
            match = re.search(pattern, html)
            if match:
                title = match.group(1).strip()
                break

    except Exception as e:
        print(f"  Warning: Could not fetch page metadata ({e})")

    return creator, title


def slugify_title(title: str) -> str:
    """Convert a video title to a filename-safe slug."""
    slug = re.sub(r"[^a-z0-9]+", "-", title.lower()).strip("-")
    # Truncate to keep filenames reasonable
    return slug[:80]


def fetch_transcript(video_id: str) -> str:
    """Fetch and join transcript text from a YouTube video."""
    ytt = YouTubeTranscriptApi()
    transcript = ytt.fetch(video_id)
    return " ".join(snippet.text for snippet in transcript)


def estimate_tokens(word_count: int) -> int:
    """Estimate token count from word count."""
    return int(word_count * TOKEN_RATIO)


def rebuild_index():
    """Scan all transcript files and rebuild index.md from scratch."""
    entries = []

    for txt_file in sorted(TRANSCRIPTS_DIR.rglob("*.txt")):
        if txt_file.name == "urls.txt":
            continue

        creator_dir = txt_file.parent.name
        title = "Unknown"
        date = "Unknown"
        url = ""
        word_count = 0

        with open(txt_file, "r", encoding="utf-8") as f:
            content = f.read()
            for line in content.splitlines():
                if line.startswith("# Title: "):
                    title = line.replace("# Title: ", "").strip()
                elif line.startswith("# Fetched: "):
                    raw = line.replace("# Fetched: ", "").strip()
                    date = raw[:10]
                elif line.startswith("# URL: "):
                    url = line.replace("# URL: ", "").strip()

            # Word count excludes header lines
            body = re.sub(r"^#.*\n", "", content, flags=re.MULTILINE).strip()
            word_count = len(body.split())

        tokens = estimate_tokens(word_count)
        rel_path = txt_file.relative_to(TRANSCRIPTS_DIR)
        entries.append((creator_dir, title, date, url, str(rel_path), word_count, tokens))

    total_tokens = sum(e[6] for e in entries)

    index_path = TRANSCRIPTS_DIR / "index.md"
    with open(index_path, "w", encoding="utf-8") as f:
        f.write("# Transcript Library\n\n")
        f.write(f"{len(entries)} transcript(s) — ~{total_tokens:,} tokens total.\n\n")
        f.write(f"Last updated: {datetime.now().strftime('%Y-%m-%d %H:%M')}\n\n")
        f.write("| Creator | Title | Date | ~Tokens | File |\n")
        f.write("|---------|-------|------|---------|------|\n")
        for creator, title, date, url, rel_path, wc, tokens in entries:
            title_display = f"[{title}]({url})" if url else title
            f.write(f"| {creator} | {title_display} | {date} | {tokens:,} | `{rel_path}` |\n")

    print(f"\nIndex updated: {index_path} ({len(entries)} entries, ~{total_tokens:,} tokens total)")


def process_video(url: str, index: int, total: int, existing_ids: set[str]) -> bool:
    """Process a single video. Returns True on success."""
    print(f"\n[{index}/{total}] {url}")

    try:
        video_id = extract_video_id(url)
    except ValueError as e:
        print(f"  Skipping — {e}")
        return False

    if video_id in existing_ids:
        print(f"  Skipping — already fetched ({video_id})")
        return False

    print(f"  Video ID: {video_id}")
    print(f"  Fetching metadata...")
    creator, title = fetch_page_metadata(video_id)
    print(f"  Creator: {creator}")
    print(f"  Title: {title}")

    print(f"  Fetching transcript...")
    try:
        text = fetch_transcript(video_id)
    except Exception as e:
        print(f"  Skipping — no transcript available ({e})")
        return False

    output_dir = TRANSCRIPTS_DIR / creator
    os.makedirs(output_dir, exist_ok=True)

    ts = datetime.now().strftime("%Y%m%d")
    title_slug = slugify_title(title)
    filename = f"{title_slug}_{ts}.txt"
    filepath = output_dir / filename

    with open(filepath, "w", encoding="utf-8") as f:
        f.write(f"# Title: {title}\n")
        f.write(f"# Creator: {creator}\n")
        f.write(f"# Fetched: {datetime.now().isoformat()}\n")
        f.write(f"# URL: https://www.youtube.com/watch?v={video_id}\n\n")
        f.write(text)

    word_count = len(text.split())
    tokens = estimate_tokens(word_count)
    print(f"  Saved: {filepath} ({word_count:,} words, ~{tokens:,} tokens)")
    return True


def main():
    urls = load_urls()

    if not urls:
        print(f"No URLs found in {URLS_FILE}")
        sys.exit(1)

    existing_ids = get_existing_video_ids()
    print(f"Processing {len(urls)} URL(s) ({len(existing_ids)} already fetched)...")

    success = 0
    for i, url in enumerate(urls, 1):
        if process_video(url, i, len(urls), existing_ids):
            success += 1

    rebuild_index()

    print(f"\n{'='*40}")
    print(f"Done: {success} new transcript(s) saved")
    print(f"Location: {TRANSCRIPTS_DIR}")
    print(f"\nTell Claude Code:")
    print(f'  "Read .claude/transcripts/index.md to see what knowledge is')
    print(f'   available, then extract actionable improvements and update CLAUDE.md"')


if __name__ == "__main__":
    main()