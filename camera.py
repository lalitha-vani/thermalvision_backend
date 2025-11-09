import os, cv2, numpy as np

class Camera:
    def __init__(self):
        self.mock = os.getenv("MOCK_MODE", "0") == "1"
        if self.mock:
            src = os.getenv("VIDEO_PATH", "")
            if src and os.path.exists(src):
                cap = cv2.VideoCapture(src)
                self.cap = cap if cap.isOpened() else None
            else:
                self.cap = None
        else:
            index = int(os.getenv("CAMERA_INDEX", "0"))
            self.cap = cv2.VideoCapture(index)
            if not self.cap.isOpened():
                raise RuntimeError(f"Cannot open camera index {index}")
            w = os.getenv("FRAME_WIDTH"); h = os.getenv("FRAME_HEIGHT")
            if w: self.cap.set(cv2.CAP_PROP_FRAME_WIDTH, int(w))
            if h: self.cap.set(cv2.CAP_PROP_FRAME_HEIGHT, int(h))
        self._tick = 0

    def _synthetic_frame(self, w=640, h=480):
        self._tick += 1
        x = np.linspace(0, 1, w, dtype=np.float32)
        y = np.linspace(0, 1, h, dtype=np.float32)
        xv, yv = np.meshgrid(x, y)
        cx = 0.3 + 0.2*np.sin(self._tick/30)
        cy = 0.5 + 0.2*np.cos(self._tick/45)
        heat = np.exp(-((xv-cx)**2 + (yv-cy)**2)/0.02)
        heat2 = 0.6*np.exp(-((xv-0.7)**2 + (yv-0.3)**2)/0.01)
        img = (255*(0.2 + 0.8*(heat + heat2))).clip(0,255).astype('uint8')
        return cv2.cvtColor(img, cv2.COLOR_GRAY2BGR)

    def read(self):
        if self.cap is None and self.mock:
            return self._synthetic_frame()
        ok, frame = self.cap.read()
        if not ok:
            if self.mock:
                # loop video or fallback to synthetic
                if self.cap is not None:
                    self.cap.set(cv2.CAP_PROP_POS_FRAMES, 0)
                    ok, frame = self.cap.read()
                    if ok:
                        return frame
                return self._synthetic_frame()
            raise RuntimeError("Failed to read frame from camera")
        return frame

    def release(self):
        try:
            if self.cap is not None:
                self.cap.release()
        except Exception:
            pass
