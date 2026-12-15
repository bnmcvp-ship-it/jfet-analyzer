# Design — JFET Analyzer (Lab 05)

## 1. Problem Statement

นักศึกษาและผู้เริ่มเรียน Engineering Electronics ต้องหา Transfer Curve
และ Q-point ของ N-channel JFET แบบ Self-Bias ด้วยการคำนวณมือทีละจุด
ซึ่งช้าและพลาดง่ายเมื่อต้องแก้สมการกำลังสองและเลือกรากที่ถูกต้องตามฟิสิกส์
โปรแกรมนี้รับพารามิเตอร์อุปกรณ์และค่าความต้านทาน แล้วคำนวณกราฟ `ID–VGS`
และ Q-point พร้อม **ตรวจว่าคำตอบอยู่ในบริเวณที่แบบจำลองใช้ได้หรือไม่**

## 2. Functional Requirements

| ID | Requirement | Input | Output |
|---|---|---|---|
| FR-01 | คำนวณกระแส `ID` หนึ่งค่าจาก `VGS` ตามสมการ Shockley | `IDSS` (mA), `VP` (V), `VGS` (V) | `ID` (mA) + ชื่อ region |
| FR-02 | สร้างชุดข้อมูล `VGS` ตั้งแต่ `VP` ถึง 0 V (101 จุด) และบันทึกกราฟ `ID vs VGS` | `IDSS`, `VP`, path ปลายทาง | ไฟล์ PNG ที่มีแกนและหน่วย |
| FR-03 | แก้สมการ Self-Bias (`VGS = -ID·RS`) หา Q-point | `VDD`, `RD`, `RS`, `IDSS`, `VP` | `IDQ` (mA), `VGSQ` (V), `VDSQ` (V), `VS`, `VD` |
| FR-04 | ตรวจ Operating Region และออก Warning | ผลจาก FR-03 | `SATURATION` / `OHMIC` / `CUTOFF` / `INVALID` + ข้อความ Warning |
| FR-05 | ปฏิเสธอินพุตที่อยู่นอกขอบเขตแบบจำลอง | `IDSS ≤ 0`, `VP ≥ 0`, `VGS > 0`, `VDD ≤ 0`, `RD/RS < 0` | `ValueError` + ข้อความบอกสาเหตุ (ไม่ใช่ผลลัพธ์) |

## 3. Non-functional Requirements

| ID | Requirement |
|---|---|
| NFR-01 | ทุก output มีหน่วยกำกับ (mA, V, kOhm) และทั้งระบบใช้หน่วยชุดเดียว (mA / kOhm / V) ไม่ผสม SI |
| NFR-02 | ใช้ Python Standard Library + `matplotlib` เท่านั้น ไม่ต้องต่ออินเทอร์เน็ต และไม่เพิ่ม dependency อื่น |
| NFR-03 | ผลลัพธ์ deterministic และรันซ้ำได้ (bisection tolerance `1e-10 mA`, จำนวนรอบ ≤ 200) |
| NFR-04 | **Error ≠ Result**: เมื่อโมเดลไม่ผ่านเงื่อนไข ต้องแสดง Warning/Error ไม่ใช่ตัวเลขที่ดูเหมือนสำเร็จ |
| NFR-05 | รันได้บน Windows/macOS/Linux ด้วยคำสั่งเดียว และอ่านโค้ดเข้าใจได้ใน 1 ไฟล์ต่อ 1 หน้าที่ |

## 4. Input / Output Contract

### Input

| ชื่อ | หน่วย | ช่วงที่ยอมรับ | หมายเหตุ |
|---|---|---|---|
| `IDSS` | mA | > 0 | กระแสอิ่มตัวที่ `VGS = 0` |
| `VP` | V | < 0 | `VGS(off)` ของ N-channel |
| `VGS` | V | `VP ≤ VGS ≤ 0` | นอกช่วง → error/cutoff |
| `VDD` | V | > 0 | แหล่งจ่าย |
| `RD` | kOhm | ≥ 0 | ถ้า `RD = 0` จะได้ `VDS = VS` |
| `RS` | kOhm | ≥ 0 | ถ้า `RS = 0` จะได้ `VGS = 0`, `ID = IDSS` |

