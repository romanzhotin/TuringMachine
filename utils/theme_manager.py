import platform
from pathlib import Path
from PySide6.QtWidgets import QApplication


class ThemeManager:
    @staticmethod
    def apply_theme(theme_name: str):
        app = QApplication.instance()
        if not app:
            return
        system = platform.system().lower()
        project_root = Path(__file__).resolve().parent.parent
        styles_dir = project_root / "static" / "styles" / theme_name
        if system.startswith("linux"):
            qss_path = styles_dir / "linux.qss"
        elif system.startswith("win"):
            qss_path = styles_dir / "windows.qss"
        elif system.startswith("darwin"):
            qss_path = styles_dir / "mac.qss"
        else:
            qss_path = styles_dir / "linux.qss"
        if qss_path.exists():
            app.setStyleSheet(qss_path.read_text(encoding="utf-8"))
