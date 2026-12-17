# Proposed AI-MET System Architecture

## 1. Architecture overview

AI-MET is proposed as a modular environmental observation and scientific data platform. The architecture is organised into five layers, from physical measurements to scientific analysis and visualisation.

| Layer | Proposed components | Main responsibility |
|---|---|---|
| Environmental sensing | Weather, soil, radiation, vegetation and flux instruments | Measure environmental variables |
| Embedded acquisition | STM32-based nodes, industrial interfaces and specialised scientific DAQ | Acquire and time-stamp measurements |
| Communication | RS-485, Modbus, SDI-12, LoRaWAN, Ethernet and 4G/cellular | Transfer observations between field nodes, gateways and services |
| Data infrastructure | Linux edge gateway, MQTT, databases and cloud storage | Receive, store, organise and serve observations |
| Intelligence | Python, scientific models, AI/ML and visualisation | Quality monitoring, analysis, prediction and user-facing products |

All components are proposed design elements. Final selections depend on measurement requirements, site conditions, cost, power, communications coverage, data volume and scientific review.

## 2. Environmental sensing layer

### 2.1 Atmospheric monitoring

Proposed observations and instruments:

- Air temperature.
- Relative humidity.
- Wind speed and wind direction.
- Atmospheric pressure.
- Rainfall.
- Solar radiation using pyranometers.

These observations are intended to support atmospheric analysis, environmental monitoring and reference evapotranspiration calculations.

### 2.2 Soil and land-surface monitoring

Proposed instruments:

- Soil moisture sensors.
- Soil temperature probes.
- Soil electrical conductivity sensors.
- Soil pH sensors where necessary.
- Soil heat-flux plates.

Multiple measurement depths may be selected based on the soil profile and intended agricultural application.

### 2.3 Radiation and vegetation monitoring

Proposed instruments:

- Net radiometers.
- Photosynthetically Active Radiation (PAR) sensors.
- Infrared canopy-temperature sensors.
- Leaf-wetness sensors.
- Other suitable vegetation-monitoring instruments.

These measurements are intended to support investigation of surface radiation, crop conditions, evapotranspiration and vegetation responses.

### 2.4 Micrometeorological flux measurement

The specialised research subsystem is proposed to include:

- A three-dimensional sonic anemometer.
- A fast-response infrared gas analyser for carbon dioxide and water vapour.
- Dedicated high-frequency data-acquisition equipment.
- Instrument synchronisation and supporting calibration equipment.

The subsystem is intended to support analysis of sensible heat flux, latent heat flux, momentum flux, carbon-dioxide exchange and atmospheric turbulence. Acquisition and processing procedures must follow appropriate scientific protocols.

**Acquisition boundary:** the proposal calls for a dedicated scientific data-acquisition system for high-frequency flux measurements. The design should not assume that all flux measurements can be processed through a conventional microcontroller-based sensor node.

## 3. Embedded acquisition layer

The proposed engineering infrastructure includes:

- STM32-based environmental sensor acquisition systems.
- Industrial sensor interfaces.
- RS-485 and Modbus communication.
- SDI-12 integration.
- Distributed sensor nodes.
- Local data storage.
- Solar-powered installations where appropriate.
- Wireless and cellular communications.

The selection of controllers, interfaces, sampling rates and power systems should follow the requirements of each instrument and measurement domain.

## 4. Communication layer

Candidate communication technologies listed in the proposal include:

- RS-485.
- Modbus.
- SDI-12.
- LoRaWAN.
- Ethernet.
- 4G/cellular connectivity.

The final communication topology is not yet fixed. It should account for cable distances, power consumption, network availability, data volume, latency, reliability and the operating environment.

## 5. Data infrastructure layer

The proposed infrastructure includes:

- Linux-based edge computing.
- MQTT messaging.
- Structured databases, including PostgreSQL and TimescaleDB as candidates.
- Local buffering and storage.
- Cloud storage and remote access where appropriate.

A future implementation should define a documented data contract for each observation, including variable name, value, unit, timestamp, sensor identity, station/site metadata and quality information. This is an engineering recommendation for implementation; the proposal does not yet prescribe a final schema.

## 6. Intelligence and presentation layer

Technologies under consideration include:

- Python and scientific computing libraries.
- Scikit-learn and PyTorch.
- WRF for atmospheric modelling.
- React and Grafana for visualisation.

Proposed processing capabilities include sensor diagnostics, evapotranspiration estimation, soil-water analysis, environmental forecasting, flux processing and hybrid physics–AI modelling.

## 7. Data and quality principles

The future platform should maintain:

- Timestamp consistency and documented time conventions.
- Sensor and station metadata.
- Measurement units and conversion records.
- Calibration and maintenance history.
- Explicit missing-data and quality flags.
- Traceable processing steps and model versions.
- Separation between raw observations and derived products.

These are recommended engineering controls to support the scientific aims of the proposal; they remain to be designed and implemented.

## 8. Modularity and integration

Each subsystem should be developed and tested independently before integration. Interfaces between sensing, acquisition, communication, storage and analytics should be documented.

The architecture should support gradual expansion from an initial environmental monitoring prototype to specialised high-frequency flux measurements and research modelling workflows.

## 9. Open design decisions

The proposal intentionally leaves several matters for further scientific and technical review:

- Initial field site and experimental conditions.
- Sensor models, accuracy requirements and procurement choices.
- Instrument heights, placement and measurement geometry.
- Sampling rates and synchronisation details.
- Eddy-covariance instrument configuration and processing methodology.
- Power budgets and communications topology.
- Database schema and API contracts.
- WRF configuration and model evaluation protocol.
- Validation datasets and reference instruments.

These decisions should not be treated as final until reviewed against the selected research questions and site requirements.
