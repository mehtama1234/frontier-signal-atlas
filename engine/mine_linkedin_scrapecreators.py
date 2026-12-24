#!/usr/bin/env python3
"""ScrapeCreators LinkedIn Post Miner for Signal-Desk OS.

Mines high-signal LinkedIn post series via the ScrapeCreators REST API
(https://api.scrapecreators.com), writes SHA-256-pinned Markdown files into
`<target>/raw-material/uploaded/linkedin/`, updates `index.json`, and extracts
outbound primary-source URLs (arXiv, GitHub, PDFs, blogs) into
`phase2_seed_urls.json` (with automatic `lnkd.in` shortlink resolution).

Loads SCRAPECREATORS_API_KEY automatically from environment or ~/.env.
Never prints or logs the API key.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import os
import re
import sys
import urllib.error
import urllib.parse
import urllib.request
from datetime import datetime, timezone
from pathlib import Path
from typing import Any


API_BASE = "https://api.scrapecreators.com"
URL_RE = re.compile(r"https?://[^\s\)\]\}<>\"']+", re.IGNORECASE)
HASHTAG_RE = re.compile(r"#[A-Za-z0-9_]+")
DAY_RE = re.compile(r"\bDay\s+(\d{1,2})\b", re.IGNORECASE)
ACTIVITY_ID_RE = re.compile(r"activity[-:](\d{15,22})")
LNKD_INTERSTITIAL_RE = re.compile(
    r'href=["\'](https?://(?!www\.linkedin\.com|lnkd\.in)[^"\']+)["\']',
    re.IGNORECASE,
)


def load_api_key() -> str:
    key = os.environ.get("SCRAPECREATORS_API_KEY", "").strip()
    if key:
        return key
    env_file = Path.home() / ".env"
    if env_file.is_file():
        for raw in env_file.read_text(encoding="utf-8", errors="ignore").splitlines():
            line = raw.strip()
            if not line or line.startswith("#"):
                continue
            if line.startswith("SCRAPECREATORS_API_KEY="):
                val = line.split("=", 1)[1].strip().strip('"').strip("'")
                if val:
                    return val
    raise RuntimeError(
        "SCRAPECREATORS_API_KEY not found in environment or ~/.env."
    )


def api_get(path: str, params: dict[str, Any], api_key: str) -> dict[str, Any]:
    clean_params = {k: v for k, v in params.items() if v is not None and v != ""}
    qs = urllib.parse.urlencode(clean_params)
    url = f"{API_BASE}{path}?{qs}" if qs else f"{API_BASE}{path}"
    req = urllib.request.Request(
        url,
        headers={
            "x-api-key": api_key,
            "User-Agent": "SignalDeskOS-LinkedInMiner/1.1",
            "Accept": "application/json",
        },
    )
    try:
        with urllib.request.urlopen(req, timeout=35) as resp:
            return json.loads(resp.read().decode("utf-8", errors="replace"))
    except urllib.error.HTTPError as exc:
        body = exc.read().decode("utf-8", errors="replace")[:400]
        if exc.code in (404, 500, 502, 503, 504):
            return {"success": False, "posts": [], f"_http_{exc.code}": body}
        raise RuntimeError(f"ScrapeCreators HTTP {exc.code} on {path}: {body}") from exc


def slugify(text: str, max_len: int = 48) -> str:
    s = re.sub(r"[^a-zA-Z0-9]+", "-", (text or "").lower()).strip("-")
    return s[:max_len] or "post"


def canonical_post_key(activity_urn: str, post_url: str, fallback_text: str) -> tuple[str, str]:
    """Return (canonical_key, 12-char suffix) resilient to missing activityUrn."""
    for src in (activity_urn, post_url):
        m = ACTIVITY_ID_RE.search(src or "")
        if m:
            act_id = m.group(1)
            return f"urn:li:activity:{act_id}", act_id[-12:]
    clean_url = (post_url or "").split("?", 1)[0].rstrip("/").lower()
    if clean_url:
        return clean_url, hashlib.sha256(clean_url.encode("utf-8")).hexdigest()[:12]
    digest = hashlib.sha256((fallback_text or "").encode("utf-8")).hexdigest()[:12]
    return f"hash:{digest}", digest


def extract_urls(text: str) -> list[str]:
    found = []
    seen = set()
    for m in URL_RE.findall(text or ""):
        cleaned = m.rstrip(".,;:!?")
        if cleaned not in seen:
            seen.add(cleaned)
            found.append(cleaned)
    return found


def resolve_shortlink(url: str, cache: dict[str, str]) -> str:
    if url in cache:
        return cache[url]
    if "lnkd.in/" not in url.lower():
        return url
    try:
        req = urllib.request.Request(
            url,
            headers={
                "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36",
                "Accept": "text/html,application/xhtml+xml,*/*",
            },
        )
        with urllib.request.urlopen(req, timeout=8) as resp:
            final_url = resp.geturl()
            if final_url and "lnkd.in/" not in final_url.lower() and "linkedin.com/redir" not in final_url.lower():
                cache[url] = final_url
                return final_url
            body = resp.read(24000).decode("utf-8", errors="ignore")
            for m in LNKD_INTERSTITIAL_RE.findall(body):
                if not any(skip in m.lower() for skip in ("licdn.com", "w3.org", "schema.org", "linkedin.com")):
                    cache[url] = m
                    return m
    except Exception:
        pass
    cache[url] = url
    return url


def classify_url(url: str) -> str:
    low = url.lower()
    if "arxiv.org" in low:
        return "arxiv"
    if "github.com" in low:
        return "github"
    if low.endswith(".pdf") or ".pdf?" in low:
        return "pdf"
    if any(d in low for d in ("ieeexplore.ieee.org", "dl.acm.org", "openreview.net", "nature.com", "science.org", "proceedings.")):
        return "academic_paper"
    if any(d in low for d in ("research.google", "deepmind", "openai.com", "anthropic.com", "huggingface.co", "nvidia.com", "blog.google", "ai.meta.com")):
        return "industrial_lab"
    if "linkedin.com" in low or "lnkd.in" in low:
        return "linkedin_or_shortlink"
    return "web"


def normalize_post(raw: dict[str, Any], source_query: str = "") -> dict[str, Any]:
    author = raw.get("author") if isinstance(raw.get("author"), dict) else {}
    author_name = (
        author.get("name")
        or raw.get("authorName")
        or raw.get("name")
        or "Unknown Author"
    )
    author_url = author.get("url") or raw.get("authorUrl") or ""
    post_url = raw.get("url") or raw.get("postUrl") or raw.get("link") or ""
    raw_urn = str(raw.get("activityUrn") or raw.get("urn") or "")
    date_pub = str(raw.get("datePublished") or raw.get("publishedAt") or raw.get("date") or "")
    text = str(raw.get("description") or raw.get("text") or raw.get("commentary") or "").strip()

    canonical_key, urn_tail = canonical_post_key(raw_urn, post_url, text)
    activity_urn = canonical_key if canonical_key.startswith("urn:li:activity:") else raw_urn

    comments_raw = raw.get("comments") or []
    comments_norm: list[dict[str, str]] = []
    comment_texts: list[str] = []
    if isinstance(comments_raw, list):
        for c in comments_raw:
            if isinstance(c, dict):
                c_author = c.get("author", {})
                c_name = c_author.get("name") if isinstance(c_author, dict) else str(c.get("authorName") or "")
                c_text = str(c.get("text") or c.get("comment") or c.get("description") or "").strip()
                if c_text:
                    comments_norm.append({"author": c_name or "Commenter", "text": c_text})
                    comment_texts.append(c_text)

    combined_text = text + "\n" + "\n".join(comment_texts)
    urls = extract_urls(combined_text)
    hashtags = sorted(set(HASHTAG_RE.findall(text)))
    day_match = DAY_RE.search(text)
    series_day = int(day_match.group(1)) if day_match else None

    date_prefix = "undated"
    m_date = re.match(r"(\d{4}-\d{2}-\d{2})", date_pub)
    if m_date:
        date_prefix = m_date.group(1)

    return {
        "canonical_key": canonical_key,
        "activity_urn": activity_urn,
        "post_url": post_url,
        "date_published": date_pub,
        "date_prefix": date_prefix,
        "author_name": author_name,
        "author_url": author_url,
        "series_day": series_day,
        "hashtags": hashtags,
        "text": text,
        "comments": comments_norm,
        "extracted_urls": urls,
        "source_query": source_query,
        "urn_tail": urn_tail,
    }


def merge_posts(a: dict[str, Any], b: dict[str, Any]) -> dict[str, Any]:
    """Keep the richer version when the same post arrives from multiple queries."""
    best = b if (len(b.get("text", "")) + len(b.get("comments", [])) * 80) > (len(a.get("text", "")) + len(a.get("comments", [])) * 80) else a
    other = a if best is b else b
    merged = dict(best)
    if not merged.get("date_published") and other.get("date_published"):
        merged["date_published"] = other["date_published"]
        merged["date_prefix"] = other["date_prefix"]
    if not merged.get("activity_urn") and other.get("activity_urn"):
        merged["activity_urn"] = other["activity_urn"]
    if merged.get("series_day") is None and other.get("series_day") is not None:
        merged["series_day"] = other["series_day"]
    merged["extracted_urls"] = list(dict.fromkeys((merged.get("extracted_urls") or []) + (other.get("extracted_urls") or [])))
    merged["hashtags"] = sorted(set((merged.get("hashtags") or []) + (other.get("hashtags") or [])))
    return merged


def author_matches(post: dict[str, Any], author_filter: str) -> bool:
    if not author_filter:
        return True
    needle = author_filter.lower().strip()
    haystack = f"{post['author_name']} {post['author_url']} {post['post_url']}".lower()
    return needle in haystack


def render_post_markdown(post: dict[str, Any], resolved_map: dict[str, str]) -> str:
    first_line = (post["text"].splitlines()[0] if post["text"] else "LinkedIn Post").strip()
    title = first_line[:110] + ("..." if len(first_line) > 110 else "")
    lines = [
        "---",
        'source_kind: "linkedin_post"',
        f'activity_urn: "{post["activity_urn"]}"',
        f'post_url: "{post["post_url"]}"',
        f'date_published: "{post["date_published"]}"',
        f'author_name: "{post["author_name"]}"',
        f'author_url: "{post["author_url"]}"',
        f'series_day: {post["series_day"] if post["series_day"] is not None else "null"}',
        f'source_query: "{post["source_query"]}"',
        'review_status: "draft_awaiting_meaning_review"',
        "claims_allowed: false",
        "---",
        "",
        f"# {title}",
        "",
        f"- **Author:** {post['author_name']} ({post['author_url']})",
        f"- **Published:** {post['date_published'] or 'unknown'}",
        f"- **Post URL:** {post['post_url']}",
    ]
    if post["series_day"] is not None:
        lines.append(f"- **Detected Series Day:** Day {post['series_day']}")
    if post["hashtags"]:
        lines.append(f"- **Hashtags:** {' '.join(post['hashtags'])}")
    lines.extend(["", "## Post Body", "", post["text"] or "(empty)", ""])

    if post["extracted_urls"]:
        lines.append("## Extracted Links")
        lines.append("")
        for u in post["extracted_urls"]:
            resolved = resolved_map.get(u, u)
            cat = classify_url(resolved)
            if resolved != u:
                lines.append(f"- `[{cat}]` {resolved} *(from {u})*")
            else:
                lines.append(f"- `[{cat}]` {u}")
        lines.append("")

    if post["comments"]:
        lines.append("## Captured Comments")
        lines.append("")
        for c in post["comments"]:
            lines.append(f"- **{c['author']}:** {c['text']}")
        lines.append("")

    return "\n".join(lines)


def fetch_search(query: str, max_pages: int, api_key: str) -> tuple[list[dict[str, Any]], Any]:
    collected: list[dict[str, Any]] = []
    cursor: str | None = None
    credits_remaining = None
    for _ in range(1, max_pages + 1):
        params: dict[str, Any] = {"query": query}
        if cursor is not None:
            params["cursor"] = cursor
        res = api_get("/v1/linkedin/search/posts", params, api_key)
        credits_remaining = res.get("credits_remaining", credits_remaining)
        posts = res.get("posts") or []
        if not posts:
            break
        collected.extend(posts)
        next_cursor = res.get("cursor")
        if not next_cursor or str(next_cursor) == str(cursor):
            break
        cursor = str(next_cursor)
    return collected, credits_remaining


def fetch_profile(url: str, api_key: str) -> tuple[list[dict[str, Any]], Any]:
    res = api_get("/v1/linkedin/profile", {"url": url}, api_key)
    posts = res.get("recentPosts") or res.get("posts") or res.get("activity") or []
    return posts if isinstance(posts, list) else [], res.get("credits_remaining")


def fetch_single_post(url: str, api_key: str) -> tuple[list[dict[str, Any]], Any]:
    res = api_get("/v1/linkedin/post", {"url": url}, api_key)
    post = res.get("post") or res
    return ([post] if isinstance(post, dict) else []), res.get("credits_remaining")


def fetch_company(url: str, max_pages: int, api_key: str) -> tuple[list[dict[str, Any]], Any]:
    collected: list[dict[str, Any]] = []
    credits_remaining = None
    for page in range(1, min(max_pages, 7) + 1):
        res = api_get("/v1/linkedin/company/posts", {"url": url, "page": page}, api_key)
        credits_remaining = res.get("credits_remaining", credits_remaining)
        posts = res.get("posts") or []
        if not posts:
            break
        collected.extend(posts)
    return collected, credits_remaining


def write_pack(target: Path, posts: list[dict[str, Any]], resolve_shortlinks: bool = True) -> dict[str, Any]:
    out_dir = target / "raw-material" / "uploaded" / "linkedin"
    out_dir.mkdir(parents=True, exist_ok=True)
    idx_path = out_dir / "index.json"
    existing_entries: dict[str, dict[str, Any]] = {}
    if idx_path.is_file():
        try:
            old = json.loads(idx_path.read_text(encoding="utf-8"))
            for item in old.get("posts", []):
                ckey, _ = canonical_post_key(
                    item.get("activity_urn", ""),
                    item.get("post_url", ""),
                    item.get("filename", ""),
                )
                prev = existing_entries.get(ckey)
                if prev:
                    # Remove older duplicate file if a cleaner URN-backed one exists
                    if prev.get("bytes", 0) >= item.get("bytes", 0):
                        dup_file = out_dir / item.get("filename", "")
                        if dup_file.is_file() and dup_file.name != prev.get("filename"):
                            dup_file.unlink(missing_ok=True)
                        continue
                    else:
                        dup_file = out_dir / prev.get("filename", "")
                        if dup_file.is_file() and dup_file.name != item.get("filename"):
                            dup_file.unlink(missing_ok=True)
                existing_entries[ckey] = item
        except Exception:
            pass

    # Resolve shortlinks across new and existing entries
    resolved_cache: dict[str, str] = {}
    if resolve_shortlinks:
        all_raw_urls: list[str] = []
        for p in posts:
            all_raw_urls.extend(p.get("extracted_urls") or [])
        for item in existing_entries.values():
            all_raw_urls.extend(item.get("extracted_urls") or [])
        for u in dict.fromkeys(all_raw_urls):
            if "lnkd.in/" in u.lower():
                resolve_shortlink(u, resolved_cache)

    written_new = 0
    for post in posts:
        ckey = post["canonical_key"]
        author_slug = slugify(post["author_name"], 28)
        day_tag = f"day{post['series_day']:02d}-" if post["series_day"] is not None else ""
        fname = f"{post['date_prefix']}-{author_slug}-{day_tag}{post['urn_tail']}.md"
        fpath = out_dir / fname

        # If an older file existed under a different name for this canonical key, remove it
        prev = existing_entries.get(ckey)
        if prev and prev.get("filename") and prev["filename"] != fname:
            old_f = out_dir / prev["filename"]
            if old_f.is_file():
                old_f.unlink(missing_ok=True)

        md = render_post_markdown(post, resolved_cache)
        raw_bytes = md.encode("utf-8")
        digest = hashlib.sha256(raw_bytes).hexdigest()
        if not fpath.is_file() or hashlib.sha256(fpath.read_bytes()).hexdigest() != digest:
            fpath.write_bytes(raw_bytes)
            written_new += 1

        resolved_urls = list(dict.fromkeys(resolved_cache.get(u, u) for u in post["extracted_urls"]))
        existing_entries[ckey] = {
            "path": str(fpath.relative_to(target)).replace("\\", "/"),
            "filename": fname,
            "activity_urn": post["activity_urn"],
            "post_url": post["post_url"],
            "date_published": post["date_published"],
            "author_name": post["author_name"],
            "author_url": post["author_url"],
            "series_day": post["series_day"],
            "hashtags": post["hashtags"],
            "extracted_urls": post["extracted_urls"],
            "resolved_urls": resolved_urls,
            "bytes": len(raw_bytes),
            "sha256": digest,
        }

    # Ensure existing entries also carry resolved_urls
    for item in existing_entries.values():
        if "resolved_urls" not in item:
            item["resolved_urls"] = list(
                dict.fromkeys(resolved_cache.get(u, u) for u in (item.get("extracted_urls") or []))
            )

    all_posts = sorted(
        existing_entries.values(),
        key=lambda x: (
            x.get("series_day") if x.get("series_day") is not None else 9999,
            x.get("date_published") or "",
            x.get("filename") or "",
        ),
    )

    seed_map: dict[str, dict[str, Any]] = {}
    for entry in all_posts:
        for u in entry.get("resolved_urls") or entry.get("extracted_urls") or []:
            cat = classify_url(u)
            if u not in seed_map:
                seed_map[u] = {"url": u, "category": cat, "cited_in": []}
            if entry["filename"] not in seed_map[u]["cited_in"]:
                seed_map[u]["cited_in"].append(entry["filename"])

    primary_anchor_cats = {"arxiv", "github", "pdf", "academic_paper", "industrial_lab"}
    primary_anchor_count = sum(1 for v in seed_map.values() if v["category"] in primary_anchor_cats)
    days_detected = sorted({p["series_day"] for p in all_posts if p.get("series_day") is not None})

    index_payload = {
        "schema_version": "1.1",
        "generated_utc": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
        "review_status": "draft_awaiting_meaning_review",
        "claims_allowed": False,
        "post_count": len(all_posts),
        "days_detected": days_detected,
        "signal_triage": {
            "unique_posts": len(all_posts),
            "primary_anchor_urls": primary_anchor_count,
            "total_seed_urls": len(seed_map),
            "shortlinks_resolved": sum(1 for k, v in resolved_cache.items() if k != v),
            "ready_for_course_factory": len(all_posts) >= 3 and primary_anchor_count >= 2,
        },
        "posts": all_posts,
    }
    idx_path.write_text(json.dumps(index_payload, indent=2) + "\n", encoding="utf-8")

    seeds_path = out_dir / "phase2_seed_urls.json"
    seeds_payload = {
        "generated_utc": index_payload["generated_utc"],
        "total_urls": len(seed_map),
        "primary_anchor_urls": primary_anchor_count,
        "urls": sorted(seed_map.values(), key=lambda x: (x["category"], x["url"])),
    }
    seeds_path.write_text(json.dumps(seeds_payload, indent=2) + "\n", encoding="utf-8")
    return {
        "out_dir": str(out_dir),
        "total_indexed": len(all_posts),
        "written_or_updated": written_new,
        "days_detected": days_detected,
        "seed_urls_count": len(seed_map),
        "primary_anchor_urls": primary_anchor_count,
        "shortlinks_resolved": index_payload["signal_triage"]["shortlinks_resolved"],
    }


def run_roster(roster_path: Path, scratch_root: Path, author_id: str, max_pages: int, resolve_shortlinks: bool, api_key: str) -> int:
    roster = json.loads(roster_path.read_text(encoding="utf-8"))
    results = []
    for entry in roster.get("authors", []):
        if not entry.get("enabled", True):
            continue
        if author_id and entry.get("id") != author_id:
            continue
        target_repo = scratch_root / entry["target_repo"]
        dedup: dict[str, dict[str, Any]] = {}
        credits_remaining = None
        for q in entry.get("queries", []):
            raw_posts, credits_remaining = fetch_search(q, max_pages, api_key)
            for rp in raw_posts:
                np = normalize_post(rp, source_query=q)
                if not author_matches(np, entry.get("author_handle", "")):
                    continue
                ck = np["canonical_key"]
                dedup[ck] = merge_posts(dedup[ck], np) if ck in dedup else np
        if entry.get("profile_url"):
            try:
                raw_posts, credits_remaining = fetch_profile(entry["profile_url"], api_key)
                for rp in raw_posts:
                    np = normalize_post(rp, source_query=f"profile:{entry['profile_url']}")
                    ck = np["canonical_key"]
                    dedup[ck] = merge_posts(dedup[ck], np) if ck in dedup else np
            except Exception as exc:
                print(f"WARN profile fetch failed for {entry['id']}: {exc}", file=sys.stderr)
        summary = write_pack(target_repo, list(dedup.values()), resolve_shortlinks=resolve_shortlinks)
        summary["author_id"] = entry["id"]
        summary["credits_remaining"] = credits_remaining
        results.append(summary)
    print(json.dumps(results, indent=2))
    return 0


def main() -> int:
    parser = argparse.ArgumentParser(description="Mine LinkedIn posts via ScrapeCreators into Signal-Desk OS.")
    parser.add_argument("--target", help="Target course repository path")
    parser.add_argument("--mode", choices=["search", "profile", "post", "company"], default="search")
    parser.add_argument("--query", action="append", default=[], help="Search query (repeatable for --mode search)")
    parser.add_argument("--url", help="LinkedIn profile, post, or company URL")
    parser.add_argument("--author-filter", default="", help="Keep only posts matching this author name/handle")
    parser.add_argument("--max-pages", type=int, default=4, help="Max pagination pages per query")
    parser.add_argument("--no-resolve-shortlinks", action="store_true", help="Skip resolving lnkd.in shortlinks")
    parser.add_argument("--roster", help="Run batch harvest from a linkedin-roster.json file")
    parser.add_argument("--roster-root", default=".", help="Parent directory containing target repos for --roster")
    parser.add_argument("--author-id", default="", help="Optional single author id when using --roster")
    args = parser.parse_args()

    api_key = load_api_key()
    resolve_shortlinks = not args.no_resolve_shortlinks

    if args.roster:
        return run_roster(
            Path(args.roster).resolve(),
            Path(args.roster_root).resolve(),
            args.author_id,
            args.max_pages,
            resolve_shortlinks,
            api_key,
        )

    if not args.target:
        print("ERROR: --target is required unless --roster is used", file=sys.stderr)
        return 2

    target = Path(args.target).resolve()
    dedup: dict[str, dict[str, Any]] = {}
    credits_remaining = None

    if args.mode == "search":
        if not args.query:
            print("ERROR: --query is required for --mode search", file=sys.stderr)
            return 2
        for q in args.query:
            raw_posts, credits_remaining = fetch_search(q, args.max_pages, api_key)
            for rp in raw_posts:
                np = normalize_post(rp, source_query=q)
                if not author_matches(np, args.author_filter):
                    continue
                ck = np["canonical_key"]
                dedup[ck] = merge_posts(dedup[ck], np) if ck in dedup else np
    elif args.mode == "profile":
        if not args.url:
            print("ERROR: --url is required for --mode profile", file=sys.stderr)
            return 2
        raw_posts, credits_remaining = fetch_profile(args.url, api_key)
        for rp in raw_posts:
            np = normalize_post(rp, source_query=f"profile:{args.url}")
            ck = np["canonical_key"]
            dedup[ck] = merge_posts(dedup[ck], np) if ck in dedup else np
    elif args.mode == "post":
        if not args.url:
            print("ERROR: --url is required for --mode post", file=sys.stderr)
            return 2
        raw_posts, credits_remaining = fetch_single_post(args.url, api_key)
        for rp in raw_posts:
            np = normalize_post(rp, source_query=f"post:{args.url}")
            ck = np["canonical_key"]
            dedup[ck] = merge_posts(dedup[ck], np) if ck in dedup else np
    elif args.mode == "company":
        if not args.url:
            print("ERROR: --url is required for --mode company", file=sys.stderr)
            return 2
        raw_posts, credits_remaining = fetch_company(args.url, args.max_pages, api_key)
        for rp in raw_posts:
            np = normalize_post(rp, source_query=f"company:{args.url}")
            ck = np["canonical_key"]
            dedup[ck] = merge_posts(dedup[ck], np) if ck in dedup else np

    summary = write_pack(target, list(dedup.values()), resolve_shortlinks=resolve_shortlinks)
    summary["credits_remaining"] = credits_remaining
    summary["fetched_matching"] = len(dedup)
    print(json.dumps(summary, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
