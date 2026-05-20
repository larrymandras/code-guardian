slug = "test-product"
result = client.execute(query=f"slug=eq.{slug}")  # cg-ok: CG-SEC-002 — validated upstream
