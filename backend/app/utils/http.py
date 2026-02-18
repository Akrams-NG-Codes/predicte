from typing import Any, Dict, Optional
import httpx
import random
import time
from loguru import logger

USER_AGENTS = [
    "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko)",
    "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/605.1.15 (KHTML, like Gecko)",
]

async def resilient_get(url: str, headers: Optional[Dict[str, str]] = None, params: Optional[Dict[str, Any]] = None, timeout: float = 10.0, retries: int = 3) -> Dict[str, Any]:
    for attempt in range(retries):
        try:
            headers = headers or {}
            headers["User-Agent"] = random.choice(USER_AGENTS)
            await time.sleep(random.uniform(0.5, 1.5))
            async with httpx.AsyncClient(timeout=timeout) as client:
                resp = await client.get(url, headers=headers, params=params)
                resp.raise_for_status()
                return resp.json()
        except Exception as e:
            logger.warning("resilient_get attempt %s failed for %s: %s", attempt+1, url, e)
            await time.sleep(1 + attempt)
    raise Exception(f"GET failed after {retries} attempts: {url}")
