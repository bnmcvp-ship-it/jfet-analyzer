"""Command line interface for the JFET analyzer (Lab 05).

Examples:
    py src/main.py transfer --idss 8 --vp -4 --vgs -2
    py src/main.py curve    --idss 8 --vp -4 --out outputs/transfer_curve.png
    py src/main.py bias     --vdd 15 --rd 2 --rs 1 --idss 8 --vp -4
    py src/main.py all      --idss 8 --vp -4 --vdd 15 --rd 2 --rs 1
"""

from __future__ import annotations

import argparse
import os
import sys

from jfet_model import describe_region, transfer_current, transfer_curve
from self_bias import format_q_point, solve_self_bias


def _save_curve(idss_ma: float, vp_v: float, out_path: str) -> str:
    """Render the transfer curve to a PNG file and return its path."""
    import matplotlib

    matplotlib.use("Agg")
    import matplotlib.pyplot as plt

    vgs_values, id_values = transfer_curve(idss_ma, vp_v)

    directory = os.path.dirname(out_path)
    if directory:
        os.makedirs(directory, exist_ok=True)

    figure, axes = plt.subplots(figsize=(7.2, 4.6), dpi=140)
    axes.plot(vgs_values, id_values, color="#07766e", linewidth=2.4)
    axes.axvline(0.0, color="#888888", linewidth=0.9)
    axes.axhline(idss_ma, color="#a65a2c", linewidth=0.9, linestyle="--")
    axes.set_xlabel("VGS (V)")
    axes.set_ylabel("ID (mA)")
    axes.set_title(
        f"N-channel JFET transfer curve (IDSS = {idss_ma:g} mA, VP = {vp_v:g} V)"
    )
    axes.grid(True, linestyle=":", linewidth=0.6, alpha=0.7)
    axes.set_xlim(vp_v - 0.2, 0.3)
    axes.set_ylim(0.0, idss_ma * 1.08)
    figure.tight_layout()
    figure.savefig(out_path)
    plt.close(figure)
    return out_path


def _add_device_arguments(parser: argparse.ArgumentParser) -> None:
    parser.add_argument("--idss", type=float, required=True, help="IDSS in mA (> 0)")
    parser.add_argument("--vp", type=float, required=True, help="VP in V (< 0)")


def _add_bias_arguments(parser: argparse.ArgumentParser) -> None:
    parser.add_argument("--vdd", type=float, required=True, help="VDD in V (> 0)")
    parser.add_argument("--rd", type=float, required=True, help="RD in kOhm")
    parser.add_argument("--rs", type=float, required=True, help="RS in kOhm")


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description="N-channel JFET analyzer (DC).")
    subparsers = parser.add_subparsers(dest="command", required=True)

    transfer = subparsers.add_parser("transfer", help="One ID value from VGS")
    _add_device_arguments(transfer)
    transfer.add_argument("--vgs", type=float, required=True, help="VGS in V (<= 0)")

    curve = subparsers.add_parser("curve", help="Save the transfer curve as PNG")
    _add_device_arguments(curve)
    curve.add_argument(
        "--out", default="outputs/transfer_curve.png", help="Output PNG path"
    )

    bias = subparsers.add_parser("bias", help="Self-bias Q-point")
    _add_bias_arguments(bias)
    _add_device_arguments(bias)

    full = subparsers.add_parser("all", help="Curve plus Q-point in one run")
    _add_bias_arguments(full)
    _add_device_arguments(full)
    full.add_argument(
        "--out", default="outputs/transfer_curve.png", help="Output PNG path"
    )

    return parser


def main(argv: list[str] | None = None) -> int:
    args = build_parser().parse_args(argv)

    try:
        if args.command == "transfer":
            current = transfer_current(args.vgs, args.idss, args.vp)
            region = describe_region(args.vgs, args.vp)
            print(f"ID    = {current:.4f} mA")
            print(f"Region: {region}")
            return 0

        if args.command == "curve":
            path = _save_curve(args.idss, args.vp, args.out)
            print(f"Transfer curve saved to: {path}")
            print(f"VGS range: {args.vp:g} V to 0 V, 101 samples")
            return 0

        if args.command == "bias":
            result = solve_self_bias(
                args.vdd, args.rd, args.rs, args.idss, args.vp
            )
            print("Self-bias analysis")
            print(f"Inputs: VDD={args.vdd:g} V, RD={args.rd:g} kOhm, "
                  f"RS={args.rs:g} kOhm, IDSS={args.idss:g} mA, VP={args.vp:g} V")
            print(format_q_point(result))
            return 0

        if args.command == "all":
            path = _save_curve(args.idss, args.vp, args.out)
            result = solve_self_bias(
                args.vdd, args.rd, args.rs, args.idss, args.vp
            )
            print(f"Transfer curve saved to: {path}")
            print("Self-bias analysis")
            print(format_q_point(result))
            return 0

    except ValueError as error:
        print(f"ERROR: {error}", file=sys.stderr)
        return 2

    return 1


if __name__ == "__main__":
    raise SystemExit(main())
