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
