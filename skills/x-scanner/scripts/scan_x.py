#!/usr/bin/env python3
"""
X/Twitter Scanner — uses xAI's Grok API with the x_search tool to pull
recent posts from a curated list of AI creators and news accounts.

The Grok API has native X/Twitter search built in, so you don't need
separate Twitter API credentials. One xAI API key does everything.

Accounts are configured in watchlist.json (next to this scripts/ folder).
Edit that file to track whoever you want. If it's missing or invalid, the
script falls back to a small set of baked-in defaults.

Usage:
    python scan_x.py                         # default scan, all accounts, last 48 hours
    python scan_x.py --hours 6               # last 6 hours
    python scan_x.py --handles karpathy sama # specific accounts only
    python scan_x.py --query "Claude update" # freeform X search
    python scan_x.py --summary-only          # print only the digest text

Output: JSON to stdout with Grok's summarized findings + raw response.
"""

import argparse
import json
import os
import re
import socket
import sys
import time
from datetime import datetime, timedelta, timezone
from pathlib import Path
from urllib.request import Request, urlopen
from urllib.error import HTTPError, URLError

SCRIPT_DIR = Path(__file__).resolve().parent
WATCHLIST_PATH = SCRIPT_DIR.parent / "watchlist.json"

# Fallback watchlist — used only if watchlist.json is missing or invalid.
# Edit watchlist.json (not this list) to configure the accounts you track.
DEFAULT_MUST_SURFACE_HANDLES = [
    "OpenAI",
    "sama",
    "AnthropicAI",
    "cursor_ai",
    "perplexity_ai",
    "karpathy",
]

DEFAULT_SCAN_GROUPS_FALLBACK = [
    [
        "AnthropicAI",
        "OpenAI",
        "GoogleAI",
        "cursor_ai",
        "perplexity_ai",
        "karpathy",
        "AndrewYNg",
        "sama",
        "OfficialLoganK",
    ],
    [
        "AlexFinn",
        "rileybrown",
        "gregisenberg",
        "levelsio",
        "swyx",
        "simonw",
        "jeremyphoward",
        "emollick",
    ],
    [
        "AIHighlight",
        "TheRundownAI",
        "aakashg0",
        "WesRoth",
        "Scobleizer",
    ],
]

DEFAULT_HANDLES_FALLBACK = [
    # AI Labs / Products
    "AnthropicAI",
    "OpenAI",
    "GoogleAI",
    "cursor_ai",
    "perplexity_ai",
    # AI Practitioners / Researchers
    "karpathy",
    "AndrewYNg",
    "sama",
    "OfficialLoganK",
    "emollick",
    # Builders / Solopreneurs
    "AlexFinn",
    "rileybrown",
    "gregisenberg",
    "levelsio",
    # Learning / Technical Education
    "swyx",
    "simonw",
    "jeremyphoward",
    # AI News / Commentary
    "AIHighlight",
    "TheRundownAI",
    "aakashg0",
    "WesRoth",
    "Scobleizer",
]


def normalize_handle(handle):
    """Normalize @handles from the watchlist and CLI input."""
    return str(handle).strip().lstrip("@")


def handles_from_entries(entries):
    """Extract handle strings from watchlist entries (plain strings or {handle, note})."""
    handles = []
    for entry in entries:
        if isinstance(entry, str):
            handles.append(normalize_handle(entry))
        elif isinstance(entry, dict) and entry.get("handle"):
            handles.append(normalize_handle(entry["handle"]))
    return [handle for handle in handles if handle]


def dedupe_handles(handles):
    """Deduplicate handles while preserving order."""
    seen = set()
    result = []
    for handle in handles:
        if handle not in seen:
            seen.add(handle)
            result.append(handle)
    return result


