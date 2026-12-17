# AI-MET Implementation Status

## Status at this documentation update

**Overall AI-MET status: Concept and technical-planning stage.**

This directory establishes the documentation structure for the proposed AI-MET research initiative. It does not contain evidence of a deployed environmental station network or a commissioned micrometeorological flux system.

## Status classification

| Capability | Status in the proposal | Evidence required before claiming completion |
|---|---|---|
| Scientific research scope | Proposed | Reviewed and agreed research questions and methods |
| Atmospheric sensor network | Proposed | Installed instruments, acquisition records and test evidence |
| Soil and land-surface monitoring | Proposed | Installed sensors, site metadata and verified observations |
| Radiation and vegetation monitoring | Proposed | Instrument integration and measurement checks |
| Eddy-covariance flux subsystem | Proposed | Commissioning, synchronisation, calibration and quality-control records |
| Embedded acquisition nodes | Proposed | Firmware, interface tests and bench/field test records |
| Communications and edge infrastructure | Proposed | Verified data transfer, buffering and reliability tests |
| Environmental data platform | Proposed | Running services, documented schema and ingestion tests |
| AI sensor diagnostics | Proposed | Implemented methods and evaluation evidence |
| Evapotranspiration prediction | Proposed | Baseline comparison and validation against suitable observations |
| Crop-water stress assessment | Proposed | Field evidence and suitable validation methodology |
| WRF model evaluation | Proposed research application | Reproducible model configuration and observation/model comparisons |
| Precision-agriculture decision support | Proposed | Validated decision logic and documented limitations |

## Important repository boundary

The existing OAUMET directory elsewhere in this repository contains an older OAU-MAT software prototype. It is retained as historical project material. It should not be represented as implementation of the AI-MET system without a separate technical review, adaptation and evidence of integration.

The new AI-MET directory is the documentation home for the AI-MET initiative in this review branch. The current changes do not modify the existing OAU-MAT application source.

## Rules for updating project status

Use the following status terms consistently:

- **Proposed:** described in the project concept.
- **In development:** implementation has started and relevant code or hardware work exists.
- **Tested:** test procedures and results are documented.
- **Field-validated:** evaluated against suitable field measurements or reference instruments.
- **Operational:** deployed and operating in its intended setting.

A project description, diagram, mock-up or planned procurement list is not evidence that a system is operational.

## Recommended next engineering tasks

1. Confirm the first research question and a realistic initial prototype scope.
2. Review measurement priorities and scientific protocols with an appropriate micrometeorology expert.
3. Identify candidate site conditions and deployment constraints.
4. Define the initial sensor set and measurement requirements.
5. Draft a data dictionary and observation metadata standard.
6. Design and test one sensor acquisition path before expanding to a distributed network.
7. Establish reproducible ingestion, validation and storage workflows.
8. Add AI analytics only after there is a clearly described and quality-controlled dataset.
9. Plan the specialised high-frequency flux subsystem as a separate technical workstream.
10. Define independent validation methods for the WRF and precision-agriculture applications.

## Scope protection

Do not claim institutional approval, confirmed mentorship, confirmed collaboration, committed funding, field access, instrument procurement, live data feeds or validated research outputs unless those facts are separately established and documented.
