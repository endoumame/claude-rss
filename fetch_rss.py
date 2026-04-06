import requests
import xmltodict
from datetime import datetime
from email.utils import parsedate_to_datetime


def fetch_feeds(config):
    """Fetch and normalize RSS/Atom feeds from config."""
    items = []
    for feed in config.get("feeds", []):
        try:
            resp = requests.get(feed["url"], timeout=15, headers={
                "User-Agent": "claude-rss/1.0"
            })
            resp.raise_for_status()
            parsed = xmltodict.parse(resp.text)
            items.extend(_normalize(parsed, feed))
        except Exception as e:
            print(f"[WARN] Failed to fetch {feed['name']}: {e}")
    items.sort(key=lambda x: x["published_ts"], reverse=True)
    return items


def _normalize(parsed, feed):
    """Normalize RSS 2.0 or Atom entries to a common format."""
    items = []
    if "rss" in parsed:
        entries = parsed["rss"]["channel"].get("item", [])
        if isinstance(entries, dict):
            entries = [entries]
        for entry in entries:
            items.append({
                "title": entry.get("title", ""),
                "link": entry.get("link", ""),
                "published": entry.get("pubDate", ""),
                "published_ts": _parse_date(entry.get("pubDate", "")),
                "source": feed["name"],
                "category": feed.get("category", ""),
                "summary": _extract_summary(entry),
            })
    elif "feed" in parsed:
        entries = parsed["feed"].get("entry", [])
        if isinstance(entries, dict):
            entries = [entries]
        for entry in entries:
            link = entry.get("link", "")
            if isinstance(link, list):
                link = next((l.get("@href", "") for l in link if l.get("@rel") == "alternate"), link[0].get("@href", ""))
            elif isinstance(link, dict):
                link = link.get("@href", "")
            items.append({
                "title": entry.get("title", ""),
                "link": link,
                "published": entry.get("published", entry.get("updated", "")),
                "published_ts": _parse_date(entry.get("published", entry.get("updated", ""))),
                "source": feed["name"],
                "category": feed.get("category", ""),
                "summary": _extract_summary(entry),
            })
    return items


def _extract_summary(entry):
    """Extract summary text from various field names."""
    for key in ("description", "summary", "content:encoded", "content"):
        val = entry.get(key, "")
        if isinstance(val, dict):
            val = val.get("#text", "")
        if val:
            # Strip HTML tags simply
            import re
            text = re.sub(r"<[^>]+>", "", str(val))
            return text[:200]
    return ""


def _parse_date(date_str):
    """Parse date string to timestamp for sorting."""
    if not date_str:
        return 0
    try:
        return parsedate_to_datetime(date_str).timestamp()
    except Exception:
        pass
    # Try ISO format
    for fmt in ("%Y-%m-%dT%H:%M:%S%z", "%Y-%m-%dT%H:%M:%SZ", "%Y-%m-%d"):
        try:
            return datetime.strptime(date_str, fmt).timestamp()
        except ValueError:
            continue
    return 0
