# TinyFish 搜索工具

基于 [TinyFish Search API](https://docs.tinyfish.ai/tinysearch) 封装的联网搜索工具，返回 JSON 格式的搜索结果，适合在工作流中继续处理。

## 一、功能说明

- 使用 TinyFish Search API 执行联网搜索
- 返回标题、站点名、链接、摘要和日期（如有）
- 支持按国家（`location`，如 `US`、`CN`）和语言（`language`，如 `en`、`zh`）筛选
- 支持限制返回数量

## 二、参数说明

### 2.1 启动参数

| 参数 | 组件类型 | 必填 | 说明 |
| :--- | :--- | :--- | :--- |
| `tinyfish_api_key` | 密码框 | 是 | TinyFish API Key，在 https://agent.tinyfish.ai/api-keys 获取 |

### 2.2 输入参数

| 参数名 | 数据类型 | 必填 | 来源 | 说明 |
| :--- | :--- | :--- | :--- | :--- |
| `query` | string | 是 | 引用参数 | 搜索关键词 |
| `location` | string | 否 | 引用参数 | 国家代码，如 `US` |
| `language` | string | 否 | 引用参数 | 语言代码，如 `en` |
| `max_results` | int | 否 | 自定义参数 | 最多返回的结果数，默认 5，最多 10 |

## 三、工具内容（Python）

```python
import json
import requests


def tinyfish_search(query: str, location: str = "", language: str = "", max_results: int = 5, tinyfish_api_key: str = ""):
    try:
        if not query:
            return json.dumps({"success": False, "message": "query 不能为空", "error": "missing_query"}, ensure_ascii=False)
        if not tinyfish_api_key:
            return json.dumps({"success": False, "message": "tinyfish_api_key 不能为空", "error": "missing_tinyfish_api_key"}, ensure_ascii=False)

        params = {"query": query}
        if location:
            params["location"] = location
        if language:
            params["language"] = language

        rep = requests.get(
            url="https://api.search.tinyfish.ai",
            headers={"X-API-Key": tinyfish_api_key, "X-TF-Client-Name": "maxkb"},
            params=params,
            timeout=30,
            allow_redirects=False
        )
        # 不跟随重定向，避免把 X-API-Key 转发到其他主机
        if 300 <= rep.status_code < 400:
            raise requests.exceptions.HTTPError(f"unexpected redirect (HTTP {rep.status_code})", response=rep)
        rep.raise_for_status()
        data = rep.json()
        results = data.get("results") or []
        try:
            limit = int(max_results)
        except (TypeError, ValueError):
            limit = 5
        if limit > 0:
            results = results[:limit]
        items = [
            {"title": r.get("title"), "site_name": r.get("site_name"), "url": r.get("url"), "snippet": r.get("snippet"), "date": r.get("date")}
            for r in results
        ]
        return json.dumps({"success": True, "message": "TinyFish 搜索成功", "query": query, "results": items}, ensure_ascii=False)
    except requests.exceptions.HTTPError as e:
        detail = None
        try:
            detail = e.response.json()
        except Exception:
            detail = e.response.text if e.response is not None else str(e)
        return json.dumps({
            "success": False,
            "message": "TinyFish 搜索失败",
            "error": str(e),
            "status_code": e.response.status_code if e.response is not None else None,
            "details": detail
        }, ensure_ascii=False)
    except requests.exceptions.RequestException as e:
        return json.dumps({"success": False, "message": "TinyFish 搜索请求失败", "error": str(e)}, ensure_ascii=False)
    except Exception as e:
        return json.dumps({"success": False, "message": "处理 TinyFish 搜索响应时发生错误", "error": str(e)}, ensure_ascii=False)
```

## 四、调用示例

在工作流中引用：`query` 选择「开始」节点的用户问题，`max_results` 填 `3`。直接调用（Python）：

```python
r = tinyfish_search(query="MaxKB 是什么", location="CN", language="zh", max_results=3, tinyfish_api_key="你的 API Key")
```

返回结构（JSON 字符串，内容为示意）：

```json
{
  "success": true,
  "message": "TinyFish 搜索成功",
  "query": "MaxKB 是什么",
  "results": [
    {"title": "页面标题", "site_name": "example.com", "url": "https://example.com/page", "snippet": "摘要", "date": null}
  ]
}
```

## 五、相关链接

- TinyFish 文档：https://docs.tinyfish.ai
