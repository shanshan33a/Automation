"""接口断言。

失败信息里带上状态码和响应体，Allure / pytest-html 里可以直接看到原因。
断言放在测试层调用，api 层只负责发请求。
"""

from __future__ import annotations

from typing import Any

import requests


def assert_status(response: requests.Response, expected: int) -> None:
    """断言 HTTP 状态码。"""
    assert response.status_code == expected, (
        f"状态码不符，期望 {expected}，实际 {response.status_code}，"
        f"响应：{_preview(response.text)}"
    )


def assert_has_keys(payload: dict[str, Any], keys: list[str]) -> None:
    """断言 JSON 对象包含给定字段，不限制额外字段。"""
    missing = [key for key in keys if key not in payload]
    assert not missing, f"响应缺少字段 {missing}，实际内容：{payload}"


def assert_subset(payload: dict[str, Any], expected: dict[str, Any]) -> None:
    """断言 payload 至少包含 expected 里的键和值。"""
    mismatched = {
        key: {"期望": value, "实际": payload.get(key)}
        for key, value in expected.items()
        if payload.get(key) != value
    }
    assert not mismatched, f"字段值不符：{mismatched}"


def _preview(text: str, limit: int = 500) -> str:
    """截断超长响应，避免一条断言把整页列表打进报告。"""
    compact = " ".join(text.split())
    if len(compact) <= limit:
        return compact
    return compact[:limit] + "...(已截断)"
