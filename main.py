#!/usr/bin/env python3
import pathlib

import yaml

from build import build
from fetch_rss import fetch_feeds
from fetch_x import fetch_x_data


def main():
    config = yaml.safe_load(pathlib.Path("config.yaml").read_text())
    feed_items = fetch_feeds(config)
    x_data = fetch_x_data(config)
    build(feed_items, x_data, config)


if __name__ == "__main__":
    main()
