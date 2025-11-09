import os
import cv2
import numpy as np

COLORMAPS = {
    "INFERNO": cv2.COLORMAP_INFERNO,
    "JET": cv2.COLORMAP_JET,
    "TURBO": cv2.COLORMAP_TURBO if hasattr(cv2, 'COLORMAP_TURBO') else cv2.COLORMAP_JET,
    "MAGMA": cv2.COLORMAP_MAGMA,
    "PLASMA": cv2.COLORMAP_PLASMA,
}

class ThermalProcessor:
    def __init__(self):
        self.t_min = float(os.getenv("T_MIN", "20"))
        self.t_max = float(os.getenv("T_MAX", "120"))
        self.threshold_c = float(os.getenv("THRESHOLD_C", "95"))
        self.colormap_name = os.getenv("COLORMAP", "INFERNO").upper()
        self.colormap = COLORMAPS.get(self.colormap_name, cv2.COLORMAP_INFERNO)
        self.latest_stats = {
            "minC": None,
            "maxC": None,
            "avgC": None,
            "hotPixels": 0,
            "hotRatio": 0.0,
            "thresholdC": self.threshold_c,
            "colormap": self.colormap_name,
        }

    def _to_pseudo_temp(self, gray):
        return self.t_min + (gray.astype(np.float32) / 255.0) * (self.t_max - self.t_min)

    def process(self, frame_bgr):
        gray = cv2.cvtColor(frame_bgr, cv2.COLOR_BGR2GRAY)
        gray = cv2.GaussianBlur(gray, (3,3), 0)
        gray = cv2.normalize(gray, None, 0, 255, cv2.NORM_MINMAX)

        tempC = self._to_pseudo_temp(gray)
        minC = float(tempC.min())
        maxC = float(tempC.max())
        avgC = float(tempC.mean())

        hot_mask = (tempC >= self.threshold_c).astype(np.uint8) * 255
        hotPixels = int(hot_mask.sum() // 255)
        hotRatio = float(hotPixels) / float(hot_mask.size)

        colored = cv2.applyColorMap(gray, self.colormap)
        contours, _ = cv2.findContours(hot_mask, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
        cv2.drawContours(colored, contours, -1, (0,0,255), 2)

        overlay = colored.copy()
        text = f"min:{minC:.1f}C  avg:{avgC:.1f}C  max:{maxC:.1f}C  hot:{hotRatio*100:.1f}%  thr:{self.threshold_c:.0f}C"
        cv2.rectangle(overlay, (8,8), (8+520, 40), (0,0,0), -1)
        cv2.addWeighted(overlay, 0.6, colored, 0.4, 0, colored)
        cv2.putText(colored, text, (16,32), cv2.FONT_HERSHEY_SIMPLEX, 0.6, (255,255,255), 2, cv2.LINE_AA)

        self.latest_stats.update({
            "minC": round(minC,1),
            "maxC": round(maxC,1),
            "avgC": round(avgC,1),
            "hotPixels": hotPixels,
            "hotRatio": round(hotRatio,4),
        })

        return colored, self.latest_stats

    def set_threshold(self, thr):
        self.threshold_c = float(thr)
        self.latest_stats["thresholdC"] = self.threshold_c

    def set_colormap(self, name):
        name = name.upper()
        if name in COLORMAPS:
            self.colormap_name = name
            self.colormap = COLORMAPS[name]
            self.latest_stats["colormap"] = name

    def set_range(self, t_min, t_max):
        self.t_min = float(t_min)
        self.t_max = float(t_max)