def load_watchlist(path=WATCHLIST_PATH):
    """Load the scanner watchlist from JSON, falling back to baked-in defaults."""
    fallback = {
        "must_surface_handles": DEFAULT_MUST_SURFACE_HANDLES,
        "scan_groups": DEFAULT_SCAN_GROUPS_FALLBACK,
        "default_handles": DEFAULT_HANDLES_FALLBACK,
    }

    if not path.exists():
        return fallback

    try:
        with open(path) as f:
            data = json.load(f)
    except (OSError, json.JSONDecodeError) as exc:
        print(f"WARNING: Could not load {path}: {exc}. Using fallback handles.", file=sys.stderr)
        return fallback

    groups = []
    default_handles = []
    for group in data.get("groups", []):
        handles = handles_from_entries(group.get("handles", []))
        if handles:
            groups.append(handles)
            default_handles.extend(handles)

    must_surface = handles_from_entries(data.get("must_surface_handles", []))
    if not groups:
        groups = DEFAULT_SCAN_GROUPS_FALLBACK
    if not default_handles:
        default_handles = DEFAULT_HANDLES_FALLBACK
    if not must_surface:
        must_surface = DEFAULT_MUST_SURFACE_HANDLES

    return {
        "must_surface_handles": dedupe_handles(must_surface),
        "scan_groups": groups,
        "default_handles": dedupe_handles(default_handles),
    }


WATCHLIST = load_watchlist()
MUST_SURFACE_HANDLES = WATCHLIST["must_surface_handles"]
DEFAULT_SCAN_GROUPS = WATCHLIST["scan_groups"]
DEFAULT_HANDLES = WATCHLIST["default_handles"]

# Flagging criteria — posts matching these get tagged and surfaced near the top.
FLAG_CRITERIA = """
Use these tags when categorizing high-signal posts:

[FLAGGED] — hits ANY of:
- Breaking product launch or major feature drop (Claude, GPT, Gemini, Cursor, open-source models, etc.)
- Real revenue/growth numbers shared publicly (MRR, ARR, user counts, conversion rates)
- Genuinely contrarian take that challenges mainstream AI narratives
- A workflow, system, or tool that meaningfully changes how someone builds or ships
- High engagement signal: viral post, >500 likes, or replies blowing up

[TRY THIS] — a concrete tool, model, API, or integration a builder can go use right now
(publicly callable model, tool with a free tier or open-source release, new API capability,
or a "here's exactly how I did it" post replicable in under an hour). NOT research papers,
waitlists, or "coming soon" announcements.

[LEARN] — educational/skill content worth studying:
- New framework, library, or tool with a real tutorial or breakdown
- Technical concept explained in an immediately applicable way
- A skill or knowledge area becoming table-stakes for AI practitioners
"""

XAI_API_URL = "https://api.x.ai/v1/responses"
XAI_MODEL = "grok-4-1-fast-reasoning"
RETRYABLE_HTTP_CODES = {408, 429, 500, 502, 503, 504}
XAI_API_HOST = "api.x.ai"


def load_api_key():
    """Load xAI API key — env var first (works anywhere), .env fallback (local dev)."""
    # Environment first — the only path that works in remote/scheduled/CI runs.
    token = os.environ.get("XAI_API_KEY")
    if token:
        return token

    # Local dev fallback: walk up the directory tree looking for a .env file.
    current = Path(__file__).resolve().parent
    for _ in range(10):
        env_path = current / ".env"
        if env_path.exists():
            with open(env_path) as f:
                for line in f:
                    line = line.strip()
                    if line.startswith("XAI_API_KEY="):
                        val = line.split("=", 1)[1].strip().strip('"').strip("'")
                        if val:
                            return val
        current = current.parent

    print("ERROR: XAI_API_KEY not found in environment or .env file.", file=sys.stderr)
    sys.exit(1)


