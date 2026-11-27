"""帖子接口用例。

覆盖 JSONPlaceholder /posts 的查询、创建、整体更新、局部更新、删除和不存在资源。
写入接口只回显，不会改变后续 GET 的结果，所以每条用例都独立，不依赖执行顺序。

数据来自 data/posts.yaml，地址和 Token 来自配置，本文件不写死环境信息。
"""

from __future__ import annotations

from typing import Any

import allure
import pytest

from api.posts_api import PostsApi
from utils.assertions import assert_has_keys, assert_status, assert_subset


@allure.feature("帖子")
@allure.story("查询")
@pytest.mark.smoke
class TestListAndGetPost:
    """读接口。示例数据稳定，适合作为冒烟。"""

    @allure.title("查询帖子列表返回对象数组")
    @allure.severity(allure.severity_level.CRITICAL)
    def test_list_posts(self, posts_api: PostsApi, post_data: dict[str, Any]) -> None:
        response = posts_api.list_posts()

        assert_status(response, 200)
        body = response.json()
        assert isinstance(body, list) and body, "帖子列表应为非空数组"
        assert_has_keys(body[0], post_data["post_fields"])

    @allure.title("按用户过滤帖子")
    @allure.severity(allure.severity_level.NORMAL)
    def test_list_posts_by_user(self, posts_api: PostsApi, post_data: dict[str, Any]) -> None:
        user_id = post_data["filter_user_id"]
        response = posts_api.list_posts(user_id=user_id)

        assert_status(response, 200)
        body = response.json()
        assert isinstance(body, list) and body, f"userId={user_id} 应至少有一篇帖子"
        unexpected = [item.get("id") for item in body if item.get("userId") != user_id]
        assert not unexpected, f"过滤结果混入了其他用户的帖子：{unexpected}"

    @allure.title("按 ID 查询帖子详情")
    @allure.severity(allure.severity_level.CRITICAL)
    def test_get_post(self, posts_api: PostsApi, post_data: dict[str, Any]) -> None:
        post_id = post_data["existing_post_id"]
        response = posts_api.get_post(post_id)

        assert_status(response, 200)
        body = response.json()
        assert_has_keys(body, post_data["post_fields"])
        assert body["id"] == post_id


@allure.feature("帖子")
@allure.story("写入")
@pytest.mark.regression
class TestWritePost:
    """写接口。断言回显内容，不把返回 id 留给别的用例使用。"""

    @allure.title("创建帖子并回显提交内容")
    @allure.severity(allure.severity_level.CRITICAL)
    def test_create_post(self, posts_api: PostsApi, post_data: dict[str, Any]) -> None:
        payload = post_data["create"]
        response = posts_api.create_post(payload)

        assert_status(response, 201)
        body = response.json()
        assert_subset(body, payload)
        # 示例服务会分配一个 id，类型应为整数。真实接口可把 id 规则再收紧。
        assert isinstance(body.get("id"), int)

    @allure.title("整体更新帖子")
    @allure.severity(allure.severity_level.NORMAL)
    def test_replace_post(self, posts_api: PostsApi, post_data: dict[str, Any]) -> None:
        post_id = post_data["existing_post_id"]
        payload = post_data["replace"]
        response = posts_api.replace_post(post_id, payload)

        assert_status(response, 200)
        body = response.json()
        assert_subset(body, payload)

    @allure.title("局部更新帖子标题")
    @allure.severity(allure.severity_level.NORMAL)
    def test_patch_post(self, posts_api: PostsApi, post_data: dict[str, Any]) -> None:
        post_id = post_data["existing_post_id"]
        payload = post_data["patch"]
        response = posts_api.update_post(post_id, payload)

        assert_status(response, 200)
        body = response.json()
        assert_subset(body, payload)
        assert body.get("id") == post_id

    @allure.title("删除帖子返回成功")
    @allure.severity(allure.severity_level.NORMAL)
    def test_delete_post(self, posts_api: PostsApi, post_data: dict[str, Any]) -> None:
        response = posts_api.delete_post(post_data["existing_post_id"])

        assert_status(response, 200)
        # 该服务删除成功时返回 {}。真实业务可能是 204 且无响应体，接入时改这里。
        assert response.json() == {}


@allure.feature("帖子")
@allure.story("异常")
@pytest.mark.regression
class TestPostNotFound:
    """异常路径。当前只覆盖资源不存在，鉴权失败需换成会校验 Token 的服务。"""

    @allure.title("查询不存在的帖子返回 404")
    @allure.severity(allure.severity_level.NORMAL)
    def test_get_missing_post(self, posts_api: PostsApi, post_data: dict[str, Any]) -> None:
        response = posts_api.get_post(post_data["not_found_post_id"])

        assert_status(response, 404)
