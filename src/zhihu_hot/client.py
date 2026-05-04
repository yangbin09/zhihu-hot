import asyncio
import time

import httpx


class ZhihuApiError(Exception):
    pass


class ZhihuRateLimitError(ZhihuApiError):
    pass


class ZhihuAuthError(ZhihuApiError):
    pass


MOBILE_URL = "https://api.zhihu.com/topstory/hot-lists/total"
WEB_URL = "https://www.zhihu.com/api/v3/feed/topstory/hot-lists/total"

MOBILE_HEADERS = {
    "User-Agent": (
        "osee2unifiedRelease/4318 osee2unifiedReleaseVersion/7.7.0 "
        "Mozilla/5.0 (iPhone; CPU iPhone OS 14_4_2 like Mac OS X) "
        "AppleWebKit/605.1.15 (KHTML, like Gecko) Mobile/15E148"
    ),
    "Host": "api.zhihu.com",
}

WEB_HEADERS = {
    "User-Agent": (
        "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) "
        "AppleWebKit/537.36 (KHTML, like Gecko) Chrome/125.0.0.0 Safari/537.36"
    ),
    "Referer": "https://www.zhihu.com/hot",
    "Host": "www.zhihu.com",
}

MIN_REQUEST_INTERVAL = 2.0


class ZhihuClient:
    def __init__(
        self,
        limit: int = 50,
        timeout: float = 10.0,
        max_retries: int = 3,
    ):
        self.limit = limit
        self.max_retries = max_retries
        self._last_request_time = 0.0
        self._client = httpx.AsyncClient(
            timeout=timeout,
            follow_redirects=True,
            verify=False,
        )

    async def fetch_hot_list(self) -> dict:
        try:
            return await self._try_mobile()
        except ZhihuApiError:
            return await self._try_web()

    async def _try_mobile(self) -> dict:
        params = {"limit": str(self.limit), "reverse_order": "0"}
        resp = await self._request_with_retry(MOBILE_URL, MOBILE_HEADERS, params)
        return resp.json()

    async def _try_web(self) -> dict:
        params = {"limit": str(self.limit), "desktop": "true"}
        resp = await self._request_with_retry(WEB_URL, WEB_HEADERS, params)
        return resp.json()

    async def _request_with_retry(
        self,
        url: str,
        headers: dict,
        params: dict | None = None,
    ) -> httpx.Response:
        await self._rate_limit()

        last_exc: Exception | None = None
        for attempt in range(self.max_retries):
            try:
                resp = await self._client.get(url, headers=headers, params=params)

                if resp.status_code == 429:
                    wait = (2**attempt) * 2
                    await asyncio.sleep(wait)
                    continue

                if resp.status_code in (401, 403):
                    raise ZhihuAuthError(
                        f"访问被拒绝 (HTTP {resp.status_code})，可能需要更新请求头"
                    )

                resp.raise_for_status()
                return resp

            except (httpx.ConnectTimeout, httpx.ReadTimeout) as e:
                last_exc = e
                wait = 2**attempt
                await asyncio.sleep(wait)

            except httpx.ConnectError as e:
                last_exc = e
                if attempt == 0:
                    await asyncio.sleep(1)
                    continue
                raise ZhihuApiError("网络连接失败") from e

        raise ZhihuRateLimitError(
            f"请求失败，已重试 {self.max_retries} 次"
        ) from last_exc

    async def _rate_limit(self):
        now = time.monotonic()
        elapsed = now - self._last_request_time
        if elapsed < MIN_REQUEST_INTERVAL:
            await asyncio.sleep(MIN_REQUEST_INTERVAL - elapsed)
        self._last_request_time = time.monotonic()

    async def close(self):
        await self._client.aclose()
