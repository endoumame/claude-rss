import json
from collections import defaultdict
from datetime import datetime, timezone
from pathlib import Path

from jinja2 import Environment, FileSystemLoader


def build(feed_items, x_data, config):
    """Generate static HTML dashboard and optional JSON archive."""
    output_dir = Path(config.get("output_dir", "docs"))
    output_dir.mkdir(parents=True, exist_ok=True)

    # Group feeds by category
    feeds_by_category = defaultdict(list)
    for item in feed_items:
        feeds_by_category[item["category"]].append(item)

    now = datetime.now(timezone.utc)

    env = Environment(loader=FileSystemLoader("templates"))
    template = env.get_template("dashboard.html")

    html = template.render(
        title=config.get("title", "Daily Trends Dashboard"),
        generated_at=now.strftime("%Y-%m-%d %H:%M UTC"),
        feeds_by_category=dict(feeds_by_category),
        x_trends=x_data.get("trends", []),
        x_timeline=x_data.get("timeline", []),
        x_search=x_data.get("search", []),
    )

    (output_dir / "index.html").write_text(html, encoding="utf-8")
    print(f"Generated {output_dir / 'index.html'}")

    # Archive daily JSON
    if config.get("archive", False):
        data_dir = output_dir / "data"
        data_dir.mkdir(parents=True, exist_ok=True)
        archive_file = data_dir / f"{now.strftime('%Y-%m-%d')}.json"
        archive = {
            "generated_at": now.isoformat(),
            "feeds": feed_items,
            "x": x_data,
        }
        archive_file.write_text(json.dumps(archive, ensure_ascii=False, indent=2), encoding="utf-8")
        print(f"Archived {archive_file}")
