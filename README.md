# Thermal Observation Instrument

**Thermal observations with their evidence intact.**

ThermalLink connects thermal and environmental observations to the asset, place, procedure, instrument, calibration, and conditions that make them useful. Its starting point is vendor-independent inspection evidence, suitable for HVAC, building envelopes, process equipment, cold-chain checks, and electrical inspection workflows.

Original radiometric sources remain attached to their observations. A colour palette image is a visual reference, never a temperature measurement.

## Where this fits

**Notation Link** is one retrofit-instrument connectivity family. Keep useful equipment, own your data, add capability.

| Product | Connection |
| --- | --- |
| GaugeLink | Gauge → QC/metrology inspection record |
| [MachineLink](https://github.com/atomtrapping/Notation-MachineLink) | Instrument or machine → synchronized data record |
| [ThermalLink](https://github.com/atomtrapping/Notations-ThermalLink) | Thermal instrument → asset inspection |
| [FieldLink](https://github.com/atomtrapping/Notations-FieldLink) | Measurement/location → spatial asset |

[Notation Engineering Terminal (NET)](https://github.com/atomtrapping/Notations-Engineering-Terminal) is the common computational and evidence substrate. Link adapters preserve acquisition context; NET owns evidence identities, retention, validation, and downstream workspaces. These projects do not introduce another computation engine, evidence store, or proof authority. ConditionLink is a future family direction, not an implemented product here.

## First build

- Record contact-temperature observations with explicit units and timestamps
- Preserve asset/location/procedure/instrument/calibration/environment context
- Retain original radiometric files as opaque evidence without inventing decoding or camera accuracy
- Keep images, observations, comparisons, and qualified conclusions distinct

An offline Python core and CLI are being developed in the initial draft pull request. This main-branch landing page establishes the product and safety boundaries; it does not claim a shipped hardware integration.

## Honest instrument states

Connection, data availability, and procedure qualification are independent. A file that parses successfully does not establish a physical connection, trustworthy calibration, sufficient uncertainty, procedural fitness, or permission to control equipment. Physical hardware is unverified in the first build. Synthetic examples must remain labelled synthetic.

## Interface direction

A retro-digital instrument character with clear hierarchy, restrained colour, readable units, and visible uncertainty. Dashplate is the future presentation surface where it earns its place; no decorative dashboard is required to establish the acquisition contract.

## Development boundaries

Only newly authored public code and synthetic fixtures belong in this repository. Private instrument profiles, customer captures, credentials, and GaugeLink implementation details must stay out. No software license has been selected yet; public visibility alone is not a license grant.
