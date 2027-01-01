"""Check the previous client payload and current withdrawal protocol."""
import os
import secrets
import httpx

base = os.environ["SITE"].rstrip("/")
pages = "https://ishank2301.github.io"
with httpx.Client(base_url=base, timeout=50) as c:
    assert c.get("/api/health").json()["database"] == "connected"
    assert c.get("/api/unknown").status_code == 404
    msg = dict(name="Smoke test", email=secrets.token_hex(8)+"@example.invalid", message="Synthetic test")
    assert c.post("/api/contact", json=msg, headers={"Origin":"https://denied.invalid"}).status_code == 403
    for origin in (pages,):
        h = {"Origin":origin}
        pre = c.options("/api/contact", headers={**h, "Access-Control-Request-Method":"POST",
                                                "Access-Control-Request-Headers":"content-type"})
        assert pre.headers.get("access-control-allow-origin") == origin
        res = c.post("/api/contact", json=msg, headers=h)
        res.raise_for_status()
        token = res.json()["receipt"]
        try:
            assert len(token) == 43
        finally:
            assert c.post("/api/withdraw", json={"receipt":token}, headers=h).json()["removed"]
