from aiohttp import web

routes = web.RouteTableDef()
HELPERS = {"abs": abs, "min": min, "max": max, "round": round}


def apply_formula(formula, samples):
    results = []
    for sample in samples:
        results.append(eval(formula, dict(HELPERS), dict(sample)))
    return results


@routes.post("/metrics/derived/preview")
async def preview_derived_metric(request: web.Request) -> web.Response:
    body = await request.json()
    formula = body.get("formula", "").strip()
    if not formula or len(formula) > 300:
        raise web.HTTPBadRequest(text="formula must be 1-300 characters")
    samples = await request.app["sample_store"].latest(body.get("series"), limit=20)
    return web.json_response({"values": apply_formula(formula, samples)})
