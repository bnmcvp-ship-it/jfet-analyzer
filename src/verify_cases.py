"""Run the six acceptance cases J1-J6 and print a PASS/FAIL table.

Every expected value below is a hand calculation from the Shockley equation,
so the program is checked against an independent reference, not against itself.

Run:
    py src/verify_cases.py
"""

from __future__ import annotations

from jfet_model import transfer_current
from self_bias import solve_self_bias

IDSS_MA = 8.0
VP_V = -4.0


def _case_transfer() -> list[tuple[str, str, str, str, bool]]:
    rows: list[tuple[str, str, str, str, bool]] = []

    # J1: at VGS = 0 V the drain current must equal IDSS.
    observed = transfer_current(0.0, IDSS_MA, VP_V)
    rows.append(("J1", "VGS = 0 V", "ID = 8.0000 mA",
                 f"ID = {observed:.4f} mA", abs(observed - 8.0) <= 1e-9))

    # J2: at VGS = VP the device is cut off.
    observed = transfer_current(VP_V, IDSS_MA, VP_V)
    rows.append(("J2", "VGS = VP = -4 V", "ID = 0.0000 mA",
                 f"ID = {observed:.4f} mA", observed == 0.0))

    # J3: hand calculation 8 * (1 - (-2)/(-4))^2 = 8 * 0.25 = 2 mA.
    observed = transfer_current(-2.0, IDSS_MA, VP_V)
    rows.append(("J3", "VGS = -2 V", "ID = 2.0000 mA",
                 f"ID = {observed:.4f} mA", abs(observed - 2.0) <= 1e-9))

    return rows


def _case_self_bias() -> list[tuple[str, str, str, str, bool]]:
    rows: list[tuple[str, str, str, str, bool]] = []

    # J4: reference root of ID^2 - 10*ID + 16 = 0 -> IDQ = 2 mA (the 8 mA root
    # would need VGS = -8 V, outside VP <= VGS <= 0).
    result = solve_self_bias(15.0, 2.0, 1.0, IDSS_MA, VP_V)
    observed = (f"IDQ={result['idq_ma']:.4f} mA, VGSQ={result['vgsq_v']:.4f} V, "
                f"VDSQ={result['vdsq_v']:.4f} V, {result['region']}")
    passed = (
        abs(result["idq_ma"] - 2.0) <= 1e-6
        and abs(result["vgsq_v"] + 2.0) <= 1e-6
        and abs(result["vdsq_v"] - 9.0) <= 1e-6
        and result["valid"]
    )
    rows.append(("J4", "VDD=15 V, RD=2k, RS=1k", "IDQ=2 mA, VGSQ=-2 V, VDSQ=9 V, SATURATION",
                 observed, passed))

    # J5: same bias but VDD = 6 V -> VDSQ = 0 V < VGSQ - VP = 2 V, so the model
    # must refuse to report a valid Q-point.
    result = solve_self_bias(6.0, 2.0, 1.0, IDSS_MA, VP_V)
    observed = (f"VDSQ={result['vdsq_v']:.4f} V, {result['region']}, "
                f"warnings={len(result['warnings'])}")
    passed = (not result["valid"]) and bool(result["warnings"])
    rows.append(("J5", "VDD=6 V (rest as J4)", "WARNING, model not applicable",
                 observed, passed))

    return rows


def _case_invalid_inputs() -> list[tuple[str, str, str, str, bool]]:
    rows: list[tuple[str, str, str, str, bool]] = []

    # J6a: VP must be negative.
    try:
        transfer_current(-2.0, IDSS_MA, 2.0)
        observed, passed = "no error raised", False
    except ValueError as error:
        observed, passed = f"ValueError: {error}", True
    rows.append(("J6a", "VP = +2 V", "ValueError (VP must be negative)",
                 observed, passed))

    # J6b: VGS > 0 V is outside the lab scope.
    try:
        transfer_current(0.5, IDSS_MA, VP_V)
        observed, passed = "no error raised", False
    except ValueError as error:
        observed, passed = f"ValueError: {error}", True
    rows.append(("J6b", "VGS = +0.5 V", "ValueError (VGS must be <= 0 V)",
                 observed, passed))

    return rows


def main() -> int:
    rows = _case_transfer() + _case_self_bias() + _case_invalid_inputs()

    header = f"{'Case':<5} {'Condition':<24} {'Expected':<44} {'Observed':<70} Result"
    print(header)
    print("-" * len(header))

    failures = 0
    for name, condition, expected, observed, passed in rows:
        if not passed:
            failures += 1
        print(f"{name:<5} {condition:<24} {expected:<44} {observed:<70} "
              f"{'PASS' if passed else 'FAIL'}")

    print("-" * len(header))
    print(f"{len(rows) - failures}/{len(rows)} cases PASS")
    return 0 if failures == 0 else 1


if __name__ == "__main__":
    raise SystemExit(main())
