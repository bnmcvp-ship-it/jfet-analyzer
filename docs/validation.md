# Validation — JFET Analyzer (Lab 05)

**วิธีรัน:** `py src/verify_cases.py` (ตรวจทั้ง 6 กรณีอัตโนมัติ)
**หน่วย:** mA / kOhm / V — `VGS = -ID·RS` จึงใช้ตัวเลขได้ตรง ๆ (1 mA × 1 kOhm = 1 V)

## 1. การคำนวณอ้างอิงด้วยมือ (Reference)

### 1.1 Transfer Model — J3 (`IDSS = 8 mA`, `VP = -4 V`, `VGS = -2 V`)

```
ID = IDSS (1 - VGS/VP)^2
   = 8 (1 - (-2)/(-4))^2
   = 8 (1 - 0.5)^2
   = 8 × 0.25
   = 2.000 mA
```

### 1.2 Self-Bias — J4 (`VDD = 15 V, RD = 2 kΩ, RS = 1 kΩ, IDSS = 8 mA, VP = -4 V`)

ขั้นที่ 1 — เขียนเงื่อนไข Self-Bias:

```
VGS = -ID·RS = -ID(1) = -ID        (ID เป็น mA, RS เป็น kΩ)
```

ขั้นที่ 2 — แทนลงสมการ Shockley:

```
ID = 8 (1 - (-ID)/(-4))^2
ID = 8 (1 - ID/4)^2
ID = 8 (1 - ID/2 + ID²/16)
ID = 8 - 4·ID + 0.5·ID²
0.5·ID² - 5·ID + 8 = 0
ID² - 10·ID + 16 = 0
ID = (10 ± √(100 - 64)) / 2 = (10 ± 6) / 2
ID = 8 mA   หรือ   ID = 2 mA
```

ขั้นที่ 3 — **เลือกรากทางฟิสิกส์** (เงื่อนไข `VP ≤ VGS ≤ 0`):

| ราก | VGS = -ID·RS | อยู่ในช่วง `-4 ≤ VGS ≤ 0`? | สรุป |
|---|---|---|---|
| `ID = 8 mA` | `VGS = -8 V` | ❌ (-8 < VP = -4) | ใช้ไม่ได้ — อุปกรณ์ cutoff ก่อนถึงค่านั้น |
| `ID = 2 mA` | `VGS = -2 V` | ✅ | **รากที่ถูกต้อง** |

ขั้นที่ 4 — ค่า Q-point และตรวจ Saturation:

```
IDQ  = 2.000 mA
VGSQ = -2.000 V
VS   = IDQ·RS = 2 V
VD   = VDD - IDQ·RD = 15 - 2(2) = 11 V
VDSQ = VDD - IDQ(RD + RS) = 15 - 2(3) = 9.000 V

เงื่อนไข Saturation: VDS ≥ VGS - VP
                     9 ≥ -2 - (-4) = 2  ✅ ผ่าน
```

> **สรุปวิธีเลือกราก:** สมการกำลังสองให้ 2 คำตอบ แต่มีเพียงคำตอบเดียวที่ `VGS`
> ยังอยู่ในช่วง `VP … 0` อีกคำตอบอยู่นอกช่วงแบบจำลอง (อุปกรณ์ cutoff)
> โปรแกรมจึงใช้ bisection บนช่วง `[0, min(IDSS, |VP|/RS)]` ซึ่งกันรากนอกช่วงออกไปตั้งแต่ต้น

### 1.3 Self-Bias — J5 (`VDD = 6 V`, ค่าอื่นเหมือน J4)

```
IDQ  = 2.000 mA      (สมการเดียวกัน ไม่ขึ้นกับ VDD)
VGSQ = -2.000 V
VDSQ = 6 - 2(2 + 1) = 0.000 V

เงื่อนไข Saturation: 0 ≥ 2  ❌ ไม่ผ่าน
→ โมเดล Shockley แบบ Saturation ใช้ไม่ได้ ต้องรายงาน WARNING
```

## 2. ตารางผลการทดสอบ (Expected vs Observed)

> Observed = ผลจาก `py src/verify_cases.py` บนเครื่องนี้
> ให้รันซ้ำเองแล้วยืนยันตัวเลขก่อนส่ง

| Case | Input / เงื่อนไข | Expected (คำนวณมือ) | Observed (โปรแกรม) | PASS/FAIL |
|---|---|---|---|---|
| J1 | `IDSS=8 mA, VP=-4 V, VGS=0` | `ID = 8 mA` | `ID = 8.0000 mA` | PASS |
| J2 | `VGS = VP = -4 V` | `ID = 0 mA` (cutoff) | `ID = 0.0000 mA` | PASS |
| J3 | `VGS = -2 V` | `ID = 2 mA` | `ID = 2.0000 mA` | PASS |
| J4 | `VDD=15, RD=2k, RS=1k` | `IDQ=2 mA, VGSQ=-2 V, VDSQ=9 V, SATURATION` | `IDQ=2.0000 mA, VGSQ=-2.0000 V, VDSQ=9.0000 V, SATURATION` | PASS |
| J5 | `VDD=6 V` (เหมือน J4) | `WARNING, model not applicable` | `VDSQ=0.0000 V, OHMIC (triode), WARNING 1 ข้อ` | PASS |
| J6a | `VP = +2 V` | `ValueError` | `ValueError: VP must be negative…` | PASS |
| J6b | `VGS = +0.5 V` | `ValueError` | `ValueError: VGS = 0.5 V is outside the lab scope…` | PASS |

