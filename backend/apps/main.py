# ...existing code...
from fastapi import FastAPI
from fastapi.responses import StreamingResponse, HTMLResponse
from fastapi import FastAPI, HTTPException
from fastapi.responses import StreamingResponse, HTMLResponse, FileResponse
from ultralytics import YOLO
from pathlib import Path
import cv2
import numpy as np
import logging

app = FastAPI()

# load later in startup to avoid import-time failures
model = None

# Your phone's IP camera stream
CAMERA_URL = "http://192.168.18.232:8080/video"

@app.on_event("startup")
def load_model():
    global model
    try:
        model = YOLO("C:\\Users\\Hussnain35\\Documents\\GitHub\\vigilHawk_be\\backend\\models\\best.pt")
        logging.info("YOLO model loaded")
    except Exception as e:
        logging.exception("Failed to load YOLO model on startup")
        raise

def generate_frames():
    if model is None:
        raise RuntimeError("Model not loaded")
    cap = cv2.VideoCapture(CAMERA_URL)

    while True:
        success, frame = cap.read()
        if not success:
            break

        # Run YOLO
        results = model(frame, verbose=False)
        annotated_frame = results[0].plot()  # draws boxes

        # Encode frame as JPEG
        ret, buffer = cv2.imencode('.jpg', annotated_frame)
        frame_bytes = buffer.tobytes()

        # Return stream
        yield (b"--frame\r\n"
               b"Content-Type: image/jpeg\r\n\r\n" + frame_bytes + b"\r\n")

    cap.release()


@app.get("/video_feed")
def video_feed():
    return StreamingResponse(generate_frames(),
                             media_type="multipart/x-mixed-replace; boundary=frame")

@app.get("/", response_class=HTMLResponse)
def home():
    index_path = Path(__file__).resolve().parent / "index.html"  # backend/apps/index.html
    if not index_path.exists():
        logging.error("index.html not found at %s", index_path)
        raise HTTPException(status_code=404, detail="index.html not found")
    return FileResponse(index_path, media_type="text/html")
# ...existing code...