# WALMART 850 PURCHASE ORDER  
# EDI IMPLEMENTATION GUIDE  

**Version:** 5.0 (X12 004010)  
**Transaction Set:** 850 – Purchase Order  
**Functional Group:** PO  
**Generated Date:** February 26, 2026  
**Author:** Auto-Generated from EDI Analysis  
**Target Partner:** Walmart  

---

# TABLE OF CONTENTS

1. [Cover Information](#1-cover-information)  
2. [Introduction](#2-introduction)  
3. [Transaction Set Overview](#3-transaction-set-overview)  
4. [Hierarchical Structure](#4-hierarchical-structure)  
5. [Loop Definitions](#5-loop-definitions)  
6. [Segment Detail Specifications](#6-segment-detail-specifications)  
7. [Data Mapping Logic](#7-data-mapping-logic)  
8. [Business Rules & Validation](#8-business-rules--validation)  
9. [Error Handling & Exceptions](#9-error-handling--exceptions)  
10. [Implementation Notes](#10-implementation-notes)  
11. [Appendices](#appendices)  

---

# 1. COVER INFORMATION

| Field | Value |
|-------|-------|
| **Transaction Title** | Purchase Order |
| **Transaction Set ID** | 850 |
| **Functional Group ID** | PO |
| **Version/Release** | 004010 |
| **Standard** | ANSI ASC X12 |
| **Partner** | Walmart |
| **Implementation Level** | Full compliance with X12 004010 |
| **Processing Mode** | Outbound (Flat File → EDI850) |
| **Mapper Version** | 5.0 (TIBCO BW) |

---

# 2. INTRODUCTION

## Purpose

The WALMART 850 Purchase Order transaction is used to communicate purchase order details from internal business systems to Walmart.

## Business Context

- **Sender:** Internal Enterprise System  
- **Receiver:** Walmart EDI Gateway  
- **Transaction Type:** Outbound Purchase Order  
- **Processing:** Flat File transformed to X12 850  
- **Frequency:** As required by business process  

## When to Use

- Submit purchase orders to Walmart  
- Communicate order modifications  
- Transmit line item quantities and pricing  
- Provide shipping information  

## When NOT to Use

- 855 – Order Acknowledgment  
- 810 – Invoice  
- 856 – Advance Ship Notice  
- 820 – Remittance Advice  

---

# 3. TRANSACTION SET OVERVIEW

| Aspect | Details |
|--------|---------|
| Segment Type | Transaction Set |
| Functional Group | PO |
| Transaction Set ID | 850 |
| Version | 004010 |
| Purpose | Purchase Order Transmission |

## Document Flow

```
Internal System
      ↓
Flat File (WALMRT_FF_Format.txt)
      ↓
TIBCO Mapper (WALMRT_850_Outbound.map)
      ↓
X12 850 Message
      ↓
Walmart EDI Gateway
```

---

# 4. HIERARCHICAL STRUCTURE

## 4.1 Heading Section

| Pos | Segment | Req | Max | Description |
|-----|---------|-----|-----|-------------|
| 010 | ST | M | 1 | Transaction Header |
| 020 | BEG | M | 1 | Beginning Segment |
| 040 | REF | O | 12 | Vendor Reference |
| 100 | N1_LOOP | O | 200 | Party Identification |

## 4.2 Detail Section (PO1 Loop)

| Pos | Segment | Req | Max | Description |
|-----|---------|-----|-----|-------------|
| 200 | PO1_LOOP | M | 100000 | Line Items |
| 210 | PO1 | M | 1 | Baseline Item Data |

## 4.3 Summary Section

| Pos | Segment | Req | Max | Description |
|-----|---------|-----|-----|-------------|
| 300 | CTT | M | 1 | Line Count |
| 320 | SE | M | 1 | Trailer |

---

# 5. LOOP DEFINITIONS

## 5.1 N1_LOOP

- Level: Heading  
- Repeat: 0–200  
- Purpose: Identify Ship-To party  

**Example:**
```
N1*ST*WALMART LOCATION*92*5003100001
```

---

## 5.2 PO1_LOOP

- Level: Detail  
- Repeat: 1–100,000  
- Purpose: Line item detail  

**Example:**
```
PO1*001*100*EA*12.50*UP*012000012345
```

---

# 6. SEGMENT DETAIL SPECIFICATIONS

## 6.1 ST – Transaction Set Header

| Element | Req | Description |
|---------|-----|-------------|
| ST01 | M | Must equal "850" |
| ST02 | M | Control number |

**Example:**
```
ST*850*0001
```

---

## 6.2 BEG – Beginning Segment

| Element | Req | Description |
|---------|-----|-------------|
| BEG01 | M | Must equal "00" |
| BEG02 | M | PO Type |
| BEG03 | M | PO Number |
| BEG05 | M | Date YYYYMMDD |

**Example:**
```
BEG*00*NE*PO-2026-12345*20260226
```

---

## 6.3 REF – Vendor Reference

| Element | Req | Description |
|---------|-----|-------------|
| REF01 | M | "IA" |
| REF02 | M | Vendor Number |

**Example:**
```
REF*IA*VENDOR-12345
```

---

## 6.4 N1 – Ship To

| Element | Req | Description |
|---------|-----|-------------|
| N101 | M | ST |
| N102 | O | Ship-To Name |
| N103 | O | 92 |
| N104 | O | Location Code |

**Example:**
```
N1*ST*WALMART #1234*92*5001234000
```

---

## 6.5 PO1 – Line Item

| Element | Req | Description |
|---------|-----|-------------|
| PO101 | M | Line Number |
| PO102 | M | Quantity |
| PO103 | M | UOM |
| PO104 | M | Unit Price |
| PO106 | O | UP |
| PO107 | O | UPC |

**Example:**
```
PO1*001*100*EA*12.50*UP*012000012345
```

---

## 6.6 CTT – Line Count

| Element | Req | Description |
|---------|-----|-------------|
| CTT01 | M | Total PO1 count |

**Example:**
```
CTT*3
```

---

## 6.7 SE – Trailer

| Element | Req | Description |
|---------|-----|-------------|
| SE01 | M | Segment Count |
| SE02 | M | Must match ST02 |

**Example:**
```
SE*12*0001
```

---

# 7. DATA MAPPING LOGIC

| Source | Target | Rule |
|--------|--------|------|
| Constant | ST01 | "850" |
| OrderType | BEG02 | Direct |
| PONumber | BEG03 | Direct |
| OrderDate | BEG05 | Substring(1,8) |
| VendorNumber | REF02 | Direct |
| ShipToName | N102 | Direct |
| ShipToCode | N104 | Direct |
| LineNumber | PO101 | Direct |
| Quantity | PO102 | Direct |
| UOM | PO103 | Direct |
| UnitPrice | PO104 | Direct |
| UPC | PO107 | Direct |
| COUNT(DTL) | CTT01 | Count |

---

# 8. BUSINESS RULES & VALIDATION

- ST01 must equal 850  
- BEG05 must be YYYYMMDD  
- PO102 > 0  
- CTT01 must match number of PO1 segments  
- SE02 must equal ST02  

---

# 9. ERROR HANDLING

## Critical Errors (Reject Transaction)

- Missing PO number  
- Invalid date format  
- Line count mismatch  
- ST/SE control mismatch  

## Warning Errors

- Past order date  
- Non-standard UOM  

---

# 10. IMPLEMENTATION NOTES

## Flat File Input Format

```
HDR|PONumber|PODate|VendorNumber|Dept|Currency|ShipDate|Carrier
N1|EntityCode|Name|Code
LIN|LineNo|UPC|Qty|UOM|UnitPrice|Description
SAC|LineNo|ChargeCode|Amount
END|TotalLines
```

## Output Schema

- X12_850_4010.xsd  
- Root: X12_850_004010  

---

# APPENDICES

## Appendix A – UOM Codes

| Code | Description |
|------|-------------|
| EA | Each |
| CS | Case |
| PLT | Pallet |

---

## Appendix B – Sample Complete 850

```
ST*850*0001
BEG*00*NE*PO-2026-001234*20260226
REF*IA*VENDOR-99999
N1*ST*WALMART #1234*92*5001234000
PO1*001*100*EA*12.50*UP*012000012345
PO1*002*250*CS*45.00*UP*012000054321
PO1*003*50*PLT*1200.00*UP*012000067890
CTT*3
SE*9*0001
```

---

**END OF DOCUMENT**

Last Updated: February 26, 2026  
Classification: Implementation Documentation  