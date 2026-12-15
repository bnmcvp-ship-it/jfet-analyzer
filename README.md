# jfet-analyzer

N-channel JFET DC analyzer for **ENG29 2121 Lab 05** (individual project).

The tool computes two things with the Shockley model:

1. **Transfer characteristic** `ID = IDSS * (1 - VGS/VP)^2` in the range `VP <= VGS <= 0`
2. **Self-bias Q-point** from `VGS = -ID * RS`, with an operating-region check

The program refuses to report success when the saturation model does not apply
(`VDS < VGS - VP`) and prints a warning instead.

## Requirements

- Python 3.10 or newer (`py --version`)
- matplotlib (only for the plot)

```powershell
py -m pip install matplotlib
```

No other third-party package is used. No network access is required at runtime.

## Unit convention

All currents are **mA**, all resistances are **kOhm**, all voltages are **V**.
Because `1 mA * 1 kOhm = 1 V`, `VGS = -ID * RS` needs no extra conversion.
Do not mix SI values into the same run.

## How to run

```powershell
# 1) one transfer point
py src/main.py transfer --idss 8 --vp -4 --vgs -2

# 2) transfer curve -> PNG
py src/main.py curve --idss 8 --vp -4 --out outputs/transfer_curve.png

# 3) self-bias Q-point
py src/main.py bias --vdd 15 --rd 2 --rs 1 --idss 8 --vp -4

# 4) curve + Q-point together
py src/main.py all --idss 8 --vp -4 --vdd 15 --rd 2 --rs 1

# 5) all acceptance cases J1-J6
py src/verify_cases.py
```

## Example output

```
$ py src/main.py transfer --idss 8 --vp -4 --vgs -2
ID    = 2.0000 mA
Region: SATURATION (Shockley valid)
```

```
$ py src/main.py bias --vdd 15 --rd 2 --rs 1 --idss 8 --vp -4
Self-bias analysis
Inputs: VDD=15 V, RD=2 kOhm, RS=1 kOhm, IDSS=8 mA, VP=-4 V
IDQ  = 2.0000 mA
VGSQ = -2.0000 V
VDSQ = 9.0000 V
VS   = 2.0000 V
VD   = 11.0000 V
Region: SATURATION
Model valid: YES
```

```
$ py src/main.py bias --vdd 6 --rd 2 --rs 1 --idss 8 --vp -4
...
VDSQ = 0.0000 V
Region: OHMIC (triode)
Model valid: NO
WARNING: VDSQ = 0.000 V < VGSQ - VP = 2.000 V: the Shockley saturation model
does not apply, result is not a valid Q-point.
```

An invalid input is reported as an error, never as a result:

```
$ py src/main.py transfer --idss 8 --vp 2 --vgs -1
ERROR: VP must be negative for an N-channel JFET (got 2). This project defines VP = VGS(off) < 0.
```

## Project structure

```
jfet-analyzer/
├── README.md
├── src/
│   ├── jfet_model.py     # transfer current + curve samples
│   ├── self_bias.py      # Q-point, region check, warnings
│   ├── main.py           # CLI
│   └── verify_cases.py   # acceptance cases J1-J6
├── docs/
│   ├── ideas.md          # student brainstorm + AI review
│   ├── design.md         # requirements, contract, data flow
│   └── validation.md     # reference vs observed comparison
└── outputs/
    └── transfer_curve.png
```

## Scope and limitations

In scope: one N-channel JFET, DC transfer characteristic, DC self-bias,
ideal Shockley model, CLI + PNG plot.

Out of scope: AC/small-signal analysis, MOSFET, SPICE, web UI, temperature
effects, device-to-device spread, real hardware measurement.

The Shockley equation is an idealised teaching model. It is only valid in
saturation; the program checks `VDS >= VGS - VP` and warns otherwise.
