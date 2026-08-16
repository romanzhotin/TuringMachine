from PySide6.QtCore import Signal
from PySide6.QtWidgets import QWidget, QVBoxLayout, QLabel, QLineEdit


class AlphabetWidget(QWidget):
    text_processed = Signal(str)

    def __init__(self, width: int = 1050, blank_symbol: str = "_", font_size: int = 16):
        super().__init__()
        self.width = width
        self.blank_symbol = blank_symbol
        self.font_size = font_size
        self._setup_ui()
        self._connect_signals()

    def _setup_ui(self):
        layout = QVBoxLayout()

        self.label = QLabel('Алфавит')
        self.input_field = QLineEdit()
        self.input_field.setPlaceholderText('Пример: 01abc')

        font = self.label.font()
        font.setPointSize(self.font_size)
        self.label.setFont(font)
        self.input_field.setFont(font)

        self.setFixedSize(self.width, 80)

        layout.addWidget(self.label)
        layout.addWidget(self.input_field)
        self.setLayout(layout)

    def _connect_signals(self):
        self.input_field.editingFinished.connect(self._process_input)

    def _process_input(self):
        text = sorted(list(set(self.input_field.text().replace(' ', ''))))
        res = ''.join(text)
        self.input_field.blockSignals(True)
        self.input_field.setText(res)
        self.input_field.blockSignals(False)
        self.text_processed.emit(res)

    def set_blank_symbol(self, symbol: str):
        self.blank_symbol = symbol
        self._process_input()

    def get_alphabet(self):
        letters = sorted(list(set(self.input_field.text().replace(' ', ''))))
        if self.blank_symbol not in letters:
            letters.append(self.blank_symbol)
        return letters
