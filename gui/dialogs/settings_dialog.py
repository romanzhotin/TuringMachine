from PySide6.QtCore import QSettings, Signal
from PySide6.QtWidgets import (
    QComboBox,
    QDialog,
    QDialogButtonBox,
    QFormLayout,
    QVBoxLayout,
    QPushButton,
    QLineEdit,
    QSpinBox,
)
from utils.theme_manager import ThemeManager
from config import ORG_NAME, APP_NAME, DEFAULT_THEME, DEFAULT_BLANK, DEFAULT_MAX_STEPS


class SettingsDialog(QDialog):
    settings_saved = Signal(str, str)  # theme, blank_symbol

    def __init__(self, parent=None):
        super().__init__(parent)
        self.setWindowTitle("Настройки")
        self.setFixedSize(500, 280)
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

        self.max_steps_spin = QSpinBox()
        self.max_steps_spin.setRange(100, 1000000)
        self.max_steps_spin.setSingleStep(500)
        form.addRow("Макс. число шагов:", self.max_steps_spin)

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
        max_steps = int(settings.value("max_steps", DEFAULT_MAX_STEPS))
        self.theme_combo.setCurrentIndex(1 if theme == "dark" else 0)
        self.blank_edit.setText(str(blank))
        self.max_steps_spin.setValue(max_steps)

    def _reset_settings(self):
        settings = QSettings(ORG_NAME, APP_NAME)
        settings.clear()
        settings.sync()
        self.theme_combo.setCurrentIndex(0)
        self.blank_edit.setText(DEFAULT_BLANK)
        self.max_steps_spin.setValue(DEFAULT_MAX_STEPS)
        ThemeManager.apply_theme(DEFAULT_THEME)

    def accept(self):
        theme_name = "dark" if self.theme_combo.currentText() == "Тёмная" else "light"
        blank = self.blank_edit.text().strip()
        if not blank:
            blank = DEFAULT_BLANK
        max_steps = self.max_steps_spin.value()

        settings = QSettings(ORG_NAME, APP_NAME)
        settings.setValue("theme", theme_name)
        settings.setValue("blank_symbol", blank)
        settings.setValue("max_steps", max_steps)
        settings.sync()

        ThemeManager.apply_theme(theme_name)
        self.settings_saved.emit(theme_name, blank)
        super().accept()
