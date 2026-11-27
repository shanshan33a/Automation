"""鉴权头检查。

这些用例不访问网络，只确认客户端按约定设置 Authorization。
JSONPlaceholder 会忽略该头；接到真实接口后，缺头或错 Token 会由服务端用例暴露。
"""

from __future__ import annotations

import allure
import pytest

from client.http_client import HttpClient


@allure.feature("鉴权")
@allure.story("Bearer Token")
@pytest.mark.auth
class TestBearerHeader:
    """Token 是否写入 Session，与具体业务接口无关。"""

    @allure.title("配置了 Token 时请求头为 Bearer")
    @allure.severity(allure.severity_level.CRITICAL)
    def test_token_is_attached_as_bearer(self) -> None:
        client = HttpClient(base_url="https://example.com", token="secret-token", timeout=1)

        # 只检查客户端内存中的默认头，不发出请求。
        assert client.session.headers["Authorization"] == "Bearer secret-token"

    @allure.title("未配置 Token 时不发送 Authorization")
    @allure.severity(allure.severity_level.NORMAL)
    def test_missing_token_omits_authorization(self) -> None:
        client = HttpClient(base_url="https://example.com", token=None, timeout=1)

        assert "Authorization" not in client.session.headers
