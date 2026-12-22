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