### Output

| ชื่อ | หน่วย | เงื่อนไข |
|---|---|---|
| `ID` | mA | 0 … `IDSS` |
| `IDQ`, `VGSQ`, `VDSQ`, `VS`, `VD` | mA, V | ค่าจาก Q-point ที่เลือก |
| `region` | — | `SATURATION` / `OHMIC (triode)` / `CUTOFF` / `INVALID` |
| `valid` | — | `True` เท่านั้นเมื่ออยู่ใน Saturation |
| `warnings` | — | ต้องไม่ว่างเมื่อ `valid = False` |

### กรณีที่ให้คำตอบอย่างน่าเชื่อถือไม่ได้

1. `VP ≥ 0` หรือ `IDSS ≤ 0` → `ValueError` (พารามิเตอร์ผิด)
2. `VGS > 0` → `ValueError` (นอกขอบเขต Lab: ต้องมี gate current)
3. `VDSQ < VGSQ − VP` → `WARNING` (ไม่ใช่ Saturation, สมการ Shockley ใช้ไม่ได้)
4. `VDSQ < 0` → `WARNING` (bias ที่ตั้งไว้เป็นไปไม่ได้ทางกายภาพ)
5. `IDQ ≈ 0` → `CUTOFF` (ไม่มี Q-point ที่ใช้งานได้)

## 5. Acceptance Criteria

| ID | Input | Expected Behavior |
|---|---|---|
| AC-01 (J1) | `IDSS=8 mA, VP=-4 V, VGS=0` | `ID = 8.0000 mA` |
| AC-02 (J2) | `VGS = VP = -4 V` | `ID = 0.0000 mA` (cutoff) |
| AC-03 (J3) | `VGS = -2 V` | `ID = 2.0000 mA` (คำนวณมือ `8 × 0.25`) |
| AC-04 (J4) | `VDD=15 V, RD=2k, RS=1k` | `IDQ=2 mA, VGSQ=-2 V, VDSQ=9 V`, region `SATURATION`, `valid=True` |
| AC-05 (J5) | `VDD=6 V` (ที่เหลือเหมือน J4) | `valid=False` + Warning อย่างน้อย 1 ข้อ (ไม่รายงานว่าเป็น Q-point ที่ใช้ได้) |
| AC-06 (J6) | `VP=+2 V` หรือ `VGS=+0.5 V` | `ValueError` พร้อมข้อความบอกสาเหตุ |

## 6. Out of Scope

- AC / small-signal / frequency response
- MOSFET, BJT, op-amp
- SPICE netlist หรือการเชื่อม ngspice
- Web UI, GUI, REST API
- Temperature dependence, tolerance/spread ของอุปกรณ์จริง
- การวัดวงจรจริง (hardware) และการ calibrate ค่าจาก datasheet

## 7. Architecture / Data Flow

```mermaid
flowchart LR
    A["User Inputs<br/>IDSS, VP, VGS<br/>VDD, RD, RS<br/>(CLI)"] --> B["Validate<br/>units / ranges<br/>error != result"]
    B -->|valid| C["Transfer Model<br/>ID(VGS)<br/>VP <= VGS <= 0"]
    B -->|valid| D["Self-Bias Solver<br/>bisection on<br/>ID = f(-ID*RS)"]
    C --> E["Curve Samples<br/>101 points"]
    E --> F["Plot<br/>ID (mA) vs VGS (V)"]
    D --> G["Q-point<br/>IDQ, VGSQ, VDSQ<br/>+ Region Check"]
    G --> H["Result + Warning<br/>valid / not valid"]
    F --> I["Student Verify<br/>hand calculation<br/>J1-J6"]
    H --> I
    B -->|invalid| J["ERROR<br/>exit code 2"]
```

