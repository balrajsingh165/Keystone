import aiohttp
from aiohttp import web

routes = web.RouteTableDef()


def build_probe_url(host, port):
    return "http://%s:%s/healthz" % (host, port)


@routes.get("/admin/probe")
async def probe(request):
    host = request.query.get("host", "localhost")
    port = request.query.get("port", "8080")
    target = build_probe_url(host, port)
    timeout = aiohttp.ClientTimeout(total=5)
    async with aiohttp.ClientSession(timeout=timeout) as session:
        async with session.get(target) as resp:
            status = resp.status
            body = await resp.text()
    return web.json_response({"status": status, "body": body[:500]})
