# TinyFish 网页抓取工具

基于 [TinyFish Fetch API](https://docs.tinyfish.ai/tinyfetch) 封装的网页抓取工具，返回页面标题和正文，适合“搜索 → 抓取正文 → 生成回答”的链路。

## 一、功能说明

- 一次可抓取多个 URL（最多 10 个，用空格或换行分隔；未写 `http(s)://` 时自动补 `https://`）
- 返回 Markdown（默认）、HTML 或 JSON 格式的正文
- 需要时在浏览器中渲染 JavaScript 页面
- 单个 URL 抓取失败时在 `errors` 中返回原因，不影响其他 URL

## 二、参数说明

### 2.1 启动参数

| 参数 | 组件类型 | 必填 | 说明 |
| :--- | :--- | :--- | :--- |
| `tinyfish_api_key` | 密码框 | 是 | TinyFish API Key，在 https://agent.tinyfish.ai/api-keys 获取 |

### 2.2 输入参数

| 参数名 | 数据类型 | 必填 | 来源 | 说明 |
| :--- | :--- | :--- | :--- | :--- |
| `urls` | string | 是 | 引用参数 | 一个或多个 URL |
| `format` | string | 否 | 引用参数 | `markdown`（默认）/ `html` / `json`，其他值按 `markdown` 处理 |
| `max_chars` | int | 否 | 自定义参数 | 每个页面正文的最大字符数，默认 8000，超出部分截断并标记 `truncated` |

## 三、工具内容（Python）

```python
import json
import requests


def tinyfish_fetch(urls: str, format: str = "markdown", max_chars: int = 8000, tinyfish_api_key: str = ""):
    try:
        url_list = []
        for u in str(urls or "").split():
            u = u.strip().rstrip(",")
            if not u:
                continue
            if not u.startswith(("http://", "https://")):
                u = "https://" + u
            url_list.append(u)
        if not url_list:
            return json.dumps({"success": False, "message": "urls 中没有有效的 http(s) 链接", "error": "missing_urls"}, ensure_ascii=False)
        if len(url_list) > 10:
            return json.dumps({"success": False, "message": "每次最多抓取 10 个链接", "error": "too_many_urls"}, ensure_ascii=False)
        if not tinyfish_api_key:
            return json.dumps({"success": False, "message": "tinyfish_api_key 不能为空", "error": "missing_tinyfish_api_key"}, ensure_ascii=False)
        fmt = (format or "markdown").strip().lower()
        if fmt not in ("markdown", "html", "json"):
            fmt = "markdown"

        rep = requests.post(
            url="https://api.fetch.tinyfish.ai",
            headers={"X-API-Key": tinyfish_api_key, "X-TF-Client-Name": "maxkb", "Content-Type": "application/json"},
            json={"urls": url_list, "format": fmt},
            timeout=150
        )
        rep.raise_for_status()
        data = rep.json()
        try:
            limit = int(max_chars)
        except (TypeError, ValueError):
            limit = 8000
        results = data.get("results") or []
        for r in results:
            if limit > 0 and isinstance(r.get("text"), str) and len(r["text"]) > limit:
                r["text"] = r["text"][:limit]
                r["truncated"] = True
        return json.dumps({
            "success": True,
            "message": "TinyFish 网页抓取完成",
            "results": results,
            "errors": data.get("errors") or []
        }, ensure_ascii=False)
    except requests.exceptions.HTTPError as e:
        detail = None
        try:
            detail = e.response.json()
        except Exception:
            detail = e.response.text if e.response is not None else str(e)
        return json.dumps({
            "success": False,
            "message": "TinyFish 网页抓取失败",
            "error": str(e),
            "status_code": e.response.status_code if e.response is not None else None,
            "details": detail
        }, ensure_ascii=False)
    except requests.exceptions.RequestException as e:
        return json.dumps({"success": False, "message": "TinyFish 网页抓取请求失败", "error": str(e)}, ensure_ascii=False)
    except Exception as e:
        return json.dumps({"success": False, "message": "处理 TinyFish 抓取响应时发生错误", "error": str(e)}, ensure_ascii=False)
```

## 四、相关链接

- TinyFish 文档：https://docs.tinyfish.ai
