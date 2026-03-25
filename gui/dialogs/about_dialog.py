from pathlib import Path

from PySide6.QtCore import QUrl
from PySide6.QtWidgets import (
    QDialog,
    QVBoxLayout,
    QTextBrowser
)


class AboutDialog(QDialog):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setWindowTitle("О программе")
        self.setFixedSize(500, 500)
        self._setup_ui()

    def _setup_ui(self):
        layout = QVBoxLayout()
        self.text_browser = QTextBrowser()

        current_dir = Path(__file__).parent
        project_root = current_dir.parent.parent
        html_path = project_root / "static" / "about.html"

        if html_path.exists():
            self.text_browser.setSource(QUrl.fromLocalFile(str(html_path)))
        else:
            self.text_browser.setHtml("Что-то пошло не так :(")

        layout.addWidget(self.text_browser)
        self.setLayout(layout)