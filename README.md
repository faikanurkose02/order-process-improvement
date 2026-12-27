Order & Stock Management — Process Improvement

An end-to-end business analyst case study comparing a hypothetical manual AS-IS order-to-dispatch process to a proposed TO-BE workflow using matched synthetic orders.

Deliverables
- [Process analysis and business rules](docs/process_analysis.md)
- [BPMN AS-IS model](docs/as_is.bpmn) and [BPMN TO-BE model](docs/to_be.bpmn)
- [Prioritized user-story backlog](docs/backlog.csv)
- [KPI comparison and recommendation](outputs/assessment.md)
- Scenario input and output CSVs, sensitivity analysis, reproducible model and tests

Run
Python 3.11+, standard library only:
```bash
python simulate.py
python -m unittest discover -s tests -v
```

Open BPMN files in a compatible BPMN modeler; GitHub renders the Mermaid process summaries. The scenario is a what-if analysis, not an actual company implementation. The predicted improvement depends on stated assumptions and is not an achieved KPI.

Portfolio provenance
AI-assisted educational case study. Review the code, assumptions, and results before presenting it. No claim of client work or real deployment is made.
