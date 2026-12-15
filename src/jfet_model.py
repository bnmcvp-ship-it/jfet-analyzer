"""N-channel JFET transfer characteristic (Shockley model, DC only).

Unit convention used across this project: current in mA, resistance in kOhm,
voltage in V. Because 1 mA * 1 kOhm = 1 V, no extra conversion is needed.

Model scope (see docs/design.md):
    VP = VGS(off) < 0 for an N-channel JFET
    VGS <= VP      -> cutoff, ID = 0 mA
    VP < VGS <= 0  -> ID = IDSS * (1 - VGS / VP)^2
    VGS > 0        -> outside the scope of this lab (rejected)
"""

from __future__ import annotations

import math


def validate_parameters(idss_ma: float, vp_v: float) -> None:
    """Raise ValueError when device parameters are outside the model scope."""
    if not math.isfinite(idss_ma) or idss_ma <= 0:
        raise ValueError(f"IDSS must be a positive number in mA (got {idss_ma}).")
    if not math.isfinite(vp_v) or vp_v >= 0:
        raise ValueError(
            f"VP must be negative for an N-channel JFET (got {vp_v}). "
            "This project defines VP = VGS(off) < 0."
        )


def transfer_current(vgs_v: float, idss_ma: float, vp_v: float) -> float:
    """Return drain current ID in mA for one gate-source voltage VGS in V."""
    validate_parameters(idss_ma, vp_v)
    if not math.isfinite(vgs_v):
        raise ValueError(f"VGS must be a finite number in V (got {vgs_v}).")
    if vgs_v > 0:
        raise ValueError(
            f"VGS = {vgs_v} V is outside the lab scope; this model requires VGS <= 0 V."
        )
    if vgs_v <= vp_v:
        return 0.0
    return idss_ma * (1.0 - vgs_v / vp_v) ** 2


def transfer_curve(
    idss_ma: float, vp_v: float, points: int = 101
) -> tuple[list[float], list[float]]:
    """Build VGS (V) and ID (mA) samples from VP to 0 V for plotting."""
    validate_parameters(idss_ma, vp_v)
    if points < 2:
        raise ValueError("points must be at least 2.")

    step = -vp_v / (points - 1)
    vgs_values = [vp_v + index * step for index in range(points)]
    id_values = [transfer_current(vgs, idss_ma, vp_v) for vgs in vgs_values]
    return vgs_values, id_values


def describe_region(vgs_v: float, vp_v: float) -> str:
    """Return the model region name for a given VGS."""
    if vgs_v <= vp_v:
        return "CUTOFF"
    if vgs_v <= 0:
        return "SATURATION (Shockley valid)"
    return "OUT OF SCOPE (VGS > 0)"
