# app/main.py
from fastapi import FastAPI, File, UploadFile, HTTPException
from fastapi.responses import JSONResponse
import io
from PIL import Image
from .ocr_service import extract_table_from_pil 

app = FastAPI(title="SmartBI")

@app.post("/extract-table")
async def extract_table(file: UploadFile = File(...), lang: str = "por"):
    if not file.content_type.startswith("image/"):
        raise HTTPException(status_code=400, detail="Envie uma imagem (png/jpg).")

    content = await file.read()
    try:
        img = Image.open(io.BytesIO(content)).convert("RGB")
    except Exception as e:
        raise HTTPException(status_code=400, detail=f"Impossível abrir a imagem: {e}")

    df = extract_table_from_pil(img, lang=lang)

    if df.empty:
        return JSONResponse({"columns": [], "rows": [], "warning": "Nenhuma tabela detectada."})

    return JSONResponse({
        "columns": list(df.columns),
        "rows": df.fillna("").to_dict(orient="records")
    })
