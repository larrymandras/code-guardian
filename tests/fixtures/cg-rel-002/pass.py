import asyncio


async def run_command():
    proc = await asyncio.wait_for(
        asyncio.create_subprocess_exec("ffmpeg", "-i", "input.mp4"),
        timeout=60
    )
