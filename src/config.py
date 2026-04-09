import os
from pathlib import Path

import yaml


class Config:
    def __init__(self, config_path: str = None):
        if config_path is None:
            config_path = os.environ.get("COACH_CONFIG", "config.yaml")

        self._raw = self._load(config_path)
        self.app = self._raw.get("app", {})
        self.llm = self._raw.get("llm", {})
        self.embedding = self._raw.get("embedding", {})
        self.textbook = self._raw.get("textbook", {})
        self.review = self._raw.get("review", {})
        self.teaching = self._raw.get("teaching", {})

    def _load(self, path: str) -> dict:
        p = Path(path)
        if not p.exists():
            raise FileNotFoundError(f"Config file not found: {path}")
        with open(p, "r", encoding="utf-8") as f:
            return yaml.safe_load(f) or {}

    def get(self, key_path: str, default=None):
        """Get nested config value by dot-separated path, e.g. 'llm.provider'"""
        keys = key_path.split(".")
        value = self._raw
        for key in keys:
            if isinstance(value, dict):
                value = value.get(key)
            else:
                return default
            if value is None:
                return default
        return value