def wait_for_dns(host, attempts=6):
    """Preflight DNS resolution for flaky first-run environments."""
    for attempt in range(1, attempts + 1):
        try:
            socket.getaddrinfo(host, 443, type=socket.SOCK_STREAM)
            return True
        except socket.gaierror as e:
            print(f"DNS preflight failed for {host}: {e}", file=sys.stderr)
            if attempt < attempts:
                sleep_s = 2 ** (attempt - 1)
                print(
                    f"Retrying DNS preflight in {sleep_s}s (attempt {attempt}/{attempts})...",
                    file=sys.stderr,
                )
                time.sleep(sleep_s)
    return False


def call_grok_x_search(api_key, prompt, from_date=None, to_date=None, max_attempts=3):
    """Call the xAI Grok API with the x_search tool enabled."""
    if not wait_for_dns(XAI_API_HOST):
        return None

    payload = {
        "model": XAI_MODEL,
        "input": [
            {"role": "user", "content": prompt}
        ],
        "tools": [
            {"type": "x_search"}
        ],
    }

    # Add date filters if provided.
    if from_date or to_date:
        tool_config = {"type": "x_search"}
        if from_date:
            tool_config["from_date"] = from_date
        if to_date:
            tool_config["to_date"] = to_date
        payload["tools"] = [tool_config]

    data = json.dumps(payload).encode("utf-8")
    for attempt in range(1, max_attempts + 1):
        req = Request(XAI_API_URL, data=data, method="POST")
        req.add_header("Authorization", f"Bearer {api_key}")
        req.add_header("Content-Type", "application/json")
        req.add_header("User-Agent", "curl/7.81.0")

        try:
            with urlopen(req, timeout=120) as resp:
                return json.loads(resp.read().decode())
        except HTTPError as e:
            error_body = e.read().decode() if e.fp else ""
            print(f"API error {e.code}: {error_body}", file=sys.stderr)
            if e.code in RETRYABLE_HTTP_CODES and attempt < max_attempts:
                sleep_s = 2 ** (attempt - 1)
                print(
                    f"Retrying xAI request in {sleep_s}s (attempt {attempt}/{max_attempts})...",
                    file=sys.stderr,
                )
                time.sleep(sleep_s)
                continue
            if e.code == 429:
                print("Rate limited. Try again later.", file=sys.stderr)
            return None
        except URLError as e:
            print(f"Network error: {e.reason}", file=sys.stderr)
            if attempt < max_attempts:
                sleep_s = 2 ** (attempt - 1)
                if "nodename nor servname provided" in str(e.reason):
                    wait_for_dns(XAI_API_HOST)
                print(
                    f"Retrying xAI request in {sleep_s}s (attempt {attempt}/{max_attempts})...",
                    file=sys.stderr,
                )
                time.sleep(sleep_s)
                continue
            return None


def extract_text_from_response(response):
    """Extract the text content from the Grok API response."""
    if not response:
        return ""

    # The responses API returns output as a list of items.
    output = response.get("output", [])
    texts = []
    for item in output:
        if item.get("type") == "message":
            content = item.get("content", [])
            for block in content:
                if block.get("type") == "output_text":
                    texts.append(block.get("text", ""))
        # Also handle a direct text field.
        if "text" in item:
            texts.append(item["text"])

    # Fallback: check top-level fields and the chat-completions format.
    if not texts:
        if "output_text" in response:
            texts.append(response["output_text"])
        choices = response.get("choices", [])
        for choice in choices:
            msg = choice.get("message", {})
            if "content" in msg:
                texts.append(msg["content"])

    return "\n".join(texts)


def ordered_unique(handles):
    """Deduplicate handles while preserving order."""
    seen = set()
    result = []
    for handle in handles:
        if handle not in seen:
            seen.add(handle)
            result.append(handle)
    return result


def parse_sections(summary):
    """Parse a scan summary into its named sections."""
    sections = {}
    current = None
    for raw_line in (summary or "").splitlines():
        line = raw_line.strip()
        header_match = re.match(r"^\**##\s+(.+?)\**$", line)
        if header_match:
            current = header_match.group(1).strip().strip("*").strip()
            sections[current] = []
            continue
        if current and line:
            sections[current].append(line)
    return sections


