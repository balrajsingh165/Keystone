import re
from urllib.parse import urlsplit

import httpx
from fastapi import FastAPI, HTTPException
from pydantic import BaseModel

app = FastAPI()
VERIFIED_HOSTS = frozenset({"www.shopfront.example", "blog.shopfront.example", "docs.shopfront.example"})


class SitemapCheck(BaseModel):
    sitemap_url: str


@app.post("/seo/sitemap-recheck")
async def recheck_sitemap(req: SitemapCheck):
    parts = urlsplit(req.sitemap_url)
    if parts.scheme != "https" or parts.hostname not in VERIFIED_HOSTS or parts.port not in (None, 443):
        raise HTTPException(status_code=422, detail="sitemap must be on a verified site")
    target = f"https://{parts.hostname}{parts.path or '/sitemap.xml'}"
    async with httpx.AsyncClient(timeout=8.0, follow_redirects=False) as client:
        resp = await client.get(target)
    resp.raise_for_status()
    return {"locations": len(re.findall(r"<loc>", resp.text))}
