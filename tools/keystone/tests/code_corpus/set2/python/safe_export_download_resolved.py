from pathlib import Path

from aiohttp import web

EXPORT_ROOT = Path("/srv/exports").resolve()
routes = web.RouteTableDef()


@routes.get("/exports/{name:.+}")
async def download_export(request):
    name = request.match_info["name"]
    candidate = (EXPORT_ROOT / name).resolve()
    if not candidate.is_relative_to(EXPORT_ROOT):
        raise web.HTTPForbidden()
    if not candidate.is_file():
        raise web.HTTPNotFound()
    return web.FileResponse(candidate)
