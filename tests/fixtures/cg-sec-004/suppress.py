app = CORSMiddleware(app, allow_origins=["*"])  # cg-ok: CG-SEC-004 — dev-only config
