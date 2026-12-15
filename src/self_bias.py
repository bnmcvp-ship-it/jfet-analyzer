"""DC self-bias Q-point solver for an N-channel JFET.

Circuit (see docs/design.md):
    Gate is grounded through RG, so IG ~ 0 and VG ~ 0 V.
    Source resistor RS lifts the source:  VS = ID * RS
    Therefore:                           VGS = -ID * RS
    Shockley:                            ID  = IDSS * (1 - VGS / VP)^2

The solver uses bisection on f(ID) = ID - IDSS * (1 - VGS(ID)/VP)^2 and only
accepts the physically valid root inside VP <= VGS <= 0.

Units: mA, kOhm, V.
"""

from __future__ import annotations

import math

from jfet_model import transfer_current, validate_parameters

SATURATION_TOLERANCE_V = 1e-9


def _clean_zero(value: float, tolerance: float = 1e-9) -> float:
    """Return 0.0 for values that are numerically zero, to avoid printing -0.0000."""
    return 0.0 if abs(value) < tolerance else value


def _residual(
    id_ma_code: float,
    vdd_v: float,
    rd_kohm: float,
    rs_kohm: float,
    idss_ma: float,
    vp_v: float,
) -> float:
    """f(ID) = ID - Shockley(ID) with VGS = -ID*RS, all in mA / V."""
    vgs_v = -id_ma_code * rs_kohm
    return id_ma_code - transfer_current(vgs_v, idss_ma, vp_v)


def solve_self_bias(
    vdd_v: float,
    rd_kohm: float,
    rs_kohm: float,
    idss_ma: float,
    vp_v: float,
    tolerance_ma: float = 1e-10,
    max_iterations: int = 200,
) -> dict:
    """Solve the self-bias Q-point and check the operating region.

    Returns a dictionary with IDQ, VGSQ, VDSQ, region, warnings and validity.
    """
    validate_parameters(idss_ma, vp_v)
    if not math.isfinite(vdd_v) or vdd_v <= 0:
        raise ValueError(f"VDD must be a positive number in V (got {vdd_v}).")
    if not math.isfinite(rd_kohm) or rd_kohm < 0:
        raise ValueError(f"RD must be zero or positive in kOhm (got {rd_kohm}).")
    if not math.isfinite(rs_kohm) or rs_kohm < 0:
        raise ValueError(f"RS must be zero or positive in kOhm (got {rs_kohm}).")

    iterations = 0
    if rs_kohm == 0:
        # No source resistor -> VGS = 0 V -> ID = IDSS.
        id_ma = idss_ma
    else:
        low = 0.0
        # Upper bound: the current at which VGS reaches VP, or IDSS (whichever is lower).
        high = min(idss_ma, abs(vp_v) / rs_kohm)
        for iterations in range(1, max_iterations + 1):
            mid = 0.5 * (low + high)
            if _residual(mid, vdd_v, rd_kohm, rs_kohm, idss_ma, vp_v) > 0:
                high = mid
            else:
                low = mid
            if high - low < tolerance_ma:
                break
        id_ma = 0.5 * (low + high)

    vgs_q = _clean_zero(-id_ma * rs_kohm)
    vs_v = _clean_zero(id_ma * rs_kohm)
    vd_v = _clean_zero(vdd_v - id_ma * rd_kohm)
    vds_q = _clean_zero(vdd_v - id_ma * (rd_kohm + rs_kohm))

    warnings: list[str] = []
    if id_ma <= 1e-9:
        region = "CUTOFF"
        warnings.append("IDQ ~ 0 mA: the JFET is cut off, no usable Q-point exists.")
    elif vds_q < -SATURATION_TOLERANCE_V:
        region = "INVALID (VDS < 0 V)"
        warnings.append(
            f"VDSQ = {vds_q:.3f} V is negative: the assumed bias is not physically "
            "realisable with this VDD."
        )
    elif vds_q + SATURATION_TOLERANCE_V >= vgs_q - vp_v:
        region = "SATURATION"
    else:
        region = "OHMIC (triode)"
        warnings.append(
            f"VDSQ = {vds_q:.3f} V < VGSQ - VP = {vgs_q - vp_v:.3f} V: the Shockley "
            "saturation model does not apply, result is not a valid Q-point."
        )

    return {
        "idq_ma": id_ma,
        "vgsq_v": vgs_q,
        "vdsq_v": vds_q,
        "vs_v": vs_v,
        "vd_v": vd_v,
        "region": region,
        "warnings": warnings,
        "valid": region == "SATURATION",
        "iterations": iterations,
    }


def format_q_point(result: dict) -> str:
    """Return a short human readable report for the CLI."""
    lines = [
        f"IDQ  = {result['idq_ma']:.4f} mA",
        f"VGSQ = {result['vgsq_v']:.4f} V",
        f"VDSQ = {result['vdsq_v']:.4f} V",
        f"VS   = {result['vs_v']:.4f} V",
        f"VD   = {result['vd_v']:.4f} V",
        f"Region: {result['region']}",
        f"Model valid: {'YES' if result['valid'] else 'NO'}",
    ]
    for warning in result["warnings"]:
        lines.append(f"WARNING: {warning}")
    return "\n".join(lines)
