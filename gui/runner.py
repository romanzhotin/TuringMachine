from PySide6.QtCore import QObject, QTimer, Signal


class MachineRunner(QObject):
    step_completed = Signal()
    halted = Signal(str)
    error_occurred = Signal(str)

    def __init__(self, machine, delay_ms=400):
        super().__init__()
        self.machine = machine
        self.delay_ms = delay_ms
        self._timer = QTimer()
        self._timer.timeout.connect(self._execute_step)

    def start(self):
        if self.machine and not self.machine.is_halted:
            self._timer.start(self.delay_ms)

    def stop(self):
        self._timer.stop()

    def set_delay(self, delay_ms):
        self.delay_ms = delay_ms
        if self._timer.isActive():
            self._timer.setInterval(delay_ms)

    def _execute_step(self):
        if not self.machine or self.machine.is_halted:
            self.stop()
            return
        ok = self.machine.step()
        self.step_completed.emit()
        if not ok or self.machine.is_halted:
            self.stop()
            if self.machine.error_occurred:
                self.error_occurred.emit(self.machine.error_message)
            else:
                self.halted.emit("Выполнение завершено")
