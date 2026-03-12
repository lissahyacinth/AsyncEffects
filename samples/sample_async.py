"""Sample async code for testing the AsyncEffects LSP plugin.

Open this file in an editor with pylsp running and hover over the
`await` keywords and `async def` signatures to see effect annotations.
"""

import asyncio


async def fetch_data(url: str) -> str:
    """Simulates a network call — would be 'network' once we trace through."""
    await asyncio.sleep(0.1)
    return f"data from {url}"


async def save_to_disk(data: str) -> None:
    """Simulates file IO — would be 'io' once we trace through."""
    await asyncio.sleep(0.05)


async def process_pipeline(url: str) -> None:
    """Combines multiple effect sources."""
    data = await fetch_data(url)
    await save_to_disk(data)
    await asyncio.sleep(1.0)


async def concurrent_work() -> None:
    """Spawns concurrent tasks — 'concurrency' effect."""
    tasks = [
        asyncio.create_task(fetch_data("https://example.com/1")),
        asyncio.create_task(fetch_data("https://example.com/2")),
    ]
    await asyncio.gather(*tasks)


async def opaque_call(client) -> None:
    """Calls something we can't resolve statically — 'opaque' effect."""
    result = await client.do_something()
    return result


if __name__ == "__main__":
    asyncio.run(process_pipeline("https://example.com"))
