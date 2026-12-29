from pathlib import Path

from fastapi import FastAPI, HTTPException
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles
from app.routes.medications import router as medications_router
from app.routes import pregnancy
from app.routes import consultations
from app.routes import profile
from app.routes import nutrition

BASE_DIR = Path(__file__).resolve().parent.parent
FRONTEND_DIR = BASE_DIR / "frontend"

app = FastAPI(
    title="MOM-U API",
    description=(
        "Medication information retrieval for pregnancy "
        "using hybrid information retrieval and OCR."
    ),
    version="1.0.0",
)

app.mount(
    "/css",
    StaticFiles(directory=FRONTEND_DIR / "css"),
    name="css",
)

app.mount(
    "/js",
    StaticFiles(directory=FRONTEND_DIR / "js"),
    name="js",
)

app.mount(
    "/assets",
    StaticFiles(directory=FRONTEND_DIR / "assets"),
    name="assets",
)


@app.get("/", include_in_schema=False)
async def root():
    return FileResponse(FRONTEND_DIR / "index.html")


@app.get("/health")
async def health_check():
    return {
        "status": "healthy",
        "application": "MOM-U",
    }


@app.get("/{page_name}.html", include_in_schema=False)
async def frontend_pages(page_name: str):
    allowed_pages = {
        "index",
        "dashboard",
        "medication",
        "medical",
        "consultation",
        "pregnancy",
        "personalization",
        "nutrition",
        "settings",
    }

    if page_name not in allowed_pages:
        raise HTTPException(status_code=404, detail="Page not found")

    page_path = FRONTEND_DIR / f"{page_name}.html"

    if not page_path.is_file():
        raise HTTPException(status_code=404, detail="Page not found")

    return FileResponse(page_path)



app.include_router(medications_router)
app.include_router(pregnancy.router)
app.include_router(consultations.router)
app.include_router(profile.router)
app.include_router(nutrition.router)