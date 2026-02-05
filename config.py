"""
Configuration module
Save and load region settings to JSON file.
"""
import json
import os
from typing import Optional, Tuple

# Config file path (same directory as app)
CONFIG_FILE = os.path.join(os.path.dirname(os.path.abspath(__file__)), "config.json")


def save_region(region: Tuple[int, int, int, int]) -> None:
    """Save region settings.

    Args:
        region: (x, y, width, height)
    """
    config = load_config()
    config["region"] = {
        "x": region[0],
        "y": region[1],
        "width": region[2],
        "height": region[3]
    }
    save_config(config)


def load_region() -> Optional[Tuple[int, int, int, int]]:
    """Load saved region settings.

    Returns:
        (x, y, width, height) or None.
    """
    config = load_config()
    if "region" in config:
        r = config["region"]
        return (r["x"], r["y"], r["width"], r["height"])
    return None


def load_config() -> dict:
    """Load config file."""
    if os.path.exists(CONFIG_FILE):
        try:
            with open(CONFIG_FILE, 'r', encoding='utf-8') as f:
                return json.load(f)
        except:
            pass
    return {}


def save_config(config: dict) -> None:
    """Save config file."""
    with open(CONFIG_FILE, 'w', encoding='utf-8') as f:
        json.dump(config, f, indent=2, ensure_ascii=False)
