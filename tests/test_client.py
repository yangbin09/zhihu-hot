import httpx
import pytest
import respx

from zhihu_hot.client import (
    MOBILE_URL,
    WEB_URL,
    ZhihuApiError,
    ZhihuAuthError,
    ZhihuRateLimitError,
    ZhihuClient,
)

from .conftest import SAMPLE_API_RESPONSE


@pytest.fixture
def client():
    c = ZhihuClient(limit=10)
    yield c
    # close is async, handled in tests


@pytest.mark.asyncio
async def test_fetch_success():
    with respx.mock:
        respx.get(MOBILE_URL).mock(
            return_value=httpx.Response(200, json=SAMPLE_API_RESPONSE)
        )
        client = ZhihuClient(limit=10)
        result = await client.fetch_hot_list()
        assert "data" in result
        await client.close()


@pytest.mark.asyncio
async def test_fallback_to_web_api():
    with respx.mock:
        respx.get(MOBILE_URL).mock(
            return_value=httpx.Response(403, json={"error": {"code": 403}})
        )
        respx.get(WEB_URL).mock(
            return_value=httpx.Response(200, json=SAMPLE_API_RESPONSE)
        )
        client = ZhihuClient(limit=10, max_retries=1)
        result = await client.fetch_hot_list()
        assert "data" in result
        await client.close()


@pytest.mark.asyncio
async def test_rate_limit_error():
    with respx.mock:
        respx.get(MOBILE_URL).mock(return_value=httpx.Response(429))
        respx.get(WEB_URL).mock(return_value=httpx.Response(429))
        client = ZhihuClient(limit=10, max_retries=1)
        with pytest.raises(ZhihuRateLimitError):
            await client.fetch_hot_list()
        await client.close()


@pytest.mark.asyncio
async def test_auth_error():
    with respx.mock:
        respx.get(MOBILE_URL).mock(return_value=httpx.Response(403))
        respx.get(WEB_URL).mock(return_value=httpx.Response(403))
        client = ZhihuClient(limit=10, max_retries=1)
        with pytest.raises(ZhihuAuthError):
            await client.fetch_hot_list()
        await client.close()
