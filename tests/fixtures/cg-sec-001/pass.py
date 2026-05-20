import asyncio


async def run():
    task = asyncio.create_task(some_coro())
    task.add_done_callback(handle_exception)
    await asyncio.sleep(1)
