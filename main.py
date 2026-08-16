import sys
import platform

from PySide6.QtCore import Qt, QSettings
from PySide6.QtWidgets import QApplication, QStyleFactory

from config import ORG_NAME, APP_NAME, DEFAULT_THEME, DEFAULT_BLANK
from utils.theme_manager import ThemeManager
from utils.scaling import ScaleManager

QApplication.setHighDpiScaleFactorRoundingPolicy(
    Qt.HighDpiScaleFactorRoundingPolicy.PassThrough
)

app = QApplication(sys.argv)

scale_mgr = ScaleManager.get()

system = platform.system().lower()
if system.startswith("win") or system.startswith("darwin"):
    app.setStyle(QStyleFactory.create("Fusion"))

settings = QSettings(ORG_NAME, APP_NAME)
theme_name = settings.value("theme", DEFAULT_THEME)
blank_symbol = settings.value("blank_symbol", DEFAULT_BLANK)

ThemeManager.apply_theme(theme_name)

from gui.main_window import MainWindow

main_window = MainWindow(blank_symbol=blank_symbol)
main_window.show()

sys.exit(app.exec())
