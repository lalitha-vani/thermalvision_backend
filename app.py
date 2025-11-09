import os
import time
from flask import Flask, Response, jsonify, request
from flask_cors import CORS
from dotenv import load_dotenv
import cv2

from camera import Camera
from processing import ThermalProcessor

load_dotenv()
app = Flask(__name__)
CORS(app)

camera = Camera()
processor = ThermalProcessor()

def mjpeg_generator():
    while True:
        frame = camera.read()
        processed, stats = processor.process(frame)
        ok, jpg = cv2.imencode('.jpg', processed, [int(cv2.IMWRITE_JPEG_QUALITY), 80])
        if not ok:
            continue
        frame_bytes = jpg.tobytes()
        yield (b'--frame\r\n'
               b'Content-Type: image/jpeg\r\n\r\n' + frame_bytes + b'\r\n')
        time.sleep(0.03)

@app.get('/api/video_feed')
def video_feed():
    return Response(mjpeg_generator(), mimetype='multipart/x-mixed-replace; boundary=frame')

@app.get('/api/stats')
def stats():
    return jsonify({ "ok": True, "ts": time.time(), "data": processor.latest_stats })

@app.post('/api/config')
def set_config():
    body = request.get_json(force=True, silent=True) or {}
    if 'thresholdC' in body:
        processor.set_threshold(body['thresholdC'])
    if 'colormap' in body:
        processor.set_colormap(body['colormap'])
    if 'tMin' in body and 'tMax' in body:
        processor.set_range(body['tMin'], body['tMax'])
    return jsonify({ "ok": True, "data": processor.latest_stats })

@app.get('/api/config')
def get_config():
    return jsonify({ "ok": True, "data": processor.latest_stats | {"tMin": processor.t_min, "tMax": processor.t_max} })

@app.get('/api/health')
def health():
    return jsonify({ "ok": True })

if __name__ == '__main__':
    port = int(os.getenv('PORT', '5001'))
    app.run(host='0.0.0.0', port=port, threaded=True)
