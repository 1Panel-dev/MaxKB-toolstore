# SPDX-License-Identifier: GPL-3.0-only
"""MaxKB custom tool. Submit only public queries to Context.dev."""


def _citation_url(url):
    """Only accept HTTP(S) citations with a conventional DNS name. No name lookups."""
    import re
    from urllib.parse import urlsplit

    if not isinstance(url, str) or not 1 <= len(url) <= 4096 or not url.isprintable():
        return False
    if "\\" in url or any(c.isspace() for c in url) or re.search(r"%(?![\da-fA-F]{2})", url):
        return False
    try:
        parsed = urlsplit(url)
        host = parsed.hostname or ""
        if parsed.scheme not in ("http", "https") or not parsed.netloc.isascii():
            return False
        if parsed.username is not None or parsed.netloc.endswith(":") or parsed.port not in (None, 80, 443):
            return False
    except ValueError:
        return False
    labels = host.split(".")
    if len(host) > 253 or len(labels) < 2 or not labels[-1][0:1].isalpha():
        return False
    if labels[-1] in {"localhost", "local", "internal", "lan", "onion", "invalid", "test", "example"}:
        return False
    if host == "home.arpa" or host.endswith(".home.arpa"):
        return False
    return all(re.fullmatch(r"[a-z0-9](?:[a-z0-9-]{0,61}[a-z0-9])?", label) for label in labels)


def _text(value, size):
    if not isinstance(value, str):
        return ""
    return "".join(c if c.isprintable() else " " for c in value[:size]).strip()


def _normalize(payload, limit):
    if (not isinstance(payload, dict) or payload.get("error") or payload.get("success") is False
            or not isinstance(payload.get("results"), list)):
        raise RuntimeError("Invalid Context.dev response")
    items = []
    seen = set()
    for row in payload["results"]:
        if not isinstance(row, dict):
            continue
        url = row.get("url")
        if not _citation_url(url) or url in seen:
            continue
        title = _text(row.get("title"), 300)
        snippet = _text(row.get("description"), 2000) or _text(row.get("snippet"), 2000)
        highlights = row.get("highlights")
        if not snippet and isinstance(highlights, list):
            snippet = " ".join(_text(x, 2000) for x in highlights[:8]).strip()[:2000]
        seen.add(url)
        items.append({
            "url": url,
            "title": title or url[:300],
            "description": snippet,
        })
        if len(items) == limit:
            break
    return items


def contextdev_search(query: str, limit: int = 5, *, api_key: str):
    """Search public web sources from a MaxKB workflow. Never submit sensitive data."""
    import http.client
    import json
    from urllib.parse import unquote

    if not isinstance(query, str) or not 1 <= len(query) <= 500 or not query.strip() or not query.isprintable():
        raise ValueError("请输入 1 至 500 个可打印字符作为公开搜索词")
    if limit is None or limit == "":
        limit = 5
    if isinstance(limit, str) and limit in {str(n) for n in range(1, 11)}:
        limit = int(limit)
    if type(limit) is not int or not 1 <= limit <= 10:
        raise ValueError("返回条数必须是 1 至 10 的整数")
    if (not isinstance(api_key, str) or not 1 <= len(api_key) <= 4096 or api_key == "***"
            or not api_key.isascii() or not api_key.isprintable() or " " in api_key
            or api_key in query or api_key in unquote(query)):
        raise ValueError("请检查 Context.dev 启动参数和搜索词")

    body = json.dumps({"query": query.strip(), "index": {"id": "web"}, "limit": limit}).encode()
    headers = {"Content-Type": "application/json", "Authorization": "Bearer " + api_key}
    # Fixed HTTPS destination. Do not follow redirects, retry, or fall back to anonymous access.
    client = None
    try:
        client = http.client.HTTPSConnection("api.context.dev", timeout=12)
        client.request("POST", "/v1/search", body=body, headers=headers)
        response = client.getresponse()
        if response.status in (401, 403):
            raise RuntimeError("请检查 Context.dev API 密钥及权限")
        if response.status == 402:
            raise RuntimeError("请检查 Context.dev 账户余额")
        if response.status == 429:
            raise RuntimeError("Context.dev 请求过于频繁，请稍后再试")
        if response.status != 200:
            raise RuntimeError("Context.dev 搜索失败")
        raw = response.read(1_048_577)
        if len(raw) > 1_048_576:
            raise RuntimeError("Context.dev 响应超过 1 MiB")
        try:
            payload = json.loads(raw.decode("utf-8"))
        except (ValueError, RecursionError):
            raise RuntimeError("Invalid Context.dev JSON") from None
        results = _normalize(payload, limit)
        if any(api_key in value or api_key in unquote(value) for row in results for value in row.values()):
            raise RuntimeError("Invalid Context.dev response")
        return results
    except (OSError, http.client.HTTPException):
        raise RuntimeError("Context.dev 网络请求失败") from None
    finally:
        if client is not None:
            client.close()
