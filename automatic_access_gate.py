import math
import time

try:
    import RPi.GPIO as GPIO
except (ImportError, RuntimeError):
    from mock import GPIO
from automatic_access_gate_error import AutomaticAccessGateError


class AutomaticAccessGate:
    def __init__(self):
        GPIO.setmode(GPIO.BOARD)

        GPIO.setup(13, GPIO.IN)
        GPIO.setup(12, GPIO.OUT)

        self.servo = GPIO.PWM(12, 50)
        self.servo.start(5.0)

        self.gate_angle = 0.0
        self.gate_open = False

        GPIO.setup(16, GPIO.IN, pull_up_down=GPIO.PUD_DOWN)

    def is_person_detected(self) -> bool:
        value = GPIO.input(13)
        if value not in (GPIO.HIGH, GPIO.LOW):
            raise AutomaticAccessGateError()
        return value == GPIO.HIGH

    def set_gate_angle(self, angle: float) -> None:
        if (
                isinstance(angle, bool)
                or not isinstance(angle, (int, float))
                or not math.isfinite(angle)
                or angle < 0.0
                or angle > 180.0
        ):
            raise AutomaticAccessGateError()

        if hasattr(self, "gate_angle") and self.gate_angle == float(angle):
            return

        duty_cycle = 5.0 + (angle / 180.0) * 5.0

        self.servo.ChangeDutyCycle(duty_cycle)

        time.sleep(0.3)

        self.gate_angle = float(angle)
        self.gate_open = angle > 0.0

    def update_gate(self) -> None:
        detected = self.is_person_detected()

        if detected:
            if self.gate_angle != 90.0:
                self.set_gate_angle(90.0)
        else:
            if self.gate_angle != 0.0:
                self.set_gate_angle(0.0)

    def close_gate_override(self) -> None:
        button = GPIO.input(16)

        if button == GPIO.HIGH:
            self.set_gate_angle(0.0)

    def cleanup(self) -> None:
        self.servo.stop()
        GPIO.cleanup()

