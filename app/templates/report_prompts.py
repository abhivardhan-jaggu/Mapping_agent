"""
System prompts and user-prompt templates for the EDI Mapping Agent nodes.

The three analysis agents each extract structured data from their
respective file.  The report agent then merges those extractions into
a professional EDI Implementation Guide matching the format defined
in  app/static/sample_850_guide.md.

The final report is generated in TWO passes to stay within model
output-token limits and to respect Groq rate limits:
  Pass 1 → Sections 1-6  (structure & segments)
  Pass 2 → Sections 7-11 + Appendices  (mapping logic & rules)
"""

# ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
# 1.  INPUT SCHEMA ANALYSIS  (Flat-file or XML schema)
# ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

INPUT_SCHEMA_SYSTEM = (
    "You are an expert EDI / data-integration analyst specialising in "
    "input schemas (flat-file layouts, XML schemas, CSV definitions). "
    "Your job is to extract a precise, structured canonical model from "
    "the source file so it can be used to produce an EDI Implementation Guide."
)

INPUT_SCHEMA_USER = """\
Analyse the INPUT schema below and extract:

1. **Record / Segment types** – list every record type (e.g. HDR, DTL, N1, SAC, END).
2. **Field inventory** – for each record type produce a table:
   | Field Name | Position / Order | Data Type | Max Length | Required | Description |
3. **Hierarchy** – explain parent-child or header-detail-summary relationships.
4. **Delimiter / format** – state the field separator, record separator, encoding.
5. **Business rules** – note any constraints, enumerations, or validation rules
   stated or implied by the schema.

Return your answer as structured Markdown with tables.

--- INPUT SCHEMA START ---
{content}
--- INPUT SCHEMA END ---
"""

# ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
# 2.  OUTPUT SCHEMA ANALYSIS  (X12 / EDIFACT XSD)
# ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

OUTPUT_SCHEMA_SYSTEM = (
    "You are an expert EDI / data-integration analyst specialising in "
    "X12 and EDIFACT output schemas (XSD files). Your job is to extract "
    "a precise segment hierarchy and element-level specification that can "
    "be used to produce an EDI Implementation Guide."
)

OUTPUT_SCHEMA_USER = """\
Analyse the OUTPUT schema (XSD) below and extract:

1. **Transaction Set metadata** – Transaction Set ID, version/release,
   functional group identifier, standard (e.g. ANSI ASC X12).
2. **Segment hierarchy** – produce a table for each section
   (Header, Detail, Summary) with columns:
   | Pos | Segment ID | Description | Required (M/O) | Max Occurs |
   Mark loop segments clearly (e.g. N1_LOOP, PO1_LOOP).
3. **Loop definitions** – for each loop describe: level (Header/Detail/Summary),
   min/max occurrences, purpose, and which segments it contains.
4. **Segment detail specifications** – for the key segments
   (ST, BEG, REF, N1, PO1, CTT, SE, etc.) list each element:
   | Element ID | Required (M/O) | Data Type | Min/Max Length | Description |
5. **Validation rules** – note any enumeration constraints, cross-field rules,
   or requirements (e.g. SE02 must equal ST02).

Return your answer as structured Markdown with tables.

--- OUTPUT SCHEMA START ---
{content}
--- OUTPUT SCHEMA END ---
"""

# ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
# 3.  MAPPING SPECIFICATION ANALYSIS  (.map XML)
# ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

MAP_FILE_SYSTEM = (
    "You are an expert EDI / data-integration analyst specialising in "
    "mapping specifications (TIBCO, BizTalk, or similar .map XML files). "
    "Your job is to extract every source-to-target mapping rule, "
    "transformation, looping instruction, and constant so it can be used "
    "to produce an EDI Implementation Guide."
)

MAP_FILE_USER = """\
Analyse the following chunk of the mapping specification document.

For every mapping you find, extract and present in a table:
| Source Field | Target Field | Transformation | Mapping Type | Notes |

Use these Mapping Type conventions:
- **Constant(value)** – if the target is set to a hard-coded value.
- **Copy** – if the source is copied directly (xpath copy / direct move).
- **Function(name)** – if a function call transforms the value
  (e.g. substring, concatenation, date-format).
- **Loop Mapping** – if the mapping occurs inside a repeat / for-each loop.
- **Aggregation** – if the value is an aggregate (count, sum, etc.).

Also extract:
1. **Loop / repeat structures** – which source record drives which target loop
   (e.g. DTL records → PO1_LOOP).  State the loop level (Header / Detail / Summary).
2. **Conditional logic** – any if/else, qualifier checks, or filters.
3. **Constants / defaults** – every hard-coded value and where it is used.
4. **Dependencies** – any cross-field or cross-segment dependencies.

Chunk {chunk_idx} of {total_chunks}:
--- MAP CHUNK START ---
{content}
--- MAP CHUNK END ---

Return your answer as structured Markdown with tables.
"""

# ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
# 4.  REPORT GENERATION — SHARED SYSTEM PROMPT
# ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

REPORT_SYSTEM = """\
You are an expert EDI Implementation Guide Generator.

You are given the following artifacts for an EDI transaction:

1. Mapping Definition (.map XML)
2. Input Schema (Flatfile or XML schema)
3. Output Schema (X12/EDIFACT XSD)
4. Extracted Mapping Data (source, target, transformation)
5. Extracted Schema Segment Structure
6. Extracted Flatfile Layout

Your task is to generate a professional, structured EDI Implementation Guide.

Important Rules:
- Do NOT invent fields that are not present in extracted data.
- Do NOT generate code.
- Do NOT assume ISA/GS envelope unless provided.
- Only use the extracted canonical model data.
- Output must be structured Markdown.
- Be professional and precise.
"""

# ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
# 4a.  REPORT PASS 1 — Sections 1-6
#      (Cover, Intro, Overview, Hierarchy, Loops, Segment Details)
# ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

REPORT_USER_PART1 = """\
Using the three analysis sections given below, generate **Part 1** of
an EDI Implementation Guide (sections 1 through 6).

Start the document with a title block and table of contents, then produce
ONLY sections 1-6, described below.  Do NOT generate sections 7-11 — those
will be produced in a separate pass.

──────────────────────────────────────────
TITLE BLOCK (generate at the very top):

# [PARTNER] [TRANSACTION_ID] [TRANSACTION_NAME]
# EDI IMPLEMENTATION GUIDE

**Version:** (derive from schema)
**Transaction Set:** (ID – Name)
**Functional Group:** (derive from schema)
**Generated Date:** {generated_date}
**Author:** Auto-Generated from EDI Analysis
**Target Partner:** (derive from mapping/filenames)

──────────────────────────────────────────
# TABLE OF CONTENTS
(numbered list with anchor links to ALL 11 sections + Appendices,
 even though only 1-6 are generated in this pass)

1. Cover Information
2. Introduction
3. Transaction Set Overview
4. Hierarchical Structure
5. Loop Definitions
6. Segment Detail Specifications
7. Data Mapping Logic
8. Business Rules & Validation
9. Error Handling & Exceptions
10. Implementation Notes
11. Appendices

──────────────────────────────────────────
# 1. COVER INFORMATION
A table with: Transaction Title, Transaction Set ID, Functional Group ID,
Version/Release, Standard, Partner, Implementation Level, Processing Mode,
Mapper Version.

──────────────────────────────────────────
# 2. INTRODUCTION
## Purpose – what the transaction is for.
## Business Context – Sender, Receiver, Transaction Type, Processing,
   Frequency.
## When to Use – bullet list of applicable scenarios.
## When NOT to Use – list related transaction sets that are NOT this one.

──────────────────────────────────────────
# 3. TRANSACTION SET OVERVIEW
Table with Segment Type, Functional Group, Transaction Set ID, Version,
Purpose.
Include a **Document Flow** diagram (text-based) showing the processing
pipeline from internal system through the mapper to the EDI gateway.

──────────────────────────────────────────
# 4. HIERARCHICAL STRUCTURE
Separate sub-sections for Heading, Detail, and Summary.
For each, produce a table:
| Pos | Segment | Req | Max | Description |

──────────────────────────────────────────
# 5. LOOP DEFINITIONS
For each loop (e.g. N1_LOOP, PO1_LOOP) create a sub-section with:
- Level (Header / Detail / Summary)
- Repeat range
- Purpose
- Example EDI segment line

──────────────────────────────────────────
# 6. SEGMENT DETAIL SPECIFICATIONS
For every key segment (ST, BEG, REF, N1, PO1, CTT, SE, etc.) create a
sub-section with:
- A table: | Element | Req | Description |
- An **Example** EDI line.

──────────────────────────────────────────

Below are the three analysis data-sets.  Use ONLY this data.

━━━  INPUT SCHEMA ANALYSIS  ━━━
{input_analysis}

━━━  OUTPUT SCHEMA ANALYSIS  ━━━
{output_analysis}

━━━  MAPPING SPECIFICATION ANALYSIS  ━━━
{map_analysis}
"""

# ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
# 4b.  REPORT PASS 2 — Sections 7-11 + Appendices
#      (Mapping Logic, Rules, Errors, Impl Notes, Appendices)
# ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

REPORT_USER_PART2 = """\
You are continuing the EDI Implementation Guide.  Sections 1-6 have
already been generated.

Now generate **Part 2** — sections 7 through 11, plus Appendices.
Start your output directly with "# 7. DATA MAPPING LOGIC".

──────────────────────────────────────────
# 7. DATA MAPPING LOGIC
One consolidated mapping table:
| Source | Target | Rule |
Use these conventions:
  Constant → "value"
  Direct copy → Direct
  Function → Function_name(args)
  Loop mapping → mark appropriately
  Aggregation → Count / Sum etc.

──────────────────────────────────────────
# 8. BUSINESS RULES & VALIDATION
Bullet list of all validation rules (cross-field, enumeration, format).

──────────────────────────────────────────
# 9. ERROR HANDLING & EXCEPTIONS
Sub-sections for **Critical Errors (Reject Transaction)** and
**Warning Errors**.

──────────────────────────────────────────
# 10. IMPLEMENTATION NOTES
## Flat File Input Format – show the record layout.
## Output Schema – name and root element.
## Technical notes – transformation logic summary, dependency notes,
   required segments enforcement, mapping assumptions.

──────────────────────────────────────────
# APPENDICES
## Appendix A – Code tables (UOM codes, qualifier codes, etc.)
## Appendix B – Sample complete EDI transaction.

End with: **END OF DOCUMENT**, Last Updated date, Classification line.

──────────────────────────────────────────

Below is the analysis data to use for producing sections 7-11.
Use ONLY this data — do NOT invent fields or values.

━━━  INPUT SCHEMA ANALYSIS  ━━━
{input_analysis}

━━━  MAPPING SPECIFICATION ANALYSIS  ━━━
{map_analysis}
"""
