response.headers["Access-Control-Allow-Origin"] = "*"
app = CORSMiddleware(app, allow_origins=["*"])
CORS_ORIGIN = "*"
