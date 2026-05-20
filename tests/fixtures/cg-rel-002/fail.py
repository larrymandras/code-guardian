import asyncio


async def run_command():
    proc = await asyncio.create_subprocess_exec("ffmpeg", "-i", "input.mp4")
    await proc.wait()
