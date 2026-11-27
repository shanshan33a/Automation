"""pytest 公共夹具。

测试用例通过夹具拿到 PostsApi，不自己 new Session，
这样鉴权、超时和日志只有一处实现。
"""

from __future__ import annotations

from pathlib import Path
from typing import Any

import pytest

from api.posts_api import PostsApi
from client.http_client import HttpClient
from config.settings import Settings, load_settings
from utils.data_loader import load_yaml


def pytest_configure(config: pytest.Config) -> None:
    """报告插件要求目录事先存在，否则 --html / --alluredir 会写失败。"""
    root = Path(__file__).resolve().parents[1]
    (root / "reports" / "logs").mkdir(parents=True, exist_ok=True)
    (root / "reports" / "allure-results").mkdir(parents=True, exist_ok=True)


@pytest.fixture(scope="session")
def settings() -> Settings:
    """整个测试进程只读一次配置。改 .env 后需要重新执行 pytest。"""
    return load_settings()


@pytest.fixture(scope="session")
def http_client(settings: Settings) -> HttpClient:
    """会话级客户端。

    示例服务无登录态，共享 Session 即可。
    如果以后每个用例要使用不同账号，把 scope 改成 function。
    """
    return HttpClient(
        base_url=settings.base_url,
        token=settings.token,
        timeout=settings.timeout,
    )


@pytest.fixture(scope="session")
def posts_api(http_client: HttpClient) -> PostsApi:
    """帖子接口入口。新增资源时按同样方式再提供一个夹具。"""
    return PostsApi(http_client)


@pytest.fixture(scope="session")
def post_data() -> dict[str, Any]:
    """data/posts.yaml。会话内只解析一次。"""
    return load_yaml("posts.yaml")
