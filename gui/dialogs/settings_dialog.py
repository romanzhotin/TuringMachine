import platform
from pathlib import Path

from PySide6.QtCore import QSettings
from PySide6.QtWidgets import (
    QApplication,
    QComboBox,
    QDialog,
    QDialogButtonBox,
    QFormLayout,
    QVBoxLayout,
    QPushButton,
)

ORG_NAME = "MyCompany"
APP_NAME = "MyEmulator"


class SettingsDialog(QDialog):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setWindowTitle("Настройки")
        self.setFixedSize(400, 180)
        self._setup_ui()
        self._load_settings()

    def _setup_ui(self):
        layout = QVBoxLayout(self)

        form = QFormLayout()
        self.theme_combo = QComboBox()
        self.theme_combo.addItems(["Светлая", "Тёмная"])
        form.addRow("Тема:", self.theme_combo)

        layout.addLayout(form)

        buttons = QDialogButtonBox()

        save_btn = QPushButton("Сохранить")
        cancel_btn = QPushButton("Отмена")

        buttons.addButton(save_btn, QDialogButtonBox.ButtonRole.AcceptRole)
        buttons.addButton(cancel_btn, QDialogButtonBox.ButtonRole.RejectRole)

        save_btn.clicked.connect(self.accept)
        cancel_btn.clicked.connect(self.reject)

        layout.addWidget(buttons)

    def _load_settings(self):
        settings = QSettings(ORG_NAME, APP_NAME)
        theme = settings.value("theme", "light")
        self.theme_combo.setCurrentIndex(1 if theme == "dark" else 0)

    @staticmethod
    def _apply_theme(theme_name: str):
        app = QApplication.instance()
        if not isinstance(app, QApplication):
            return

        system = platform.system().lower()
        project_root = Path(__file__).resolve().parents[2]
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

    def accept(self):
        theme_name = "dark" if self.theme_combo.currentText() == "Тёмная" else "light"

        settings = QSettings(ORG_NAME, APP_NAME)
        settings.setValue("theme", theme_name)
        settings.sync()

        self._apply_theme(theme_name)

        super().accept()