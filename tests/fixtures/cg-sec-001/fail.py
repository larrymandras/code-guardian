import asyncio


async def run():
    task = asyncio.create_task(some_coro())
    await asyncio.sleep(1)
