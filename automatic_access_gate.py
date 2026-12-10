try:
    import RPi.GPIO as GPIO
except (ImportError, RuntimeError):
    from mock import GPIO
from automatic_access_gate_error import AutomaticAccessGateError


class AutomaticAccessGate:
    def __init__(self):
        GPIO.setmode(GPIO.BOARD)
        GPIO.setup(13, GPIO.IN)
        pass

    def is_person_detected(self) -> bool:
        value = GPIO.input(13)
        if value not in (GPIO.HIGH, GPIO.LOW):
            raise AutomaticAccessGateError()
        return value == GPIO.HIGH



    def set_gate_angle(self, angle: float) -> None:
        pass

    def update_gate(self) -> None:
        pass

    def close_gate_override(self) -> None:
        pass

    def cleanup(self) -> None:
        GPIO.cleanup()

