import asyncio


async def run():
    task = asyncio.create_task(some_coro())  # cg-ok: CG-SEC-001 — tracked by TaskManager
    await asyncio.sleep(1)
