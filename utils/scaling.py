from PySide6.QtWidgets import QApplication
from config import BASE_SCREEN_WIDTH, BASE_SCREEN_HEIGHT


class ScaleManager:
    _instance = None
    _scale = 1.0

    def __new__(cls):
        if cls._instance is None:
            cls._instance = super().__new__(cls)
            cls._instance._calculate_scale()
        return cls._instance

    def _calculate_scale(self):
        screen = QApplication.primaryScreen()
        if screen:
            size = screen.size()
            sw, sh = size.width(), size.height()
            scale_w = sw / BASE_SCREEN_WIDTH
            scale_h = sh / BASE_SCREEN_HEIGHT
            self._scale = min(scale_w, scale_h)
            if self._scale < 0.6:
                self._scale = 0.6
            elif self._scale > 2.0:
                self._scale = 2.0
        else:
            self._scale = 1.0

    def scale(self, value: int) -> int:
        return int(round(value * self._scale))

    def scale_float(self, value: float) -> float:
        return value * self._scale

    @staticmethod
    def get():
        return ScaleManager()
