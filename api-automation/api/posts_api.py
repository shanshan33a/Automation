"""JSONPlaceholder 的 /posts 资源。

真实项目可按同样方式新增 users_api.py、orders_api.py。
本层只组装路径、查询参数和请求体，不写断言，方便多个用例复用同一个方法。

服务说明：
- GET 返回固定示例数据
- POST / PUT / PATCH / DELETE 只回显请求，不会真正保存
  因此不要把“创建后的 id”当成下一条用例的查询条件
"""

from __future__ import annotations

from typing import Any

import requests

from client.http_client import HttpClient


class PostsApi:
    """帖子资源。"""

    def __init__(self, client: HttpClient) -> None:
        self.client = client

    def list_posts(self, user_id: int | None = None) -> requests.Response:
        """查询帖子列表。传入 user_id 时追加 ?userId= 过滤。"""
        params = {"userId": user_id} if user_id is not None else None
        return self.client.request("GET", "/posts", params=params)

    def get_post(self, post_id: int) -> requests.Response:
        """按主键查询单篇帖子。不存在时服务端返回 404。"""
        return self.client.request("GET", f"/posts/{post_id}")

    def create_post(self, payload: dict[str, Any]) -> requests.Response:
        """新建帖子。示例服务成功时返回 201，并在响应里回显提交字段。"""
        return self.client.request("POST", "/posts", json_body=payload)

    def replace_post(self, post_id: int, payload: dict[str, Any]) -> requests.Response:
        """整体更新。PUT 语义上应提交资源的完整字段。"""
        return self.client.request("PUT", f"/posts/{post_id}", json_body=payload)

    def update_post(self, post_id: int, payload: dict[str, Any]) -> requests.Response:
        """局部更新。PATCH 只提交需要修改的字段。"""
        return self.client.request("PATCH", f"/posts/{post_id}", json_body=payload)

    def delete_post(self, post_id: int) -> requests.Response:
        """删除帖子。示例服务返回 200 和空对象，数据本身不会被删掉。"""
        return self.client.request("DELETE", f"/posts/{post_id}")
