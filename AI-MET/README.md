# AI-MET

**AI-Enabled Micrometeorological Observation, Land–Atmosphere Exchange and Precision Agriculture Intelligence Platform**

AI-MET is an independent research and engineering initiative to develop a modular environmental observation and data platform combining micrometeorological instrumentation, embedded systems, Internet of Things (IoT), scientific data engineering and artificial intelligence.

The initiative is intended to investigate exchanges of energy, water, momentum and gases between the Earth's surface and the atmosphere. Its two principal research applications are:

1. **Numerical weather prediction and atmospheric research** — use ground-based observations and surface-flux measurements to investigate and evaluate land-surface and atmospheric modelling systems, including the Weather Research and Forecasting (WRF) model.
2. **Precision agriculture and environmental intelligence** — integrate atmospheric, soil and vegetation observations to support evapotranspiration analysis, crop-water stress assessment, soil-water modelling and irrigation decision support.

> **Project positioning:** AI-MET is an independent personal research and engineering initiative. It is not represented as an approved project of Obafemi Awolowo University, any other university, research group or meteorological station. Any mentorship, collaboration or institutional participation would require separate agreement.

## Current status

**Concept and technical-planning stage.** This repository section documents the proposed research scope, system architecture and development roadmap. It does not claim that the proposed sensor network, eddy-covariance installation, AI models, WRF evaluation workflow or agricultural decision-support system has already been deployed or validated.

The proposed initial development programme is 12 months. The sequence and pace of implementation remain subject to scientific guidance, resource availability, instrument availability, feasibility and field-site selection.

## Scientific focus

The initiative is centred on land–surface and atmosphere exchanges:

- **Energy:** surface energy balance and the partitioning of available energy.
- **Mass:** water vapour, carbon dioxide and other relevant gases; aerosols and particles where appropriate.
- **Momentum:** wind velocity, turbulence, surface drag, vertical momentum transport and atmospheric mixing.

A simplified surface energy balance used as a starting point is:

\[
R_n = H + LE + G
\]

where \(R_n\) is net radiation, \(H\) is sensible heat flux, \(LE\) is latent heat flux and \(G\) is ground heat flux. Storage and advection terms may also be necessary, depending on the measurement setting.

## Proposed measurement domains

| Domain | Proposed observations and instruments |
|---|---|
| Atmospheric | Air temperature, relative humidity, wind speed and direction, atmospheric pressure, rainfall and solar radiation |
| Soil and land surface | Soil moisture, soil temperature, electrical conductivity, pH where necessary, and soil heat flux |
| Radiation and vegetation | Net radiation, photosynthetically active radiation (PAR), canopy temperature and leaf wetness |
| Micrometeorological fluxes | Three-dimensional sonic anemometry, fast-response gas analysis and dedicated high-frequency data acquisition |

The specialised flux subsystem is intended to use synchronised, high-frequency measurements and appropriate calibration and quality-control procedures. It is not intended to route all high-frequency flux acquisition through a conventional microcontroller.

## Proposed system architecture

The system is planned as five modular layers:

1. **Environmental sensing** — weather, soil, radiation, vegetation and flux instruments.
2. **Embedded acquisition** — STM32-based sensor nodes, industrial interfaces and specialised scientific data acquisition.
3. **Communication** — RS-485, Modbus, SDI-12, LoRaWAN, Ethernet and cellular communication, selected according to deployment needs.
4. **Data infrastructure** — Linux edge computing, messaging, structured databases and cloud storage.
5. **Intelligence** — Python-based scientific processing, AI/ML, modelling and visualisation.

Technologies under consideration include embedded C, FreeRTOS where appropriate, Linux, MQTT, PostgreSQL/TimescaleDB, React, Grafana, PyTorch, Scikit-learn and WRF. These are candidate technologies, not final procurement or implementation decisions.

## AI and scientific data applications

AI is intended to complement—not replace—scientific measurement and established physical methods. Proposed work includes:

- Sensor diagnostics for drift, malfunction, abnormal readings, missing data and communication failures.
- Evapotranspiration estimation, using physical approaches such as FAO Penman–Monteith as a baseline for model development and validation.
- Crop-water stress assessment using soil moisture, canopy temperature and atmospheric conditions.
- Prediction of selected environmental variables.
- Processing, analysis and visualisation of micrometeorological flux data.
- Hybrid physics–AI modelling with attention to scientific interpretability.

## Development roadmap

The proposal describes five phases:

1. Scientific definition and technical design.
2. Initial environmental monitoring prototype.
3. AI and environmental data platform.
4. Advanced micrometeorological measurements.
5. Scientific modelling and validation.

See [the development roadmap](docs/development-roadmap.md) for the proposed activities and outputs.

## Documentation

- [Project charter and research scope](docs/project-charter.md)
- [Proposed system architecture](docs/system-architecture.md)
- [Research applications and AI integration](docs/research-applications.md)
- [Development roadmap](docs/development-roadmap.md)
- [Scientific measurement notes](docs/scientific-measurement-notes.md)
- [Implementation status and boundaries](docs/implementation-status.md)

## Engineering principles

- **Scientific validity first:** measurement choices, experimental design and data interpretation must be grounded in micrometeorological methods.
- **Modular development:** sensor, firmware, communications, data and analytics components should be testable independently.
- **Human and scientific oversight:** AI outputs require appropriate validation and should not be treated as scientific truth by default.
- **Traceable data quality:** preserve metadata, quality flags, calibration information and processing provenance as the implementation evolves.
- **Incremental delivery:** develop a functional environmental-monitoring prototype before attempting the specialised flux subsystem.
- **Honest project status:** distinguish proposed, under-development, tested, field-validated and operational capabilities.

## Collaboration and guidance

The initiative is open to scientific mentorship, technical review, research guidance and potential collaboration. No supervisory, institutional or collaboration commitment is assumed. The research scope is expected to be refined through expert feedback before significant equipment procurement or field deployment.

## Repository structure

This directory is the documentation home for the AI-MET initiative. It is kept separate from the historical OAU-MAT prototype files elsewhere in this repository. The presence of the older OAU-MAT code does not mean that it implements or validates the AI-MET design.

## Project status vocabulary

Use these terms consistently in future issues and documentation:

- **Proposed:** described in the concept or technical plan.
- **In development:** implementation work has started.
- **Tested:** passed documented software or bench tests.
- **Field-validated:** evaluated against suitable field measurements or reference instruments.
- **Operational:** deployed and operating in its intended setting.

Do not label a capability as tested, field-validated or operational without evidence.
