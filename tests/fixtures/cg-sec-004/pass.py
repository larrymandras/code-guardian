response.headers["Access-Control-Allow-Origin"] = origin
app = CORSMiddleware(app, allow_origins=["https://example.com"])
CORS_ORIGIN = "https://example.com"
