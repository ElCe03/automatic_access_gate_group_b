# AutomaticAccessGate

*AutomaticAccessGate* is an automated access gate controller built on a Raspberry Pi that detects approaching people or vehicles, positions a motorized gate barrier, and allows an operator to force-close the gate via a manual override pushbutton.

The system includes the following sensors and actuators:

- A **Passive Infrared (PIR) motion sensor** (HC-SR501), used to detect approaching people or vehicles.
- A **servo motor** (SG90), used to open and close the access gate barrier.
- A **pushbutton** (B3F-1020), used by the operator to manually force-close the gate.

All components are connected to the Raspberry Pi through GPIO pins configured in **BOARD mode** (`GPIO.setmode(GPIO.BOARD)`).

## Hardware Architecture & Wiring (`GPIO.BOARD`)

| Component | Signal / Pin | RPi Physical Pin (`GPIO.BOARD`) | BCM Equivalent | Direction / Mode | Wiring & Electrical Notes |
| :--- | :--- | :---: | :---: | :---: | :--- |
| **PIR Sensor (HC-SR501)** | `OUT` | **Pin 13** | GPIO 27 | `GPIO.IN` | Powered from `5V` (Pin 2), GND to Pin 6; native `3.3V` output (`GPIO.HIGH` = motion) |
| **Gate Servo (SG90)** | `PWM` | **Pin 12** | GPIO 18 | `GPIO.OUT` (PWM 50 Hz) | Powered from `5V` (Pin 4), GND to Pin 14; `0.0°` = Closed (`5.0%`), `180.0°` = `10.0%` |
| **Override Pushbutton** | `SIG` | **Pin 16** | GPIO 23 | `GPIO.IN` | Active-HIGH (`True` = Pressed, `False` = Not pressed; use `10 kΩ` pull-down) |

## Instructions for You

You are asked to implement the *AutomaticAccessGate* system and its `main.py` execution loop so that it runs correctly on the Raspberry Pi (and with `mock/GPIO.py` when running on your PC).

### Rules for Everyone

- You **CAN** collaborate with the members of your assigned team, but you **CANNOT** interact with other teams.
- You **CAN** use Large Language Models (LLMs) and online documentation/resources to support your design, wiring, and implementation.
- You **CANNOT** change the signatures of the provided methods, move the provided methods to other classes, or change the names of the provided classes.
- The *AutomaticAccessGate* requirements are divided into **5 FUNCTIONAL BLOCKS**, which serve as a to-do list. Address them **one at a time, following the order in which they are provided.**
- Each time you complete a **Functional Block**, **COMMIT** your changes.
- Whenever a Functional Block requires you to handle an error situation, raise an `AutomaticAccessGateError` exception. Do **NOT** add error checks that are not required.

## Project Structure

```
automatic_access_gate/
├── mock/
│   ├── __init__.py                   # Marks mock as a Python package
│   └── GPIO.py                       # Mock of the RPi.GPIO library (for PC development)
├── automatic_access_gate_error.py    # AutomaticAccessGateError exception
├── automatic_access_gate.py          # AutomaticAccessGate class (to be implemented)
├── main.py                           # Live execution loop on Raspberry Pi (to be implemented)
└── README.md
```

## Functional Blocks

### Functional Block #1 – Detect Approaching Person

**Signature:** `AutomaticAccessGate.is_person_detected(self) -> bool`

**What to implement:**

- Read the PIR motion sensor and return `True` if motion is detected, `False` if idle.
- Raise an `AutomaticAccessGateError` if the GPIO reading is invalid.

**How to implement:**

1. Define class constant `PIR_PIN = 13`.
2. In `AutomaticAccessGate.__init__(self)`:
   - Call `GPIO.setmode(GPIO.BOARD)` and `GPIO.setwarnings(False)`.
   - Configure `PIR_PIN` as `GPIO.IN`.
3. In `is_person_detected(self)`:
   - Read `val = GPIO.input(self.PIR_PIN)`.
   - If `val not in (GPIO.LOW, GPIO.HIGH)`, raise an `AutomaticAccessGateError`.
   - Return `val == GPIO.HIGH`.

