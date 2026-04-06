import json
import shutil
import subprocess


def fetch_x_data(config):
    """Fetch X/Twitter data via xurl CLI. Returns empty data if xurl unavailable."""
    result = {"trends": [], "timeline": [], "search": []}

    if not shutil.which("xurl"):
        print("[INFO] xurl not installed, skipping X data")
        return result

    x_config = config.get("x", {})
    if not x_config.get("enabled", False):
        return result

    # Fetch from lists
    for list_id in x_config.get("list_ids", []):
        tweets = _run_xurl(["xurl", "list-timeline", "--list-id", str(list_id),
                            "--count", str(x_config.get("timeline_count", 20))])
        if tweets:
            result["timeline"].extend(tweets)

    # Fetch from search queries
    for query in x_config.get("search_queries", []):
        tweets = _run_xurl(["xurl", "search", query,
                            "--count", str(x_config.get("timeline_count", 20))])
        if tweets:
            result["search"].extend(tweets)

    # Fetch trends
    trends = _run_xurl(["xurl", "trends"])
    if trends:
        result["trends"] = trends

    return result


def _run_xurl(cmd):
    """Run xurl command and parse JSON output."""
    try:
        proc = subprocess.run(cmd, capture_output=True, text=True, timeout=30)
        if proc.returncode != 0:
            print(f"[WARN] xurl failed: {' '.join(cmd)}: {proc.stderr.strip()}")
            return None
        return json.loads(proc.stdout)
    except (subprocess.TimeoutExpired, json.JSONDecodeError) as e:
        print(f"[WARN] xurl error: {' '.join(cmd)}: {e}")
        return None
