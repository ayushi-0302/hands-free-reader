import json
import os


class Config:
    def __init__(self, path="config/user.json", base_path="config/default.json"):
        self.path = path
        self.base_path = base_path
        self.data = self.load_config()

    def load_config(self):
        base = self._load_file(self.base_path)

        if not os.path.exists(self.path):
            return base

        user = self._load_file(self.path)
        return self.merge_configs(base, user)

    def _load_file(self, path):
        try:
            with open(path, "r") as f:
                return json.load(f)
        except Exception:
            return {}

    def merge_configs(self, base, user):
        merged = base.copy()
        for key in user:
            if key in merged and isinstance(merged[key], dict):
                merged[key].update(user[key])
            else:
                merged[key] = user[key]
        return merged

    def get(self, *keys):
        val = self.data
        for k in keys:
            if isinstance(val, dict) and k in val:
                val = val[k]
            else:
                return None
        return val