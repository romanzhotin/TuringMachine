from PySide6.QtCore import Qt, QSize, Signal
from PySide6.QtWidgets import (
    QHBoxLayout,
    QLabel,
    QLineEdit,
    QPushButton,
    QVBoxLayout,
    QWidget,
    QSizePolicy
)
from core.tape import TuringTape, Direction


class Cell(QLineEdit):
    def __init__(self, idx, tape_widget):
        super().__init__(tape_widget.tape.blank)
        self.idx = idx
        self.tape_widget = tape_widget
        self.setMaxLength(1)
        self.setFixedSize(tape_widget.cell_size, tape_widget.cell_size)
        self.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.editable = True

    def set_editable(self, editable):
        self.editable = editable

    def keyPressEvent(self, event):
        if not self.editable:
            event.ignore()
            return
        key = event.text()
        if key:
            alphabet = self.tape_widget.alphabet_widget.get_alphabet()
            if key not in alphabet:
                self.tape_widget.error_message.emit(f"Символ '{key}' не входит в алфавит")
                event.ignore()
                return
            pos = self.tape_widget.tape.head - self.tape_widget.window + self.idx
            if pos == self.tape_widget.tape.head:
                self.tape_widget.tape.write(key)
            else:
                self.tape_widget.tape.set_symbol(pos, key)
        else:
            if event.key() in (Qt.Key.Key_Backspace, Qt.Key.Key_Delete):
                pos = self.tape_widget.tape.head - self.tape_widget.window + self.idx
                if pos == self.tape_widget.tape.head:
                    self.tape_widget.tape.write(self.tape_widget.tape.blank)
                else:
                    self.tape_widget.tape.set_symbol(pos, self.tape_widget.tape.blank)
                self.setText("")
            else:
                super().keyPressEvent(event)


class TapeWidget(QWidget):
    error_message = Signal(str)

    def __init__(self, tape: TuringTape, alphabet_widget, window_size: int = 10, cell_size: int = 30):
        super().__init__()
        self.tape = tape
        self.alphabet_widget = alphabet_widget
        self.window = window_size
        self.cell_size = cell_size
        self.index_labels = []
        self.cells = []
        self._editable = True
        self._setup_ui()
        w, h = self.calculate_fixed_size()
        self.setFixedSize(QSize(w, h))

    def on_tape_changed(self):
        self.update_view()

    def set_editable(self, editable: bool):
        self._editable = editable
        for cell in self.cells:
            cell.set_editable(editable)

    def _setup_ui(self):
        main_layout = QVBoxLayout(self)

        index_layout = QHBoxLayout()
        index_layout.setSpacing(0)
        for _ in range(2 * self.window + 1):
            lbl = QLabel("")
            lbl.setFixedSize(self.cell_size, self.cell_size // 2)
            lbl.setAlignment(Qt.AlignmentFlag.AlignCenter)
            lbl.setSizePolicy(QSizePolicy.Policy.Fixed, QSizePolicy.Policy.Fixed)
            index_layout.addWidget(lbl)
            self.index_labels.append(lbl)
        main_layout.addLayout(index_layout)

        tape_layout = QHBoxLayout()
        tape_layout.setSpacing(0)
        for idx in range(2 * self.window + 1):
            cell = Cell(idx, self)
            tape_layout.addWidget(cell)
            self.cells.append(cell)
        main_layout.addLayout(tape_layout)

        btn_layout = QHBoxLayout()
        btn_left1 = QPushButton("<")
        btn_left2 = QPushButton("<<")
        btn_right1 = QPushButton(">")
        btn_right2 = QPushButton(">>")
        btn_size = self.cell_size
        btn_left1.setFixedSize(btn_size, btn_size)
        btn_left2.setFixedSize(btn_size * 2, btn_size)
        btn_right1.setFixedSize(btn_size, btn_size)
        btn_right2.setFixedSize(btn_size * 2, btn_size)

        btn_left1.clicked.connect(lambda: self.move_head(Direction.LEFT, 1))
        btn_left2.clicked.connect(lambda: self.move_head(Direction.LEFT, self.window))
        btn_right1.clicked.connect(lambda: self.move_head(Direction.RIGHT, 1))
        btn_right2.clicked.connect(lambda: self.move_head(Direction.RIGHT, self.window))

        btn_layout.addWidget(btn_left2)
        btn_layout.addWidget(btn_left1)
        btn_layout.addStretch()
        btn_layout.addWidget(btn_right1)
        btn_layout.addWidget(btn_right2)
        main_layout.addLayout(btn_layout)

        self.update_view()

    def calculate_fixed_size(self):
        width = (2 * self.window + 1) * self.cell_size
        height = self.cell_size + self.cell_size // 2 + self.cell_size * 2
        return width, height

    def update_view(self):
        start = self.tape.head - self.window

        for idx, lbl in enumerate(self.index_labels):
            lbl.setText(str(start + idx))

        for idx, cell in enumerate(self.cells):
            pos = start + idx
            symbol = self.tape.tape.get(pos, self.tape.blank)
            display = "" if symbol == "_" else symbol
            cell.blockSignals(True)
            cell.setText(display)
            cell.blockSignals(False)
            if pos == self.tape.head:
                cell.setStyleSheet("border:2px solid #ff6666; background-color: #ff9999; font-size: 20px;")
            else:
                cell.setStyleSheet("border:1px solid black; font-size: 20px;")

    def move_head(self, direction, steps):
        self.tape.move(direction, steps)
        self.update_view()
