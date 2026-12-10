# AutomaticAccessGate

*AutomaticAccessGate* is an automated access gate controller built on a Raspberry Pi that detects approaching motion, positions a motorized gate barrier, and allows an operator to force-close the gate via a manual override pushbutton.

## System Components

| Component | Role in the System |
| :--- | :--- |
| **Passive Infrared (PIR) motion sensor** | Detects whether something is moving near the gate |
| **Servo motor** | Opens and closes the access gate barrier |
| **Pushbutton** | Allows the operator to manually force-close the gate |

## Instructions for You

You are asked to implement the *AutomaticAccessGate* system and its `main.py` execution loop so that it runs correctly on the Raspberry Pi (and with `mock/GPIO.py` when running on your PC).

### Rules for Everyone

- You **CAN** collaborate with the members of your assigned team, but you **CANNOT** interact with other teams.
- You **MUST** use **only** the `RPi.GPIO` library (and the provided `mock/GPIO.py` when running on your PC) to interact with all sensors and actuators. External sensor or actuator wrapper libraries are **NOT** allowed.
- You **CAN** use **Microsoft 365 Copilot** (<https://m365.cloud.microsoft/login>, log in with your UNISA account) as your **ONLY** Large Language Model (LLM), and a web browser using **exclusively DuckDuckGo** (<https://duckduckgo.com>) with **all AI features disabled** as your **ONLY** search engine.
- You **CANNOT** use any other AI tools, chatbots, LLMs, or other search engines (e.g., Google, Bing).
- You **CANNOT** change the signatures of the provided methods, move the provided methods to other classes, or change the names of the provided classes.
- The *AutomaticAccessGate* requirements are divided into **5 FUNCTIONAL BLOCKS**, which serve as a to-do list. Address them **one at a time, following the order in which they are provided.**
- Each time you complete a **Functional Block**, **COMMIT** your changes.
- Whenever a Functional Block requires you to handle an error situation, raise an `AutomaticAccessGateError` exception. Do **NOT** add error checks that are not required.
- You **CAN** test the hardware components and wiring after completing each **Functional Block**, at the end of the task, or both.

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

### Functional Block #1 – Detect Approaching Motion

**Signature:** `AutomaticAccessGate.is_person_detected(self) -> bool`

**What to implement:**

- Ensure the `AutomaticAccessGate` constructor sets the GPIO numbering to physical BOARD mode and configures the PIR sensor pin as an input.
- Read the PIR motion sensor to check whether something is approaching the gate.
- Return `True` if motion is detected, or `False` otherwise.
- If the sensor returns an invalid reading (anything other than `GPIO.HIGH` or `GPIO.LOW`), raise an `AutomaticAccessGateError`.
- Ensure the method `AutomaticAccessGate.cleanup(self) -> None` releases all GPIO resources.

**How to implement:**

- **Wiring:** Wire the HC-SR501 PIR motion sensor to the 5V supply and common ground. Its digital output pin operates at 3.3V logic and can be connected directly to BOARD pin 13.
- **Constructor:** Inside the `AutomaticAccessGate` constructor:
  - configure the Raspberry Pi GPIO numbering in physical BOARD mode using the function `GPIO.setmode`;
  - configure BOARD pin 13 as an input pin using the function `GPIO.setup`.
- **Method:** Inside the method `AutomaticAccessGate.is_person_detected`:
  - read the digital signal with the function `GPIO.input`;
  - verify that the returned value is either `GPIO.HIGH` or `GPIO.LOW`, raising `AutomaticAccessGateError` otherwise;
  - return `True` if the value is `GPIO.HIGH`, `False` if it is `GPIO.LOW`.
- **Cleanup:** Implement the method `AutomaticAccessGate.cleanup` by releasing all configured pins with the function `GPIO.cleanup`.

> **Reminder:** Once you complete Functional Block #1, **COMMIT** your changes before moving on to Functional Block #2.

---

### Functional Block #2 – Control the Gate Servo Angle

**Signature:** `AutomaticAccessGate.set_gate_angle(self, angle: float) -> None`

**What to implement:**

- Ensure the `AutomaticAccessGate` constructor configures the servo pin as a 50 Hz PWM output, starts it at the closed 0.0° position, and initializes the instance fields `AutomaticAccessGate.gate_angle` to `0.0` and `AutomaticAccessGate.gate_open` to `False`.
- Validate that `angle` is a finite `int` or `float` (and not a `bool`) within `[0.0, 180.0]` degrees. If invalid, raise an `AutomaticAccessGateError`.
- Position the servo motor to `angle` degrees.
- Update the instance field `AutomaticAccessGate.gate_angle` to the new angle (as a `float`).
- Update the instance field `AutomaticAccessGate.gate_open`: `True` if `angle > 0.0` (gate open), `False` if `angle == 0.0` (gate closed).
- Update the method `AutomaticAccessGate.cleanup(self) -> None` to stop the servo PWM controller before releasing all GPIO resources.

**How to implement:**

- **Wiring:** Wire the SG90 servo motor to the 5V power rail and ground, and connect its orange PWM control wire to BOARD pin 12.
- **Constructor:** Inside the `AutomaticAccessGate` constructor:
  - configure BOARD pin 12 as an output pin using the function `GPIO.setup`;
  - create a 50 Hz PWM controller on that pin using the function `GPIO.PWM`;
  - start the PWM signal at a 5.0% duty cycle (the closed 0.0° position) using the method `PWM.start`;
  - initialize the instance fields `AutomaticAccessGate.gate_angle` to `0.0` and `AutomaticAccessGate.gate_open` to `False`.
- **Method:** Inside the method `AutomaticAccessGate.set_gate_angle`:
  - validate the type and range of `angle` **before** touching the hardware;
  - convert the angle linearly to a duty cycle between 5.0% and 10.0% (5.0% at 0°, 7.5% at 90°, 10.0% at 180°);
  - apply it using the method `PWM.ChangeDutyCycle`;
  - update the instance fields `AutomaticAccessGate.gate_angle` and `AutomaticAccessGate.gate_open`.
- **Cleanup:** Update the method `AutomaticAccessGate.cleanup` to stop the PWM controller with the method `PWM.stop` before calling `GPIO.cleanup`.

> **Reminder:** Once you complete Functional Block #2, **COMMIT** your changes before moving on to Functional Block #3.

---

### Functional Block #3 – Automatically Update the Gate

**Signature:** `AutomaticAccessGate.update_gate(self) -> None`

**What to implement:**

- Check for approaching motion by using the method `AutomaticAccessGate.is_person_detected` (see Functional Block #1).
- If the method `AutomaticAccessGate.is_person_detected` raises an `AutomaticAccessGateError`, do **NOT** catch it: let it propagate to the caller, leaving the servo and the instance fields `AutomaticAccessGate.gate_angle` and `AutomaticAccessGate.gate_open` unchanged.
- If motion is detected (`True`), open the gate to `90.0` degrees by using the method `AutomaticAccessGate.set_gate_angle` (see Functional Block #2).
- Otherwise (`False`), close the gate to `0.0` degrees by using the method `AutomaticAccessGate.set_gate_angle`.

**How to implement:**

- **Wiring:** No additional wiring is needed. This method uses the PIR sensor (Functional Block #1) and the servo motor (Functional Block #2).
- **Constructor:** No additional setup is needed in the `AutomaticAccessGate` constructor.
- **Method:** Inside the method `AutomaticAccessGate.update_gate`:
  - call the method `AutomaticAccessGate.is_person_detected` **without** wrapping it in a `try/except` block, so that any sensor error propagates to the caller before any servo command is issued;
  - call the method `AutomaticAccessGate.set_gate_angle(90.0)` if motion is detected, `AutomaticAccessGate.set_gate_angle(0.0)` otherwise;
  - do **not** change the duty cycle or the instance fields directly: the method `AutomaticAccessGate.set_gate_angle` already handles the duty-cycle conversion and the updates to the instance fields `AutomaticAccessGate.gate_angle` and `AutomaticAccessGate.gate_open`.

> **Reminder:** Once you complete Functional Block #3, **COMMIT** your changes before moving on to Functional Block #4.

---

### Functional Block #4 – Manual Gate Close Override

**Signature:** `AutomaticAccessGate.close_gate_override(self) -> None`

**What to implement:**

- Ensure the `AutomaticAccessGate` constructor configures the pushbutton pin as an input with the internal pull-down resistor.
- Read the state of the manual override pushbutton.
- If the pushbutton is **pressed** (`GPIO.HIGH`), close the gate to `0.0` degrees by using the method `AutomaticAccessGate.set_gate_angle` (see Functional Block #2).
- If the pushbutton is **not pressed** (`GPIO.LOW`), do nothing: leave the servo and the instance fields `AutomaticAccessGate.gate_angle` and `AutomaticAccessGate.gate_open` unchanged.

**How to implement:**

- **Wiring:** Wire the B3F-1020 tactile pushbutton between the 3.3V rail and BOARD pin 16 (Active-HIGH). Use two **diagonally opposite** legs of the button, and never connect it to 5V.
- **Constructor:** Inside the `AutomaticAccessGate` constructor:
  - configure BOARD pin 16 as an input pin with the internal pull-down resistor using the function `GPIO.setup` with `pull_up_down=GPIO.PUD_DOWN`, so the pin reads `GPIO.LOW` when released and `GPIO.HIGH` when pressed.
- **Method:** Inside the method `AutomaticAccessGate.close_gate_override`:
  - read BOARD pin 16 with the function `GPIO.input`;
  - only if the value is `GPIO.HIGH`, call the method `AutomaticAccessGate.set_gate_angle(0.0)`.

> **Reminder:** Once you complete Functional Block #4, **COMMIT** your changes before moving on to Functional Block #5.

---

### Functional Block #5 – Live Execution Loop (`main.py`)

**Entry Point:** `main()` in `main.py`

**What to implement:**

- Continuously run the *AutomaticAccessGate* control cycle: update the gate based on motion detection, check the manual close override pushbutton, and print the current gate status.

**How to implement:**

- **Wiring:** No additional wiring is needed. This loop uses the components from Functional Blocks #1–#4.
- **Scaffolding:** The outer loop, `AutomaticAccessGateError` fault handling, polling delay, `KeyboardInterrupt` handling, and final `cleanup` call are already scaffolded in `main.py`.
- **Loop body:** Locate the `IMPLEMENT YOUR CODE HERE` placeholder inside the `while True` loop, remove the `pass` statement, and then:
  - call the method `AutomaticAccessGate.update_gate` on the `gate` instance (see Functional Block #3);
  - call the method `AutomaticAccessGate.close_gate_override` on the `gate` instance (see Functional Block #4);
  - print a clear status line displaying the instance fields `gate.gate_open` and `gate.gate_angle`.



> **Reminder:** Once you complete the **Functional Block 5**, **COMMIT** and **PUSH** your changes to complete the task.  Then, fill in the **POST-QUESTIONNAIRE**: <https://forms.gle/UUvJ4hc7JErp5bak9>
