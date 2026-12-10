"""
Live execution script for AutomaticAccessGate on Raspberry Pi.
"""
import time
from automatic_access_gate import AutomaticAccessGate
from automatic_access_gate_error import AutomaticAccessGateError


def main():
    print("=== AutomaticAccessGate (Real Hardware Mode) ===")
    print("Press Ctrl+C to stop.\n")

    gate = AutomaticAccessGate()
    print(gate.gate_angle)
    print(gate.gate_open)
    try:
        while True:
            try:
                print("\n----- LOOP START -----")

                # PIR status
                detected = gate.is_person_detected()
                print(f"PIR detected: {detected}")

                # Automatic gate update
                gate.update_gate()
                print(
                    f"After update_gate() -> "
                    f"open={gate.gate_open}, "
                    f"angle={gate.gate_angle}"
                )

                # Manual override
                print("Checking override button...")
                gate.close_gate_override()

                print(
                    f"Final state -> "
                    f"open={gate.gate_open}, "
                    f"angle={gate.gate_angle}"
                )

                print("----- LOOP END -----")

                time.sleep(2)

            except AutomaticAccessGateError as e:
                print(f"[FAULT] {e}")
            time.sleep(0.3)
    except KeyboardInterrupt:
        print("\nShutting down AutomaticAccessGate...")
    finally:
        gate.cleanup()


if __name__ == "__main__":
    main()