**ผลรวม: 7/7 PASS**

### 2.1 ตรวจว่าเปลี่ยน `IDSS` แล้วกราฟเปลี่ยนจริง (Step 5)

| Input | Expected (คำนวณมือ) | Observed (โปรแกรม) | หลักฐาน |
|---|---|---|---|
| `IDSS=8 mA, VP=-4 V, VGS=0` | `ID = 8 mA` | `ID = 8.0000 mA` | `outputs/transfer_curve.png` |
| `IDSS=12 mA, VP=-4 V, VGS=0` | `ID = 12 mA` | `ID = 12.0000 mA` | `outputs/transfer_curve_idss12.png` |
| `IDSS=12 mA, VP=-4 V, VGS=-2` | `12 × 0.25 = 3 mA` | `ID = 3.0000 mA` | CLI |

กราฟทั้งสองไฟล์มีรูปร่างพาราโบลาเหมือนกัน แต่จุดสูงสุดที่ `VGS = 0` เปลี่ยนจาก
8 mA เป็น 12 mA ตาม `IDSS` ที่ป้อนเข้า แสดงว่าโปรแกรมรับพารามิเตอร์จริง
ไม่ได้ฝังค่าคงที่ไว้ในโค้ด

## 3. หลักฐานการรัน

```
$ py src/main.py transfer --idss 8 --vp -4 --vgs -2
ID    = 2.0000 mA
Region: SATURATION (Shockley valid)
```

## 4. ผลรันจริง (raw output)

```
$ py src/verify_cases.py
Case  Condition                Expected                                     Observed                                                               Result
---------------------------------------------------------------------------------------------------------------------------------------------------------
J1    VGS = 0 V                ID = 8.0000 mA                               ID = 8.0000 mA                                                         PASS
J2    VGS = VP = -4 V          ID = 0.0000 mA                               ID = 0.0000 mA                                                         PASS
J3    VGS = -2 V               ID = 2.0000 mA                               ID = 2.0000 mA                                                         PASS
J4    VDD=15 V, RD=2k, RS=1k   IDQ=2 mA, VGSQ=-2 V, VDSQ=9 V, SATURATION    IDQ=2.0000 mA, VGSQ=-2.0000 V, VDSQ=9.0000 V, SATURATION               PASS
J5    VDD=6 V (rest as J4)     WARNING, model not applicable                VDSQ=0.0000 V, OHMIC (triode), warnings=1                              PASS
J6a   VP = +2 V                ValueError (VP must be negative)             ValueError: VP must be negative for an N-channel JFET (got 2.0). This project defines VP = VGS(off) < 0. PASS
J6b   VGS = +0.5 V             ValueError (VGS must be <= 0 V)              ValueError: VGS = 0.5 V is outside the lab scope; this model requires VGS <= 0 V. PASS
---------------------------------------------------------------------------------------------------------------------------------------------------------
7/7 cases PASS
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
Self-bias analysis
Inputs: VDD=6 V, RD=2 kOhm, RS=1 kOhm, IDSS=8 mA, VP=-4 V
IDQ  = 2.0000 mA
VGSQ = -2.0000 V
VDSQ = 0.0000 V
VS   = 2.0000 V
VD   = 2.0000 V
Region: OHMIC (triode)
Model valid: NO
WARNING: VDSQ = 0.000 V < VGSQ - VP = 2.000 V: the Shockley saturation model does not apply, result is not a valid Q-point.
```

## 5. ข้อจำกัดที่พบระหว่างตรวจ

- แบบจำลอง Shockley เป็น DC อุดมคติ ไม่คิด temperature, tolerance,
  หรือ gate current จริง (สมมติ `IG ≈ 0`)
- ที่ `VDS` ใกล้ `VGS - VP` ผลลัพธ์จะอยู่บริเวณรอยต่อ Saturation/Ohmic
  และโปรแกรมอาจรายงาน Warning แม้ค่ากระแสยังใกล้เคียง — ถือเป็นพฤติกรรมที่ถูกต้อง
  (ไม่รายงานว่าเป็น Q-point ที่เชื่อถือได้)
- กรณี `RS = 0` โปรแกรมคืน `ID = IDSS` โดยตรง เพราะ `VGS = 0` (ไม่ต้องแก้สมการ)
