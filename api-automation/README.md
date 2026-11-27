# api-automation

基于 pytest 的接口自动化示例。当前被测服务是 [JSONPlaceholder](https://jsonplaceholder.typicode.com) 的 `/posts`，用来把分层、鉴权、数据和报告跑通。换成自有应用时，主要改环境地址、Token 和 `api/` 下的资源类。

## 目录

| 路径 | 职责 |
| --- | --- |
| `config/settings.py` | 读取 `APP_ENV`、`.env` 和 yaml，组装 base_url、超时、Token |
| `config/env/*.yaml` | dev / test / prod 的地址和超时。不放 Token |
| `client/http_client.py` | Session、Bearer 头、日志、Allure 附件 |
| `api/posts_api.py` | 帖子接口的路径和参数。不写断言 |
| `data/posts.yaml` | 用例入参和期望字段 |
| `utils/` | 日志、YAML 加载、断言失败信息 |
| `tests/` | 用例和夹具 |
| `reports/` | 运行后生成，不提交 |

调用关系：`tests` → `api` → `client` → 被测服务。用例不直接使用 `requests`。`pytest.ini` 里的 `pythonpath = .` 让用例能从项目根目录导入这些包。

## 准备

需要 Python 3.9+。

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
cp .env.example .env
```

编辑 `.env` 中的 `API_TOKEN`。JSONPlaceholder 不校验这个值，任意非空字符串都可以；客户端仍会发送 `Authorization: Bearer <API_TOKEN>`。

## 运行

```bash
# 默认 APP_ENV=test
pytest

# 指定环境。环境变量优先于 .env
APP_ENV=dev pytest

# 只跑冒烟，或排除不访问网络的鉴权单测
pytest -m smoke
pytest -m "not auth"
```

报告：

- `reports/pytest-report.html`：浏览器直接打开
- `reports/allure-results`：安装 [Allure Commandline](https://allurereport.org/docs/install/) 后执行 `allure serve reports/allure-results`
- `reports/logs/api.log`：请求和响应摘要，Token 已打码

## 换成自己的应用

1. 修改 `config/env/test.yaml` 的 `base_url`。
2. 在 `.env` 写入真实 Bearer Token。登录换 Token 时，在 `client` 增加登录方法，把返回的 access_token 传给 `HttpClient`。
3. 按 `api/posts_api.py` 新建资源类，在 `tests/conftest.py` 增加对应夹具。
4. 入参放进 `data/`，断言继续用 `utils/assertions.py`。

JSONPlaceholder 的 POST、PUT、PATCH、DELETE 只回显，不会落库。用例之间不能串“创建出的 id”。