def has_meaningful_results(summary):
    """Detect obviously empty or unusable summaries so we can trigger fallback scans."""
    if not summary:
        return False

    sections = parse_sections(summary)
    meaningful_entries = 0
    for entries in sections.values():
        for entry in entries:
            normalized = entry.strip().lower()
            if normalized.startswith("no items found for "):
                continue
            meaningful_entries += 1

    if meaningful_entries > 0:
        return True

    url_patterns = ("https://x.com/", "http://x.com/", "x.com/")
    handle_pattern = re.search(r"@[A-Za-z0-9_]+", summary)
    return any(pattern in summary for pattern in url_patterns) or bool(handle_pattern)


def extract_handles(summary):
    """Collect surfaced handles from a summary."""
    return set(re.findall(r"@([A-Za-z0-9_]+)", summary or ""))


def coverage_details(summary):
    """Compute coverage health for the must-surface handles."""
    handles = extract_handles(summary)
    missing_must_surface = [handle for handle in MUST_SURFACE_HANDLES if handle not in handles]
    return {
        "surfaced_handles": sorted(handles),
        "must_surface_hits": len(MUST_SURFACE_HANDLES) - len(missing_must_surface),
        "missing_must_surface": missing_must_surface,
    }


def has_required_coverage(summary):
    """Check whether the summary surfaced enough of the must-surface accounts."""
    if not MUST_SURFACE_HANDLES:
        return True
    coverage = coverage_details(summary)
    threshold = max(1, (len(MUST_SURFACE_HANDLES) + 1) // 2)
    return coverage["must_surface_hits"] >= threshold


# Section order shared by the scan prompt, the merge step, and the coverage footer.
SECTION_ORDER = [
    "FLAGGED",
    "TRY THIS",
    "LEARN NEXT",
    "BUILD IDEAS",
    "CONTENT ANGLES",
    "TOP FEED",
]


def merge_summaries(summaries):
    """Merge grouped/rescan summaries into one digest while deduplicating items."""
    merged = {name: [] for name in SECTION_ORDER}
    seen = {name: set() for name in SECTION_ORDER}

    for summary in summaries:
        sections = parse_sections(summary)
        for name in SECTION_ORDER:
            for entry in sections.get(name, []):
                if entry not in seen[name]:
                    seen[name].add(entry)
                    merged[name].append(entry)

    lines = []
    for name in SECTION_ORDER:
        lines.append(f"## {name}")
        entries = merged[name]
        if entries:
            lines.extend(entries)
        else:
            lines.append(f"No items found for {name.lower()}.")
        lines.append("")
    return "\n".join(lines).strip()


def append_coverage_section(summary):
    """Append a deterministic coverage footer to the digest."""
    if not MUST_SURFACE_HANDLES:
        return summary.strip()

    coverage = coverage_details(summary)
    lines = [summary.strip(), "", "## COVERAGE CHECK"]
    lines.append(
        f"Must-surface handles covered: {coverage['must_surface_hits']}/{len(MUST_SURFACE_HANDLES)}."
    )
    if coverage["missing_must_surface"]:
        missing = ", ".join(f"@{handle}" for handle in coverage["missing_must_surface"])
        lines.append(f"Missing required handles: {missing}.")
    else:
        lines.append("All required handles were surfaced.")
    return "\n".join(lines).strip()


def scan_accounts(handles, api_key, hours, enforce_coverage=True):
    """Scan accounts by asking Grok to search X for their recent posts.

    When enforce_coverage is True (the default watchlist scan), the prompt requires
    every must-surface handle to appear. For explicit --handles scans it's False, so
    the scan stays scoped to exactly the accounts passed in.
    """
    now = datetime.now(timezone.utc)
    since = now - timedelta(hours=hours)
    from_date = since.strftime("%Y-%m-%d")
    to_date = now.strftime("%Y-%m-%d")

    handles_str = ", ".join(f"@{h}" for h in handles)
    required_handles_str = ", ".join(f"@{h}" for h in MUST_SURFACE_HANDLES)

    coverage_clause = ""
    if enforce_coverage and MUST_SURFACE_HANDLES:
        coverage_clause = f"""
Required coverage handles for this scan: {required_handles_str}

Every required coverage handle must appear at least once somewhere in the response. If a required handle had no notable posts in the time window, include a one-line note using this exact wording pattern in TOP FEED: "@handle — no notable post found in the last {hours} hours. (coverage check)"
"""

    prompt = f"""Search X/Twitter for the most recent and noteworthy posts from these accounts in the last {hours} hours: {handles_str}

You are curating an AI news digest for someone who builds with AI and creates content about it. Use this tagging system:

{FLAG_CRITERIA}

Bias toward things the reader can act on: tools to try, workflows to test, launches worth knowing about, and posts worth responding to or repurposing.
{coverage_clause}
Structure your response in exactly these six sections:

---
## FLAGGED
All [FLAGGED] posts. Format: [FLAGGED] @handle — summary. Why it matters: one specific sentence. (likes: X) — url

## TRY THIS
Concrete tools, models, APIs, or integrations the reader can go use right now (see the [TRY THIS] criteria). 3–6 items. Format: [TRY THIS] name — what it does + why it's worth trying — url. If nothing qualifies, write: "Nothing new to try this window."

## LEARN NEXT
[LEARN] posts worth studying. 3–5 items max. Format: [LEARN] @handle — what to learn. Why it matters: concrete skill or capability this changes. — url

## BUILD IDEAS
3–5 concrete product, automation, or agent ideas inspired by the scan. Prefer things buildable in a weekend. Format: idea name — source @handle/url — what to build — why it matters.

## CONTENT ANGLES
5–7 content angles usable across LinkedIn, X, newsletter, or short-form video. Format: angle — source @handle/url — best format(s) — hook or thesis.

## TOP FEED
Top 8–10 remaining notable posts not already covered above, ranked by relevance. Format: @handle — summary. Why it matters: one sentence. (likes: X) — url
---

Skip: retweets of old content, generic motivational posts, and pure promo with no substance. Never put the same post in two sections."""

    response = call_grok_x_search(api_key, prompt, from_date=from_date, to_date=to_date)
    summary = extract_text_from_response(response)

    return {
        "scan_time": now.isoformat(),
        "hours_back": hours,
        "accounts_queried": handles,
        "from_date": from_date,
        "to_date": to_date,
        "summary": summary,
        "raw_response": response,
    }


def scan_grouped_accounts(api_key, hours):
    """Scan curated account groups separately, then merge the results."""
    grouped_results = []
    combined_handles = []

    for group in DEFAULT_SCAN_GROUPS:
        handles = ordered_unique(group + MUST_SURFACE_HANDLES)
        result = scan_accounts(handles, api_key, hours)
        if has_meaningful_results(result.get("summary", "")):
            grouped_results.append(result)
        combined_handles.extend(handles)

    summary = merge_summaries([result["summary"] for result in grouped_results])
    last_result = grouped_results[-1] if grouped_results else {}
    return {
        "scan_time": last_result.get("scan_time"),
        "hours_back": hours,
        "accounts_queried": ordered_unique(combined_handles),
        "from_date": last_result.get("from_date"),
        "to_date": last_result.get("to_date"),
        "summary": summary,
        "raw_response": None,
    }


def fallback_must_surface_scan(api_key, hours):
    """Run a smaller, reliable scan over the must-watch handles only."""
    if not MUST_SURFACE_HANDLES:
        return None
    result = scan_accounts(MUST_SURFACE_HANDLES, api_key, hours)
    if not has_meaningful_results(result.get("summary", "")):
        return None
    return result


def targeted_rescan_missing_handles(api_key, hours, summary):
    """Retry only the required handles that did not surface in the summary."""
    coverage = coverage_details(summary)
    missing_handles = coverage["missing_must_surface"]
    if not missing_handles:
        return None

    result = scan_accounts(missing_handles, api_key, hours)
    if not has_meaningful_results(result.get("summary", "")):
        return None
    return result


def search_topic(query, api_key, hours):
    """Search X for a specific topic or query."""
    now = datetime.now(timezone.utc)
    since = now - timedelta(hours=hours)
    from_date = since.strftime("%Y-%m-%d")
    to_date = now.strftime("%Y-%m-%d")

    prompt = f"""Search X/Twitter for the most recent and noteworthy posts about: {query}

Look at the last {hours} hours. Provide:
1. The most discussed angles and opinions
2. Key posts with author handles and URLs
3. Any breaking news or announcements
4. Engagement levels (likes, retweets) where visible

Focus on substantive posts with real information, not generic takes."""

    response = call_grok_x_search(api_key, prompt, from_date=from_date, to_date=to_date)
    summary = extract_text_from_response(response)

    return {
        "scan_time": now.isoformat(),
        "query": query,
        "hours_back": hours,
        "from_date": from_date,
        "to_date": to_date,
        "summary": summary,
        "raw_response": response,
    }


def main():
    parser = argparse.ArgumentParser(description="Scan X/Twitter via xAI Grok API")
    parser.add_argument("--hours", type=int, default=48, help="Hours to look back (default: 48)")
    parser.add_argument("--handles", nargs="+", default=None, help="Specific handles to scan")
    parser.add_argument("--query", type=str, default=None, help="Freeform search query instead of an account scan")
    parser.add_argument("--summary-only", action="store_true", help="Print only the summary text, not full JSON")
    args = parser.parse_args()

    api_key = load_api_key()
    is_default_scan = not args.query and not args.handles

    if args.query:
        result = search_topic(args.query, api_key, args.hours)
    elif args.handles:
        # Explicit handle list — scan exactly what was asked for, no coverage
        # enforcement and no fallback machinery.
        scoped_handles = ordered_unique(normalize_handle(h) for h in args.handles)
        result = scan_accounts(scoped_handles, api_key, args.hours, enforce_coverage=False)
    else:
        handles = ordered_unique(DEFAULT_HANDLES + MUST_SURFACE_HANDLES)
        result = scan_accounts(handles, api_key, args.hours)
        # If the first pass came back thin or missed required accounts, escalate:
        # scan curated groups, then fall back to a must-surface-only scan.
        if not has_meaningful_results(result.get("summary", "")) or not has_required_coverage(
            result.get("summary", "")
        ):
            fallback_hours = max(args.hours, 48)
            grouped_result = scan_grouped_accounts(api_key, fallback_hours)
            if has_meaningful_results(grouped_result.get("summary", "")):
                result = grouped_result
            else:
                must_surface_result = fallback_must_surface_scan(api_key, fallback_hours)
                if must_surface_result:
                    result = must_surface_result
        # Retry any still-missing required handles and merge them in.
        if has_meaningful_results(result.get("summary", "")):
            targeted_result = targeted_rescan_missing_handles(
                api_key, max(args.hours, 48), result.get("summary", "")
            )
            if targeted_result:
                result["summary"] = merge_summaries(
                    [result.get("summary", ""), targeted_result.get("summary", "")]
                )

    # The coverage footer only makes sense for the default watchlist scan.
    if is_default_scan and has_meaningful_results(result.get("summary", "")):
        result["summary"] = append_coverage_section(result["summary"])

    summary = result.get("summary", "")
    if not has_meaningful_results(summary):
        print(
            "ERROR: X scan returned no usable summary. This usually means xAI/X retrieval failed or returned empty coverage.",
            file=sys.stderr,
        )
        sys.exit(2)

    if args.summary_only:
        print(summary)
    else:
        # Print without raw_response for cleaner output (it's large).
        clean_result = {k: v for k, v in result.items() if k != "raw_response"}
        print(json.dumps(clean_result, indent=2))


if __name__ == "__main__":
    main()
