import uvicorn
import logging
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from fastapi.responses import HTMLResponse, Response
import os

from app.core.config import settings
from app.api.routes import router

# Configuration du logging
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s - %(levelname)s - %(message)s"
)

app = FastAPI(
    title=settings.APP_TITLE,
    version=settings.VERSION
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"]
)

# Inclusion des routes
app.include_router(router)

# Health Check
@app.get("/health")
@app.get("/")
async def health_check():
    return {"status": "ok", "version": settings.VERSION}

# Servir l'interface statique si elle existe
if os.path.exists(settings.STATIC_DIR):
    app.mount("/static", StaticFiles(directory=settings.STATIC_DIR), name="static")

    @app.get("/index.html", response_class=HTMLResponse)
    async def read_root():
        index_path = os.path.join(settings.STATIC_DIR, "index.html")
        if os.path.exists(index_path):
            with open(index_path, "r", encoding="utf-8") as f:
                return HTMLResponse(content=f.read(), status_code=200)
        return HTMLResponse(content="<h1>Index non trouvé</h1>", status_code=404)

@app.get('/favicon.ico', include_in_schema=False)
async def favicon():
    return Response(status_code=204)

if __name__ == "__main__":
    uvicorn.run("app.main:app", host=settings.HOST, port=settings.PORT, reload=True)
