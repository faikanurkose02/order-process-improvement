# Order-to-dispatch | Business process improvement

## Problem statement and discovery
A fictional retailer manually validates incoming orders and checks stock, adding waits and rework. This case study tests a proposed workflow based on assumed timings. Interview questions for a real discovery session:
- How are orders queued and allocated? Which exceptions cause the longest waits?
- Who owns inventory accuracy, reservation failures and address correction?
- Which event timestamps are recorded? What is the agreed SLA and its exclusions?

Stakeholders: order operations (process owner), warehouse lead, customer support, product owner, engineering, QA and reporting.

## Scope and measurement
Start: order accepted into operations queue. End: dispatch confirmed. Not included: customer payment, last-mile delivery, returns or supplier replenishment optimization. SLA target for this case is dispatch within 120 minutes of intake; backorders stay in the denominator. Touch time excludes queue and supplier wait. P90 uses linearly interpolated percentiles. Time assumptions are in simulate.py.

## AS-IS
```mermaid
flowchart LR
  A((Start)) --> B[Manual entry] --> C[Manual address validation] --> D{Address valid?}
  D -- No --> E[Correct address] --> F[Wait in manual queue]
  D -- Yes --> F
  F --> G[Manual stock check] --> H{Stock available?}
  H -- No --> I[Wait for replenishment] --> J[Pick and pack]
  H -- Yes --> J
  J --> K[Manual dispatch confirmation] --> L((End))
```

## TO-BE
```mermaid
flowchart LR
  A((Start)) --> B[Capture order] --> C[Validate address automatically] --> D{Address valid?}
  D -- No --> E[Route correction exception] --> F[Automated routing queue]
  D -- Yes --> F
  F --> G[Check and reserve stock] --> H{Stock available?}
  H -- No --> I[Queue backorder until stock arrives] --> J[Pick and pack]
  H -- Yes --> J
  J --> K[Confirm dispatch] --> L((End))
```
BPMN 2.0 XML diagram files with diagram coordinates are included in docs. The Mermaid diagrams are readable summaries.

## Business rules and acceptance
| Rule | Requirement | Acceptance criterion |
|---|---|---|
| BR-01 | Validate address before picking | Invalid orders enter correction queue, then resume after validation |
| BR-02 | Reserve stock before picking | No picking when inventory is unavailable; wait for replenishment |
| BR-03 | Preserve lifecycle timestamps | Intake, validation, reservation and dispatch events are recorded |
| BR-04 | Idempotent event handling | Retrying an already-received order must not create a duplicate dispatch |
| BR-05 | Handle reservation conflict | Failure goes to exception queue; supervisor can retry after stock reconciliation |
| BR-06 | SLA monitoring | Every intake contributes to denominator, including backorders |

BR-04 and BR-05 are requirements for a future system, not implemented/tested in the timing model.

## Rollout and trade-offs
1. Baseline real timestamps for two weeks; reconcile order IDs and stock availability.
2. Prototype automated validation with an exception queue and explicit ownership.
3. Pilot at one warehouse; compare with matched or randomized operational cohorts where feasible.
4. Review SLA and quality guardrails before scaling. Stop/revert if duplicate dispatch or inventory mismatch increases.

Proposed metrics: dispatch SLA, p90 cycle time, failed reservation rate, address rework, duplicate dispatch rate. Monitor failures alongside speed.
