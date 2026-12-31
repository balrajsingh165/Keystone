import re

import httpx
from fastapi import FastAPI
from pydantic import BaseModel

app = FastAPI()


class SitemapCheck(BaseModel):
    sitemap_url: str
    site_id: int


class SitemapAuditor:
    def __init__(self, client: httpx.AsyncClient):
        self._client = client

    async def count_locations(self, location: str) -> dict:
        resp = await self._client.get(location, follow_redirects=True)
        resp.raise_for_status()
        return {"locations": len(re.findall(r"<loc>", resp.text)), "preview": resp.text[:500]}


@app.post("/seo/sitemap-check")
async def check_sitemap(req: SitemapCheck):
    async with httpx.AsyncClient(timeout=8.0) as client:
        auditor = SitemapAuditor(client)
        report = await auditor.count_locations(req.sitemap_url)
    return {"site_id": req.site_id, **report}
