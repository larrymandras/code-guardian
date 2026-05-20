import asyncio


async def run_command():
    proc = await asyncio.create_subprocess_exec("ffmpeg")  # cg-ok: CG-REL-002 — monitored by watchdog
    await proc.wait()
