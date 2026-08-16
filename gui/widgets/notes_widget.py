from PySide6.QtWidgets import (
    QWidget,
    QVBoxLayout,
    QLabel,
    QTextEdit
)
from PySide6.QtCore import Qt


class NotesWidget(QWidget):
    def __init__(self, parent=None, font_size: int = 16):
        super().__init__(parent)
        self.font_size = font_size
        self._setup_ui()

    def _setup_ui(self):
        layout = QVBoxLayout()
        layout.setAlignment(Qt.AlignmentFlag.AlignTop)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(5)

        task_label = QLabel("Условие задачи:")
        self.task_edit = QTextEdit()

        comments_label = QLabel("Комментарии:")
        self.comments_edit = QTextEdit()

        font = task_label.font()
        font.setPointSize(self.font_size)
        task_label.setFont(font)
        comments_label.setFont(font)
        self.task_edit.setFont(font)
        self.comments_edit.setFont(font)

        layout.addWidget(task_label)
        layout.addWidget(self.task_edit)
        layout.addWidget(comments_label)
        layout.addWidget(self.comments_edit)

        self.setLayout(layout)
