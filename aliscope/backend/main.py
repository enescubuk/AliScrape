import asyncio

from fastapi import FastAPI, File, HTTPException, UploadFile
from fastapi.middleware.cors import CORSMiddleware

from csv_parser import parse_csv
from currency import get_cny_to_try
from job_manager import create_job, get_job, set_error
from scraper import run_scraper

app = FastAPI(title="AliScope API")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173", "http://localhost:3000"],
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.get("/health")
def health():
    return {"status": "ok"}


@app.post("/api/scan")
async def scan(file: UploadFile = File(...)):
    """CSV yükle → arka planda Alibaba taraması başlat → job_id döner."""
    content = await file.read()
    if not content:
        raise HTTPException(status_code=400, detail="Dosya boş")

    try:
        products = parse_csv(content)
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))

    if not products:
        raise HTTPException(status_code=400, detail="CSV'de ürün bulunamadı")

    # Döviz kurunu önceden çek
    rate = await get_cny_to_try()

    job_id = create_job(products)
    job = get_job(job_id)

    # Arka planda çalıştır
    async def _run():
        try:
            await run_scraper(products, rate, job)
        except Exception as e:
            set_error(job_id, str(e))

    asyncio.create_task(_run())

    return {"job_id": job_id, "total": len(products), "rate": rate}


@app.get("/api/progress/{job_id}")
def progress(job_id: str):
    """Tarama ilerlemesini döner."""
    job = get_job(job_id)
    if not job:
        raise HTTPException(status_code=404, detail="Job bulunamadı")
    return {
        "status": job["status"],
        "total": job["total"],
        "processed": job["processed"],
        "error": job["error"],
    }


@app.get("/api/results/{job_id}")
def results(job_id: str):
    """Tamamlanan tarama sonuçlarını döner."""
    job = get_job(job_id)
    if not job:
        raise HTTPException(status_code=404, detail="Job bulunamadı")
    if job["status"] == "running":
        raise HTTPException(status_code=202, detail="Tarama devam ediyor")
    return {
        "status": job["status"],
        "results": job["results"],
        "total": job["total"],
        "error": job["error"],
    }


if __name__ == "__main__":
    import uvicorn
    uvicorn.run("main:app", host="0.0.0.0", port=8000, reload=False)
