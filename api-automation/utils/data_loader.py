"""从 data 目录加载 YAML 测试数据。

用例只表达“测什么”，具体入参放在 data/*.yaml，
换一套数据时不用改 Python。
"""

from __future__ import annotations

from pathlib import Path
from typing import Any

import yaml

PROJECT_ROOT = Path(__file__).resolve().parents[1]
DATA_DIR = PROJECT_ROOT / "data"


def load_yaml(filename: str) -> dict[str, Any]:
    """读取 data 目录下的 yaml，并要求顶层是映射。"""
    path = DATA_DIR / filename
    if not path.is_file():
        raise FileNotFoundError(f"测试数据不存在：{path}")

    with path.open(encoding="utf-8") as handle:
        loaded = yaml.safe_load(handle) or {}
    if not isinstance(loaded, dict):
        raise ValueError(f"{path.name} 的顶层必须是键值映射，当前类型：{type(loaded).__name__}")
    return loaded