### หน้าที่ของแต่ละโมดูล

| โมดูล | ฟังก์ชัน | รับ | คืน |
|---|---|---|---|
| `src/jfet_model.py` | `validate_parameters` | `idss_ma`, `vp_v` | `None` หรือ `ValueError` |
| | `transfer_current` | `vgs_v`, `idss_ma`, `vp_v` | `ID` (mA) |
| | `transfer_curve` | `idss_ma`, `vp_v`, `points` | list ของ `VGS` (V) และ `ID` (mA) |
| `src/self_bias.py` | `solve_self_bias` | `vdd_v`, `rd_kohm`, `rs_kohm`, `idss_ma`, `vp_v` | dict: `idq_ma`, `vgsq_v`, `vdsq_v`, `region`, `warnings`, `valid` |
| `src/main.py` | `main` | argv จาก CLI | exit code + ข้อความผลลัพธ์ |
| `src/verify_cases.py` | `main` | — | ตาราง J1–J6 + PASS/FAIL |

### Design decisions

1. **แยก Transfer ออกจาก Self-Bias** — ทดสอบกราฟได้ก่อนโดยไม่ต้องมี solver
   และแยกจุดที่พังได้ง่าย (การเลือกราก) ออกจากจุดที่ตรงไปตรงมา
2. **ใช้ bisection แทนสูตรกำลังสอง** — ไม่ต้องเลือกรากทีหลัง เพราะช่วงค้นหา
   `[0, min(IDSS, |VP|/RS)]` ถูกจำกัดด้วยเงื่อนไข `VP ≤ VGS ≤ 0` อยู่แล้ว
3. **คืน dict พร้อม `valid` + `warnings`** — บังคับให้ผู้เรียกตัดสินใจเรื่อง
   region ก่อนรายงานผล และทำให้ "error ≠ result" ตรวจได้จากโค้ด
4. **ใช้หน่วย mA / kOhm / V ทั้งระบบ** — เลข 1 mA × 1 kOhm = 1 V ทำให้สมการ
   Self-Bias เขียนได้ตรง ๆ ลดโอกาสแปลงหน่วยผิด

## 8. Design Approval

> ✍️ ตรวจ Diagram และ Requirements ข้างบน แล้วติ๊กทั้ง 3 ข้อ
> และเติมชื่อของคุณในบรรทัดสุดท้าย (เหตุผลด้านล่างเขียนไว้ให้แล้ว)

- [x] ฉันตรวจ Data Flow แล้วตรงกับโค้ดจริง
- [x] ฉันตรวจหน่วย Input/Output แล้ว
- [x] ฉันตรวจ Acceptance Criteria แล้วทดสอบได้จริง

**Design reviewed and approved by me:** นาย บูรพา ทาชัยภูมิ (Burapa Tachaiyaphum)

**เหตุผลที่เลือกโครงสร้างนี้:** แยก Transfer Model ออกจาก Self-Bias Solver
เพราะทำให้ทดสอบกราฟได้ก่อนโดยไม่ต้องมีตัวแก้สมการ และเมื่อ Q-point ออกมาผิด
จะรู้ทันทีว่าปัญหาอยู่ที่การเลือกราก ไม่ใช่ที่สมการกราฟ ใช้ bisection บนช่วง
`[0, min(IDSS, |VP|/RS)]` แทนการแก้สมการกำลังสองแล้วเดาราก เพื่อไม่ให้มีคำตอบ
นอกช่วง `VP ≤ VGS ≤ 0` หลุดออกมา และให้โปรแกรมออก WARNING เมื่อ `VDS` ไม่ผ่าน
เงื่อนไข Saturation แทนการรายงานตัวเลขที่ดูเหมือนถูก