> **Reminder:** Once you complete Functional Block #1, **COMMIT** your changes before moving on to Functional Block #2.

---

### Functional Block #2 – Control the Gate Servo Angle

**Signature:** `AutomaticAccessGate.set_gate_angle(self, angle: float) -> None`

**What to implement:**

- Validate that `angle` is a finite `int` or `float` (and not a `bool`) within `[0.0, 180.0]` degrees; otherwise raise an `AutomaticAccessGateError`.
- Position the SG90 servo motor to `angle` degrees, update `self.gate_angle = float(angle)`, and set `self.gate_open = (float(angle) > 0.0)`.

**How to implement:**

1. Define class constant `SERVO_PIN = 12`.
2. In `__init__(self)`:
   - Configure `SERVO_PIN` as `GPIO.OUT`.
   - Create `self.gate_servo = GPIO.PWM(self.SERVO_PIN, 50)` (`50` Hz PWM).
   - Start PWM at `5.0%` duty cycle (`self.gate_servo.start(5.0)`).
   - Initialize `self.gate_angle = 0.0` and `self.gate_open = False`.
3. In `set_gate_angle(self, angle: float)`:
   - Validate `not isinstance(angle, bool) and isinstance(angle, (int, float)) and math.isfinite(angle)` and `0.0 <= angle <= 180.0`.
   - Compute the duty cycle using:
     ```
     duty_cycle = 5.0 + (float(angle) / 180.0) * 5.0
     ```
   - Call `self.gate_servo.ChangeDutyCycle(duty_cycle)`.
   - Set `self.gate_angle = float(angle)` and `self.gate_open = (self.gate_angle > 0.0)`.

> **Reminder:** Once you complete Functional Block #2, **COMMIT** your changes before moving on to Functional Block #3.

---

### Functional Block #3 – Automatically Update the Gate

**Signature:** `AutomaticAccessGate.update_gate(self) -> None`

**What to implement:**

- Call `self.is_person_detected()`. If it raises an `AutomaticAccessGateError`, let it propagate without modifying the gate.
- Open the gate to `90.0` degrees if a person is detected, otherwise close it to `0.0` degrees.

**How to implement:**

1. In `update_gate(self)`:
   - Call `if self.is_person_detected(): self.set_gate_angle(90.0)`
   - `else: self.set_gate_angle(0.0)`

> **Reminder:** Once you complete Functional Block #3, **COMMIT** your changes before moving on to Functional Block #4.

---

### Functional Block #4 – Manual Gate Close Override

**Signature:** `AutomaticAccessGate.close_gate_override(self) -> None`

**What to implement:**

- Read the manual override pushbutton: if pressed, force-close the gate to `0.0` degrees; otherwise leave the gate unchanged.

**How to implement:**

1. Define class constant `BUTTON_PIN = 16`.
2. In `__init__(self)`: configure `BUTTON_PIN` as `GPIO.IN`.
3. In `close_gate_override(self)`: check `if GPIO.input(self.BUTTON_PIN):`; when `True`, call `self.set_gate_angle(0.0)`.
4. In `cleanup(self) -> None`: call `self.gate_servo.stop()` followed by `GPIO.cleanup()`.

> **Reminder:** Once you complete Functional Block #4, **COMMIT** your changes before moving on to Functional Block #5.

---

### Functional Block #5 – Live Execution Loop (`main.py`)

**Entry Point:** `main()` in `main.py`

**What to implement:**

- Continuously run the *AutomaticAccessGate* control cycle inside the provided `while True` loop in `main.py`: update the gate based on motion detection, check the manual close override pushbutton, and print the current gate status.

**How to implement:**

1. Inside the `IMPLEMENT YOUR CODE HERE` section of `main.py` (removing `pass`), call `gate.update_gate()` followed by `gate.close_gate_override()`.
2. Print the current gate status using `gate.gate_open` and `gate.gate_angle` (the outer `try / except AutomaticAccessGateError / KeyboardInterrupt / finally: gate.cleanup()` structure is already provided).

> **Reminder:** Once you complete Functional Block #5, **COMMIT** and **PUSH** your changes to complete the task.
