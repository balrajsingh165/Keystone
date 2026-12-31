import ast

from aiohttp import web

routes = web.RouteTableDef()


@routes.put(r"/alerts/{alert_id:\d+}/bounds")
async def update_alert_bounds(request: web.Request) -> web.Response:
    alert_id = int(request.match_info["alert_id"])
    raw = request.query.get("bounds", "(0, 100)")
    if len(raw) > 64:
        raise web.HTTPBadRequest(text="bounds too long")
    try:
        bounds = ast.literal_eval(raw)
    except (ValueError, SyntaxError):
        raise web.HTTPBadRequest(text="bounds must be a pair of numbers")
    if not (isinstance(bounds, tuple) and len(bounds) == 2 and all(type(b) in (int, float) for b in bounds)):
        raise web.HTTPBadRequest(text="bounds must be a pair of numbers")
    low, high = sorted(bounds)
    await request.app["alert_store"].set_bounds(alert_id, low, high)
    return web.json_response({"id": alert_id, "low": low, "high": high})
