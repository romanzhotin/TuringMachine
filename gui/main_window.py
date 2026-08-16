import json
from pathlib import Path

from PySide6.QtCore import Slot, Qt, QSettings
from PySide6.QtWidgets import (
    QMainWindow,
    QVBoxLayout,
    QHBoxLayout,
    QWidget,
    QLineEdit,
    QPushButton,
    QMessageBox,
    QFileDialog,
    QSplitter
)

from core.machine import TuringMachine
from core.tape import TuringTape
from gui.dialogs.about_dialog import AboutDialog
from gui.dialogs.error_dialog import ErrorDialog
from gui.dialogs.help_dialog import HelpDialog
from gui.dialogs.settings_dialog import SettingsDialog
from gui.menu.menu import MainAppMenuBar
from gui.widgets.alphabet_widget import AlphabetWidget
from gui.widgets.notes_widget import NotesWidget
from gui.widgets.tape_widget import TapeWidget
from gui.widgets.transition_table_widget import TransitionsTableWidget
from gui.runner import MachineRunner
from config import (
    DEFAULT_MAX_STEPS, ORG_NAME, APP_NAME, DEFAULT_BLANK, DEFAULT_THEME,
    BASE_CELL_SIZE, BASE_TAPE_WINDOW, BASE_ALPHABET_WIDTH,
    BASE_WINDOW_WIDTH, BASE_WINDOW_HEIGHT, BASE_FONT_SIZE
)
from utils.scaling import ScaleManager


