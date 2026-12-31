import asyncio
from aiohttp import web


async def ping(request):
    host = request.query["host"]
    process = await asyncio.create_subprocess_shell(
        f"ping -c 1 {host}", stdout=asyncio.subprocess.PIPE
    )
    out, _ = await process.communicate()
    return web.Response(body=out)
