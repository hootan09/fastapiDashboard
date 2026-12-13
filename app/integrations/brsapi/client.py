
import httpx
import asyncio
import time

from app.config import settings

# rate limiter for api call
class RateLimiter:

    def __init__(self, interval: float = 0.3):
        self.interval = interval
        self.lock = asyncio.Lock()
        self.last_request = 0.0

    async def wait(self):
        async with self.lock:

            now = time.monotonic()

            elapsed = now - self.last_request

            remaining = self.interval - elapsed

            if remaining > 0:
                await asyncio.sleep(remaining)

            self.last_request = time.monotonic()


# Exceptions

class BrsApiError(Exception):
    pass


class BrsApiConnectionError(BrsApiError):
    pass


class BrsApiResponseError(BrsApiError):
    pass


# API Client

class BrsApiClient:

    def __init__(self):

        self.base_url = settings.BRS_API_BASE_URL

        self.limiter = RateLimiter(
            interval=settings.BRS_REQUEST_INTERVAL
        )

        self.client = httpx.AsyncClient(
            timeout=settings.BRS_TIMEOUT,

            headers={
                "User-Agent": (
                    "Mozilla/5.0 (Windows NT 6.1; Win64; x64) "
                    "AppleWebKit/537.36 (KHTML, like Gecko) "
                    "Chrome/131.0.0.0 Safari/537.36 OPR/106.0.0.0"
                ),
                "Accept": "application/json, text/plain, */*",
            },
        )

    async def get_all_symbols(self) -> list[dict]:

        url = f"{self.base_url}/Tsetmc/AllSymbols.php"

        await self.limiter.wait()

        try:

            response = await self.client.get(
                url,
                params={
                    "key": settings.BRS_API_KEY,
                },
            )

            response.raise_for_status()

            data = response.json()

            if not isinstance(data, list):
                raise BrsApiResponseError(
                    "Expected a JSON array from BrsApi."
                )

            return data

        except httpx.HTTPStatusError as exc:

            raise BrsApiResponseError(
                f"BrsApi returned HTTP {exc.response.status_code}"
            ) from exc

        except httpx.RequestError as exc:

            raise BrsApiConnectionError(
                "Could not connect to BrsApi."
            ) from exc

        except ValueError as exc:

            raise BrsApiResponseError(
                "Could not parse BrsApi JSON response."
            ) from exc

    async def close(self):

        await self.client.aclose()
