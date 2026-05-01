import platform
from pathlib import Path

from PySide6.QtCore import Qt, QSettings, Signal
from PySide6.QtWidgets import (
    QApplication,
    QComboBox,
    QDialog,
    QDialogButtonBox,
    QFormLayout,
    QVBoxLayout,
    QPushButton,
    QLineEdit,
)

ORG_NAME = "MyCompany"
APP_NAME = "MyEmulator"

DEFAULT_THEME = "light"
DEFAULT_BLANK = "_"


class SettingsDialog(QDialog):
    settings_saved = Signal(str, str)  # theme, blank_symbol

    def __init__(self, parent=None):
        super().__init__(parent)
        self.setWindowTitle("Настройки")
        self.setFixedSize(500, 220)
        self._setup_ui()
        self._load_settings()

    def _setup_ui(self):
        layout = QVBoxLayout(self)

        form = QFormLayout()
        self.theme_combo = QComboBox()
        self.theme_combo.addItems(["Светлая", "Тёмная"])
        form.addRow("Тема:", self.theme_combo)

        self.blank_edit = QLineEdit()
        self.blank_edit.setMaxLength(1)
        self.blank_edit.setPlaceholderText("например: _")
        form.addRow("Пустой символ ленты:", self.blank_edit)

        layout.addLayout(form)

        buttons = QDialogButtonBox()
        save_btn = QPushButton("Сохранить")
        cancel_btn = QPushButton("Отмена")
        reset_btn = QPushButton("Сбросить настройки")
        buttons.addButton(save_btn, QDialogButtonBox.ButtonRole.AcceptRole)
        buttons.addButton(cancel_btn, QDialogButtonBox.ButtonRole.RejectRole)
        buttons.addButton(reset_btn, QDialogButtonBox.ButtonRole.ResetRole)
        save_btn.clicked.connect(self.accept)
        cancel_btn.clicked.connect(self.reject)
        reset_btn.clicked.connect(self._reset_settings)
        layout.addWidget(buttons)

    def _load_settings(self):
        settings = QSettings(ORG_NAME, APP_NAME)
        theme = settings.value("theme", DEFAULT_THEME)
        blank = settings.value("blank_symbol", DEFAULT_BLANK)
        self.theme_combo.setCurrentIndex(1 if theme == "dark" else 0)
        self.blank_edit.setText(str(blank))

    def _reset_settings(self):
        settings = QSettings(ORG_NAME, APP_NAME)
        settings.clear()
        settings.sync()
        self.theme_combo.setCurrentIndex(0)
        self.blank_edit.setText(DEFAULT_BLANK)
        self._apply_theme(DEFAULT_THEME)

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
        blank = self.blank_edit.text().strip()

        if not blank:
            blank = DEFAULT_BLANK

        settings = QSettings(ORG_NAME, APP_NAME)
        settings.setValue("theme", theme_name)
        settings.setValue("blank_symbol", blank)
        settings.sync()

        self._apply_theme(theme_name)
        self.settings_saved.emit(theme_name, blank)
        super().accept()