class MainWindow(QMainWindow):
    def __init__(self, blank_symbol: str = "_"):
        super().__init__()
        self.blank_symbol = blank_symbol
        self._machine = None
        self._runner = None
        self._current_file = None
        self._modified = False
        self._speed_delay = 400
        self._max_steps = DEFAULT_MAX_STEPS

        self.scale_mgr = ScaleManager.get()
        self.cell_size = self.scale_mgr.scale(BASE_CELL_SIZE)
        self.window_size = BASE_TAPE_WINDOW
        self.alphabet_width = self.scale_mgr.scale(BASE_ALPHABET_WIDTH)
        self.window_width = self.scale_mgr.scale(BASE_WINDOW_WIDTH)
        self.window_height = self.scale_mgr.scale(BASE_WINDOW_HEIGHT)
        self.font_size = self.scale_mgr.scale(BASE_FONT_SIZE)

        self._setup_ui()
        self._connect_menu_signals()
        self._update_window_title()
        self._load_initial_settings()

    def _setup_ui(self):
        font = self.font()
        font.setPointSize(self.font_size)
        self.setFont(font)

        self.menu_bar = MainAppMenuBar(self)
        self.setMenuBar(self.menu_bar)
        self.statusBar().showMessage("Готов")

        tape = TuringTape("", blank_symbol=self.blank_symbol)

        self.alphabet_widget = AlphabetWidget(
            width=self.alphabet_width,
            blank_symbol=self.blank_symbol,
            font_size=self.font_size
        )

        self.tape_widget = TapeWidget(
            tape=tape,
            alphabet_widget=self.alphabet_widget,
            window_size=self.window_size,
            cell_size=self.cell_size
        )

        self.transitions_table = TransitionsTableWidget(
            self.alphabet_widget,
            font_size=self.font_size
        )
        self.notes_widget = NotesWidget(font_size=self.font_size)

        left_panel = QWidget()
        left_layout = QVBoxLayout(left_panel)
        left_layout.setContentsMargins(0, 0, 0, 0)

        self.tape_input = QLineEdit()
        self.tape_input.setPlaceholderText("Введите начальную строку ленты (например: 0101)")
        self.tape_input.returnPressed.connect(self._load_tape)

        btn_load = QPushButton("Загрузить на ленту")
        btn_load.clicked.connect(self._load_tape)

        btn_clear = QPushButton("Очистить ленту")
        btn_clear.clicked.connect(self._clear_tape)

        tape_control_layout = QHBoxLayout()
        tape_control_layout.addWidget(self.tape_input)
        tape_control_layout.addWidget(btn_load)
        tape_control_layout.addWidget(btn_clear)

        left_layout.addLayout(tape_control_layout)
        left_layout.addWidget(self.tape_widget)
        left_layout.addWidget(self.alphabet_widget)
        left_layout.addWidget(self.transitions_table)
        left_layout.setAlignment(Qt.AlignmentFlag.AlignTop | Qt.AlignmentFlag.AlignLeft)

        splitter = QSplitter(Qt.Orientation.Horizontal)
        splitter.addWidget(left_panel)
        splitter.addWidget(self.notes_widget)
        splitter.setStretchFactor(0, 3)
        splitter.setStretchFactor(1, 1)

        self.setCentralWidget(splitter)

        self.tape_widget.error_message.connect(self.statusBar().showMessage)
        self.alphabet_widget.text_processed.connect(self._on_alphabet_updated)
        self.menu_bar.speed_changed.connect(self._update_speed)
        self.transitions_table.state_added.connect(lambda s: self._mark_modified())
        self.transitions_table.state_removed.connect(lambda s: self._mark_modified())
        self.alphabet_widget.input_field.textChanged.connect(self._mark_modified)
        self.tape_input.textChanged.connect(self._mark_modified)
        self.notes_widget.task_edit.textChanged.connect(self._mark_modified)
        self.notes_widget.comments_edit.textChanged.connect(self._mark_modified)
        self.tape_widget.tape.add_observer(self)
        self.tape_widget.tape.add_observer(self.tape_widget)

        self.resize(self.window_width, self.window_height)

    def on_tape_changed(self):
        self._mark_modified()

    def _connect_menu_signals(self):
        self.menu_bar.new_requested.connect(self.new_file)
        self.menu_bar.open_requested.connect(self.open_file)
        self.menu_bar.save_requested.connect(self.save_file)
        self.menu_bar.save_as_requested.connect(self.save_as_file)
        self.menu_bar.exit_requested.connect(self.close)

        self.menu_bar.run_requested.connect(self.run_program)
        self.menu_bar.stop_requested.connect(self.stop_program)
        self.menu_bar.step_requested.connect(self.single_step)

        self.menu_bar.options_dialog_requested.connect(self.show_options_dialog)

        self.menu_bar.help_requested.connect(self.help_show)
        self.menu_bar.about_dialog_requested.connect(self.show_about_dialog)

    def _update_window_title(self):
        if self._current_file:
            name = Path(self._current_file).name
        else:
            name = "<Новый файл>"
        modified = " *" if self._modified else ""
        self.setWindowTitle(f"Машина Тьюринга — {name}{modified}")

    def _mark_modified(self):
        if not self._modified:
            self._modified = True
            self._update_window_title()

    def _clear_modified(self):
        self._modified = False
        self._update_window_title()

    def _apply_blank_symbol(self, new_blank: str):
        self.blank_symbol = new_blank
        self.tape_widget.tape.set_blank(new_blank)
        self.alphabet_widget.set_blank_symbol(new_blank)
        self.tape_widget.update_view()

    def _load_initial_settings(self):
        settings = QSettings(ORG_NAME, APP_NAME)
        blank = settings.value("blank_symbol", DEFAULT_BLANK)
        self._apply_blank_symbol(blank)
        self._max_steps = int(settings.value("max_steps", DEFAULT_MAX_STEPS))

    def _on_alphabet_updated(self, text):
        self.transitions_table.update_alphabet()
        self._mark_modified()

    def _set_ui_enabled(self, enabled: bool):
        self.centralWidget().setEnabled(enabled)
        self.menu_bar.setEnabled(True)

    @Slot()
    def new_file(self):
        if self._confirm_discard_changes() == QMessageBox.Cancel:
            return

        self._stop_runner()
        self._current_file = None
        self.alphabet_widget.input_field.clear()
        self.alphabet_widget.text_processed.emit("")
        self.tape_widget.tape.reset("")
        self.tape_widget.update_view()
        self.tape_input.clear()
        self.transitions_table.dynamic_states = []
        self.transitions_table.base_states = ["Q0"]
        self.transitions_table.update_alphabet()
        self.notes_widget.task_edit.clear()
        self.notes_widget.comments_edit.clear()
        self._machine = None
        self._clear_modified()
        self.statusBar().showMessage("Новый файл создан")

    @Slot()
    def open_file(self):
        if self._confirm_discard_changes() == QMessageBox.Cancel:
            return

        file_path, _ = QFileDialog.getOpenFileName(
            self, "Открыть файл", "", "JSON Files (*.json)"
        )
        if not file_path:
            return

        try:
            with open(file_path, "r", encoding="utf-8") as f:
                data = json.load(f)
        except Exception as e:
            ErrorDialog(f"Ошибка чтения файла: {str(e)}", self).show()
            return

        if not isinstance(data, dict) or not {"alphabet", "tape", "transitions", "notes"}.issubset(data.keys()):
            ErrorDialog("Некорректный формат файла", self).show()
            return

        alphabet = data["alphabet"]
        if not isinstance(alphabet, list) or not all(isinstance(ch, str) for ch in alphabet):
            ErrorDialog("Алфавит должен быть списком строк", self).show()
            return

        if not self._validate_transitions(data["transitions"]):
            return

        self._stop_runner()
        self.alphabet_widget.input_field.setText("".join(alphabet))
        self.alphabet_widget.text_processed.emit("".join(alphabet))

        tape_str = data["tape"]
        if not isinstance(tape_str, str):
            ErrorDialog("Лента должна быть строкой", self).show()
            return
        self.tape_input.setText(tape_str)
        self.tape_widget.tape.reset(tape_str)
        self.tape_widget.update_view()

        transitions = data["transitions"]
        self.transitions_table.dynamic_states = []
        self.transitions_table.base_states = ["Q0"]
        self.transitions_table.update_alphabet()

        for state, rules in transitions.items():
            if not isinstance(rules, dict):
                continue
            if state not in (self.transitions_table.base_states + self.transitions_table.dynamic_states):
                self.transitions_table.dynamic_states.append(state)
                self.transitions_table.update_alphabet()

            for symbol, rule in rules.items():
                new_symbol = rule["new_symbol"]
                direction = rule["direction"]
                next_state = rule["next_state"]

                dir_char = {"LEFT": "<", "RIGHT": ">", "STAY": "!"}.get(direction, "!")
                suffix = next_state[1:] if next_state.startswith("Q") else next_state
                if next_state == "Qa":
                    suffix = "a"
                cell_text = f"{new_symbol}{dir_char}{suffix}"

                all_states = self.transitions_table.base_states + self.transitions_table.dynamic_states
                try:
                    col = all_states.index(state)
                except ValueError:
                    continue

                row = None
                for i in range(self.transitions_table.table.rowCount()):
                    if self.transitions_table.table.verticalHeaderItem(i).text() == symbol:
                        row = i
                        break
                if row is None:
                    continue

                editor = self.transitions_table.table.cellWidget(row, col)
                if editor:
                    editor.setText(cell_text)

        notes = data["notes"]
        if isinstance(notes, dict):
            self.notes_widget.task_edit.setPlainText(notes.get("task", ""))
            self.notes_widget.comments_edit.setPlainText(notes.get("comments", ""))

        self._current_file = file_path
        self._clear_modified()
        self.statusBar().showMessage(f"Файл загружен: {file_path}")

    def _validate_transitions(self, transitions):
        if not isinstance(transitions, dict):
            ErrorDialog("Секция transitions должна быть словарём", self).show()
            return False
        valid_dirs = {"LEFT", "RIGHT", "STAY"}
        for state, rules in transitions.items():
            if not isinstance(rules, dict):
                ErrorDialog(f"Состояние '{state}': ожидался словарь правил", self).show()
                return False
            for symbol, rule in rules.items():
                if not isinstance(symbol, str):
                    ErrorDialog(f"Состояние '{state}': символ должен быть строкой", self).show()
                    return False
                if not isinstance(rule, dict):
                    ErrorDialog(f"Переход ({state}, {symbol}): ожидался словарь", self).show()
                    return False
                for key in ("new_symbol", "direction", "next_state"):
                    if key not in rule:
                        ErrorDialog(f"Переход ({state}, {symbol}): отсутствует ключ '{key}'", self).show()
                        return False
                if not isinstance(rule["new_symbol"], str):
                    ErrorDialog(f"Переход ({state}, {symbol}): new_symbol должен быть строкой", self).show()
                    return False
                if rule["direction"] not in valid_dirs:
                    ErrorDialog(f"Переход ({state}, {symbol}): неверное направление '{rule['direction']}'", self).show()
                    return False
                if not isinstance(rule["next_state"], str):
                    ErrorDialog(f"Переход ({state}, {symbol}): next_state должен быть строкой", self).show()
                    return False
        return True

    @Slot()
    def save_file(self):
        if not self._current_file:
            return self.save_as_file()

        data = self._gather_project_data()
        try:
            with open(self._current_file, "w", encoding="utf-8") as f:
                json.dump(data, f, ensure_ascii=False, indent=4)
            self._clear_modified()
            self.statusBar().showMessage(f"Сохранено: {self._current_file}")
        except Exception as e:
            ErrorDialog(f"Ошибка сохранения: {str(e)}", self).show()
            return False
        return True

    @Slot()
    def save_as_file(self):
        file_path, _ = QFileDialog.getSaveFileName(
            self, "Сохранить как", "", "JSON Files (*.json)"
        )
        if not file_path:
            return False
        if not file_path.lower().endswith(".json"):
            file_path += ".json"
        self._current_file = file_path
        return self.save_file()

    def _gather_project_data(self):
        alphabet = self.alphabet_widget.get_alphabet()
        tape_str = str(self.tape_widget.tape)

        transitions_raw = self.transitions_table.get_transitions()
        transitions = {}
        for (state, symbol), (new_symbol, direction_enum, next_state) in transitions_raw.items():
            direction = (
                "LEFT" if direction_enum.name == "LEFT"
                else "RIGHT" if direction_enum.name == "RIGHT"
                else "STAY"
            )
            transitions.setdefault(state, {})[symbol] = {
                "new_symbol": new_symbol,
                "direction": direction,
                "next_state": next_state
            }

        notes = {
            "task": self.notes_widget.task_edit.toPlainText(),
            "comments": self.notes_widget.comments_edit.toPlainText()
        }

        return {
            "alphabet": alphabet,
            "tape": tape_str,
            "transitions": transitions,
            "notes": notes
        }

    def closeEvent(self, event):
        if self._confirm_discard_changes() == QMessageBox.Cancel:
            event.ignore()
            return
        event.accept()

    def _confirm_discard_changes(self) -> int:
        if not self._modified:
            return QMessageBox.No

        msg = QMessageBox(self)
        msg.setWindowTitle("Сохранить изменения?")
        msg.setText("Текущий проект был изменён. Сохранить?")
        msg.setIcon(QMessageBox.NoIcon)

        btn_yes = msg.addButton("Да", QMessageBox.YesRole)
        btn_no = msg.addButton("Нет", QMessageBox.NoRole)
        btn_cancel = msg.addButton("Отмена", QMessageBox.RejectRole)
        msg.setDefaultButton(btn_yes)

        msg.exec()

        clicked = msg.clickedButton()
        if clicked == btn_yes:
            if self.save_file():
                return QMessageBox.Yes
            else:
                return QMessageBox.Cancel
        elif clicked == btn_no:
            return QMessageBox.No
        else:
            return QMessageBox.Cancel

    @Slot()
    def run_program(self, *, increase_max_steps: bool = False):
        try:
            self._stop_runner()
            alphabet = self.alphabet_widget.get_alphabet()
            if len(alphabet) <= 1 and self.blank_symbol in alphabet:
                ErrorDialog("Алфавит не задан. Введите хотя бы один символ.", self).show()
                return

            transitions = self.transitions_table.get_transitions()
            if not transitions:
                ErrorDialog("Нет переходов в таблице!", self).show()
                return

            for (state, symbol), (new_symbol, direction, target_state) in transitions.items():
                if symbol not in alphabet or new_symbol not in alphabet:
                    ErrorDialog(f"Символ '{symbol}' или '{new_symbol}' не входит в алфавит!", self).show()
                    return

            if increase_max_steps:
                self._max_steps *= 2

            self._machine = TuringMachine(
                initial_state="Q0",
                final_states={"Qa"},
                transition_table=transitions,
                tape=self.tape_widget.tape,
                alphabet=set(alphabet),
                max_steps=self._max_steps
            )

            self._runner = MachineRunner(self._machine, self._speed_delay)
            self._runner.step_completed.connect(self._on_step_completed)
            self._runner.halted.connect(self._on_halted)
            self._runner.error_occurred.connect(self._on_runner_error)
            self._set_ui_enabled(False)
            self.tape_widget.set_editable(False)
            self._runner.start()
            self.statusBar().showMessage("Выполнение запущено")
        except Exception as e:
            ErrorDialog(f"Критическая ошибка: {str(e)}", self).show()

    @Slot()
    def single_step(self):
        if not self._runner or not self._machine:
            self.run_program()
            if not self._runner:
                return
            self._runner.stop()
        else:
            self._runner.stop()

        if self._machine.is_halted:
            self._on_halted("Выполнение завершено")
            return

        current_state = self._machine.get_current_state()
        current_symbol = self.tape_widget.tape.read()
        self.transitions_table.highlight(current_state, current_symbol)

        ok = self._machine.step()
        self.tape_widget.update_view()
        if not ok or self._machine.is_halted:
            self._stop_runner()
            if self._machine.error_occurred:
                self._handle_error(self._machine.error_message)
            else:
                self.statusBar().showMessage("Выполнение завершено")
            self._set_ui_enabled(True)
            self.tape_widget.set_editable(True)
        else:
            self.statusBar().showMessage(f"Состояние: {self._machine.get_current_state()}")

    @Slot()
    def stop_program(self):
        self._stop_runner()
        self.statusBar().showMessage("Выполнение остановлено")
        self._set_ui_enabled(True)
        self.tape_widget.set_editable(True)

    def _stop_runner(self):
        if self._runner:
            self._runner.stop()
            self._runner.deleteLater()
            self._runner = None

    @Slot()
    def _on_step_completed(self):
        self.tape_widget.update_view()
        self.statusBar().showMessage(f"Состояние: {self._machine.get_current_state()}")
        current_state = self._machine.get_current_state()
        current_symbol = self.tape_widget.tape.read()
        self.transitions_table.highlight(current_state, current_symbol)

    @Slot(str)
    def _on_halted(self, message):
        self._stop_runner()
        self._set_ui_enabled(True)
        self.tape_widget.set_editable(True)
        self.statusBar().showMessage(message)
        self.transitions_table.highlight(None, None)

    @Slot(str)
    def _on_runner_error(self, message):
        self._stop_runner()
        self._set_ui_enabled(True)
        self.tape_widget.set_editable(True)
        self._handle_error(message)

    def _handle_error(self, message):
        if message.startswith("Превышено максимальное число шагов"):
            reply = QMessageBox.question(
                self,
                "Шаги исчерпаны",
                f"{message}\n\nХотите продолжить выполнение (лимит шагов будет удвоен)?",
                QMessageBox.Yes | QMessageBox.No,
                QMessageBox.No
            )
            if reply == QMessageBox.Yes:
                self.run_program(increase_max_steps=True)
                return
        ErrorDialog(message, self).show()
        self.transitions_table.highlight(None, None)

    @Slot(int)
    def _update_speed(self, delay):
        self._speed_delay = delay
        if self._runner:
            self._runner.set_delay(delay)

    @Slot()
    def _load_tape(self):
        s = self.tape_input.text()
        if not s:
            self.statusBar().showMessage("Строка ленты пуста")
            return

        current_alphabet = set(self.alphabet_widget.get_alphabet())
        tape_symbols = set(s)
        missing = tape_symbols - current_alphabet
        if missing:
            msg = QMessageBox(self)
            msg.setWindowTitle("Недопустимые символы")
            msg.setText(f"Символы {', '.join(missing)} отсутствуют в алфавите.\nДобавить их?")
            btn_yes = msg.addButton("Да", QMessageBox.YesRole)
            msg.addButton("Нет", QMessageBox.NoRole)
            msg.setDefaultButton(btn_yes)
            msg.exec()
            if msg.clickedButton() == btn_yes:
                existing_text = self.alphabet_widget.input_field.text().replace(" ", "")
                new_text = existing_text + "".join(sorted(missing))
                self.alphabet_widget.input_field.setText(new_text)
                self.alphabet_widget.text_processed.emit(new_text)
            else:
                self.statusBar().showMessage("Загрузка ленты отменена")
                return

        self.tape_widget.tape.reset(s)
        self.tape_widget.update_view()
        self.statusBar().showMessage(f"Лента загружена: '{s}'")
        self._mark_modified()

    @Slot()
    def _clear_tape(self):
        self._stop_runner()
        self.tape_widget.tape.reset("")
        self.tape_widget.update_view()
        self.tape_input.clear()
        self.statusBar().showMessage("Лента очищена")
        self._mark_modified()

    @Slot()
    def show_options_dialog(self):
        dialog = SettingsDialog(self)
        dialog.settings_saved.connect(self._on_settings_saved)
        dialog.exec()

    @Slot(str, str)
    def _on_settings_saved(self, theme_name: str, blank: str):
        self._apply_blank_symbol(blank)
        settings = QSettings(ORG_NAME, APP_NAME)
        self._max_steps = int(settings.value("max_steps", DEFAULT_MAX_STEPS))

    @Slot()
    def help_show(self):
        dialog = HelpDialog(self)
        dialog.show()

    @Slot()
    def show_about_dialog(self):
        dialog = AboutDialog(self)
        dialog.show()
