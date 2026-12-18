import os
import time
import signal
import threading
import cv2
import numpy as np
import uvicorn
from fastapi import FastAPI, File, UploadFile, Form
from fastapi.responses import Response, JSONResponse
from engine import load_model, unload_model, infer_mask

app = FastAPI(title="DustCleaner AI Server")

@app.on_event("startup")
def on_startup():
    _, provs = load_model()
    print(f"✔ BiRefNet-general готова! Провайдеры: {provs}")

@app.get("/health")
def health():
    _, provs = load_model()
    return {"status": "ok", "model": "birefnet-general", "providers": provs}

@app.post("/segment")
async def segment(file: UploadFile = File(...), max_side: int = Form(1536)):
    raw = await file.read()
    img = cv2.imdecode(np.frombuffer(raw, dtype=np.uint8), cv2.IMREAD_COLOR)
    if img is None:
        return Response(content=b"Bad image", status_code=400)
    png_bytes = infer_mask(img, max_side=max_side)
    return Response(content=png_bytes, media_type="image/png")

@app.post("/shutdown")
def shutdown():
    unload_model()
    def _exit():
        time.sleep(0.3)
        os.kill(os.getpid(), signal.SIGTERM)
    threading.Thread(target=_exit, daemon=True).start()
    return JSONResponse({"status": "stopped", "msg": "Нейросеть выгружена, сервер остановлен"})

if __name__ == "__main__":
    uvicorn.run("app:app", host="0.0.0.0", port=8199, workers=1)
