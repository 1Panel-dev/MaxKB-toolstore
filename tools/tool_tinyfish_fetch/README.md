# TinyFish 网页抓取工具

基于 [TinyFish Fetch API](https://docs.tinyfish.ai/tinyfetch) 封装的网页抓取工具，返回页面标题和正文，适合“搜索 → 抓取正文 → 生成回答”的链路。

## 一、功能说明

- 一次可抓取多个 URL（最多 10 个，用空格、换行或逗号分隔，也可传 JSON 数组；未写 `http(s)://` 时自动补 `https://`）
- 返回 Markdown（默认）或 HTML 格式的正文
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
| `urls` | string | 是 | 引用参数 | 一个或多个 URL，用空格、换行或逗号分隔，或 JSON 数组 |
| `format` | string | 否 | 引用参数 | `markdown`（默认）/ `html`，其他值按 `markdown` 处理 |
| `max_chars` | int | 否 | 自定义参数 | 每个页面正文的最大字符数，默认 8000，超出部分截断并标记 `truncated` |

## 三、工具内容（Python）

```python
import json
import re
import requests


def tinyfish_fetch(urls: str, format: str = "markdown", max_chars: int = 8000, tinyfish_api_key: str = ""):
    try:
        parts = urls
        if isinstance(urls, str) and urls.strip().startswith("["):
            try:
                parts = json.loads(urls)
            except ValueError:
                pass
        if not isinstance(parts, (list, tuple)):
            # URL 本身可能含逗号：只在空白处，或逗号后紧跟 http(s):// 时拆分；不带路径的裸域名直接按逗号拆分
            parts = [
                p
                for token in re.split(r"\s+|[,，、;；]+(?=https?://)", str(urls or ""), flags=re.I)
                for p in (re.split(r"[,，、;；]", token) if "/" not in token else [token])
            ]
        url_list = []
        for u in parts:
            u = str(u or "").strip().rstrip(",，、;；")
            if not u:
                continue
            if not u.lower().startswith(("http://", "https://")):
                u = "https://" + u
            url_list.append(u)
        if not url_list:
            return json.dumps({"success": False, "message": "urls 中没有有效的 http(s) 链接", "error": "missing_urls"}, ensure_ascii=False)
        if len(url_list) > 10:
            return json.dumps({"success": False, "message": "每次最多抓取 10 个链接", "error": "too_many_urls"}, ensure_ascii=False)
        if not tinyfish_api_key:
            return json.dumps({"success": False, "message": "tinyfish_api_key 不能为空", "error": "missing_tinyfish_api_key"}, ensure_ascii=False)
        fmt = (format or "markdown").strip().lower()
        if fmt not in ("markdown", "html"):
            fmt = "markdown"

        rep = requests.post(
            url="https://api.fetch.tinyfish.ai",
            headers={"X-API-Key": tinyfish_api_key, "X-TF-Client-Name": "maxkb", "Content-Type": "application/json"},
            json={"urls": url_list, "format": fmt},
            timeout=150,
            allow_redirects=False
        )
        # 不跟随重定向，避免把 X-API-Key 转发到其他主机
        if 300 <= rep.status_code < 400:
            raise requests.exceptions.HTTPError(f"unexpected redirect (HTTP {rep.status_code})", response=rep)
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

## 四、调用示例

在工作流中引用：`urls` 选择上游节点输出的链接，`max_chars` 填 `6000`。直接调用（Python）：

```python
r = tinyfish_fetch(urls="https://example.com, https://example.com/no-such-page", max_chars=6000, tinyfish_api_key="你的 API Key")
```

返回结构（JSON 字符串，内容为示意，每个结果只列出主要字段）：

```json
{
  "success": true,
  "message": "TinyFish 网页抓取完成",
  "results": [
    {"url": "https://example.com", "final_url": "https://example.com", "title": "Example Domain", "text": "This domain is for use in documentation examples...", "format": "markdown"}
  ],
  "errors": [
    {"url": "https://example.com/no-such-page", "error": "page_not_found", "status": 404}
  ]
}
```

正文超过 `max_chars` 时会被截断，并带有 `"truncated": true`。

## 五、相关链接

- TinyFish 文档：https://docs.tinyfish.ai
