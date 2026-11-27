"""读取运行配置。

优先级从低到高：
1. config/env/{APP_ENV}.yaml 里的 base_url、timeout
2. 进程环境变量 BASE_URL、TIMEOUT、API_TOKEN、APP_ENV
3. 项目根目录 .env（只补充尚未设置的变量，不覆盖 2）

Token 不写入 yaml，避免配置文件进仓库后泄露凭证。
"""

from __future__ import annotations

import os
from dataclasses import dataclass
from pathlib import Path

import yaml
from dotenv import load_dotenv

# 本文件位于 config/settings.py，上一级就是项目根目录。
# 用绝对路径，这样在任意工作目录执行 pytest 都能找到配置。
PROJECT_ROOT = Path(__file__).resolve().parents[1]


class ConfigError(Exception):
    """配置缺失或非法。消息里写清该改哪个变量，方便直接定位。"""


@dataclass(frozen=True)
class Settings:
    """一次测试运行使用的只读配置。"""

    env: str
    base_url: str
    timeout: float
    token: str

    def __repr__(self) -> str:
        # 日志和失败信息里可能打印 Settings，Token 必须打码。
        return (
            f"Settings(env={self.env!r}, base_url={self.base_url!r}, "
            f"timeout={self.timeout!r}, token='***')"
        )


def load_settings() -> Settings:
    """加载当前环境配置。API_TOKEN 为空时直接失败，避免发出未鉴权请求。"""
    load_dotenv(PROJECT_ROOT / ".env", override=False)

    env_name = os.getenv("APP_ENV", "test").strip().lower()
    env_file = PROJECT_ROOT / "config" / "env" / f"{env_name}.yaml"
    if not env_file.is_file():
        known = sorted(path.stem for path in (PROJECT_ROOT / "config" / "env").glob("*.yaml"))
        raise ConfigError(
            f"未知环境 APP_ENV={env_name!r}，找不到 {env_file.name}。"
            f"可选值：{', '.join(known)}"
        )

    with env_file.open(encoding="utf-8") as handle:
        raw = yaml.safe_load(handle) or {}
    if not isinstance(raw, dict):
        raise ConfigError(f"{env_file} 的内容必须是键值映射")

    base_url = os.getenv("BASE_URL", str(raw.get("base_url", ""))).strip().rstrip("/")
    if not base_url:
        raise ConfigError(f"{env_file.name} 未配置 base_url，也没有环境变量 BASE_URL")

    timeout_text = os.getenv("TIMEOUT", str(raw.get("timeout", 10))).strip()
    try:
        timeout = float(timeout_text)
    except ValueError as exc:
        raise ConfigError(f"TIMEOUT 必须是数字，当前值：{timeout_text!r}") from exc
    if timeout <= 0:
        raise ConfigError(f"TIMEOUT 必须大于 0，当前值：{timeout}")

    token = os.getenv("API_TOKEN", "").strip()
    if not token:
        raise ConfigError(
            "未设置 API_TOKEN。请复制 .env.example 为 .env 并填入 Bearer Token。"
            "JSONPlaceholder 不校验该值，但客户端仍会带上 Authorization 头。"
        )

    return Settings(env=env_name, base_url=base_url, timeout=timeout, token=token)
