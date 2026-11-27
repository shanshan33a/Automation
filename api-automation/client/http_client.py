"""基于 requests.Session 的 HTTP 客户端。

职责：
- 拼接 base_url
- 按配置附加 Bearer Token
- 记录请求与响应（Token 打码）
- 把请求和响应挂到 Allure 步骤上

不负责业务断言，调用方拿到 Response 后自行判断。
"""

from __future__ import annotations

import json
from typing import Any

import allure
import requests

from utils.logger import get_logger

logger = get_logger("http")


class HttpClient:
    """一个 Session 对应一套 base_url 和 Token。"""

    def __init__(self, base_url: str, token: str | None = None, timeout: float = 10) -> None:
        self.base_url = base_url.rstrip("/")
        self.timeout = timeout
        self.session = requests.Session()
        # 示例服务收发 JSON。个别接口若要传表单，可在单次 request 里覆盖 Content-Type。
        self.session.headers.update(
            {
                "Accept": "application/json",
                "Content-Type": "application/json",
            }
        )
        if token:
            self.session.headers["Authorization"] = f"Bearer {token}"

    def request(
        self,
        method: str,
        path: str,
        *,
        params: dict[str, Any] | None = None,
        json_body: dict[str, Any] | list[Any] | None = None,
        headers: dict[str, str] | None = None,
    ) -> requests.Response:
        """发送请求并返回原始响应。

        path 以 / 开头，相对 base_url。传绝对地址时不再拼接，便于临时探测。
        参数名使用 json_body，避免和 json 模块重名。
        """
        method_name = method.upper()
        url = self._build_url(path)
        step_title = f"{method_name} {path}"

        with allure.step(step_title):
            self._attach("请求头", self._mask_headers(self._merged_headers(headers)))
            if params is not None:
                self._attach("查询参数", params)
            if json_body is not None:
                self._attach("请求体", json_body)

            logger.info("请求 %s %s params=%s", method_name, url, params)
            try:
                response = self.session.request(
                    method=method_name,
                    url=url,
                    params=params,
                    json=json_body,
                    headers=headers,
                    timeout=self.timeout,
                )
            except requests.RequestException:
                logger.exception("请求失败 %s %s", method_name, url)
                raise

            elapsed_ms = int(response.elapsed.total_seconds() * 1000)
            logger.info(
                "响应 %s %s -> %s (%sms) body=%s",
                method_name,
                url,
                response.status_code,
                elapsed_ms,
                _preview(response.text),
            )
            allure.attach(
                response.text,
                name=f"响应体 {response.status_code}",
                attachment_type=allure.attachment_type.JSON
                if _looks_like_json(response.text)
                else allure.attachment_type.TEXT,
            )
            return response

    def _build_url(self, path: str) -> str:
        if path.startswith("http://") or path.startswith("https://"):
            return path
        return f"{self.base_url}/{path.lstrip('/')}"

    def _merged_headers(self, extra: dict[str, str] | None) -> dict[str, str]:
        merged = dict(self.session.headers)
        if extra:
            merged.update(extra)
        return merged

    @staticmethod
    def _mask_headers(headers: dict[str, str]) -> dict[str, str]:
        """报告和附件里不能出现完整 Token。"""
        masked = dict(headers)
        auth_key = next((key for key in masked if key.lower() == "authorization"), None)
        if auth_key and str(masked[auth_key]).lower().startswith("bearer "):
            masked[auth_key] = "Bearer ***"
        return masked

    @staticmethod
    def _attach(name: str, payload: Any) -> None:
        allure.attach(
            json.dumps(payload, ensure_ascii=False, indent=2, default=str),
            name=name,
            attachment_type=allure.attachment_type.JSON,
        )


def _looks_like_json(text: str) -> bool:
    stripped = text.lstrip()
    return stripped.startswith("{") or stripped.startswith("[")


def _preview(text: str, limit: int = 300) -> str:
    compact = " ".join(text.split())
    if len(compact) <= limit:
        return compact
    return compact[:limit] + "...(已截断)"
