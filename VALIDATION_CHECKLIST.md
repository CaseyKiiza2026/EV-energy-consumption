# EV Energy Consumption — Automated Validation Checklist

**Dataset:** KU Leuven BEV Energy Dynamics Dataset  
**Scope:** All 1,396 driving-session files  
**Objective:** Produce one validated row per driving session for pre-journey net energy consumption prediction.  
**Status:** Living document — update as new validation requirements are identified.

## Validation checklist

Check each item only after its automated check and handling rule have been implemented and tested.

| ID | Done | Validation check | What to detect | Handling rule |
|---|---|---|---|---|
| 01 | ☐ | Counter decreases or resets | Negative changes in total discharge or regenerative energy counters | Pending; flag for review |
| 02 | ☐ | Missing values | Unexpected missing readings versus normal feature-specific sampling gaps | Pending; flag unexpected gaps |
| 03 | ☐ | Missing timestamps | Unexpected gaps or missing timestamp values | Pending; flag for review |
| 04 | ☐ | Duplicate timestamps | Repeated observation times within a session | Pending; flag for review |
| 05 | ☐ | Chronological ordering | Timestamps out of sequence | Pending; flag for review |
| 06 | ☐ | Sampling frequency | Irregular intervals relative to the expected frequency of each signal | Pending; flag unexpected intervals |
| 07 | ☐ | Session boundary coverage | Energy readings that do not cover the start or end of the session | Pending; quantify uncovered time |
| 08 | ☐ | External charging | Plug-in charging within a driving session | Pending; flag mixed sessions |
| 09 | ☐ | Abnormal energy consumption | Implausible energy values or sudden counter jumps | Pending; establish thresholds |
| 10 | ☐ | Energy consistency | Differences between energy counters and voltage/current estimates | Pending; establish comparison method and tolerance |
| 11 | ☐ | Distance consistency | Disagreement between GPS, odometer and speed-based distance | Pending; establish tolerance |
| 12 | ☐ | Invalid GPS coordinates | Missing or out-of-range coordinates and implausible location jumps | Pending; flag for review |
| 13 | ☐ | Invalid speed readings | Negative or implausible speeds | Pending; establish thresholds |
| 14 | ☐ | Invalid SOC readings | State of charge outside 0–100% | Pending; flag for review |
| 15 | ☐ | Abnormal temperature readings | Physically implausible temperatures | Pending; establish thresholds |
| 16 | ☐ | Duplicate driving sessions | Multiple files representing the same journey | Pending; establish duplicate criteria |

## Current reference findings — Drive 1

**File:** `BEV1_2024-07-24_drive1.csv`

| Check | Observed result |
|---|---|
| Session sampling | 1 second; no timestamp gaps or duplicates observed |
| Total discharge counter | 2,498 valid readings; no decreases observed; full timestamp coverage |
| Regenerative energy counter | 208 valid readings; no decreases observed; first 1 second and last 12 seconds uncovered |

These findings apply only to Drive 1. They do not establish that the automated checks have been implemented or that the remaining sessions pass.

## Handling principle

Flag problematic sessions before accepting them into the processed dataset. Do not automatically correct, impute or delete observations until the handling rule has been agreed and validated. Test the pipeline on representative sessions, including known external charging data, and review flagged cases.

## Change log

| Version | Change |
|---|---|
| 1.0 | Initial 16 validation requirements recorded. Automated checks and handling rules pending. |

When a new requirement is identified, append a row with the next ID and record the change here. Update the handling rule and mark the check complete when implementation and testing are finished.
