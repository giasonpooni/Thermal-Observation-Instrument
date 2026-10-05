# Notation ThermalLink

**Thermal observations with their evidence intact.**

ThermalLink connects thermal and environmental observations to the asset, place, procedure, instrument, calibration, and conditions that make them useful. Its starting point is vendor-independent inspection evidence, suitable for HVAC, building envelopes, process equipment, cold-chain checks, and electrical inspection workflows.

Original radiometric sources remain attached to their observations. A colour palette image is a visual reference, never a temperature measurement.

## Where this fits

**Notation Link** is one retrofit-instrument connectivity family. Keep useful equipment, own your data, add capability.

| Product | Connection |
| --- | --- |
| GaugeLink | Gauge → QC/metrology inspection record |
| [MachineLink](https://github.com/atomtrapping/Notations-MachineLink) | Instrument or machine → synchronized data record |
| [ThermalLink](https://github.com/atomtrapping/Notations-ThermalLink) | Thermal instrument → asset inspection |
| [FieldLink](https://github.com/atomtrapping/Notations-FieldLink) | Measurement/location → spatial asset |

[Notation Engineering Terminal (NET)](https://github.com/atomtrapping/Notations-Engineering-Terminal) is the common computational and evidence substrate. Link adapters preserve acquisition context; NET owns evidence identities, retention, validation, and downstream workspaces. These projects do not introduce another computation engine, evidence store, or proof authority. ConditionLink is a future family direction, not an implemented product here.

## Working offline v0

The Python 3.11+ core and CLI ingest recorded files. No physical device, camera SDK, live stream, or equipment control is implemented or verified.

- Record explicitly declared contact temperatures in `degC`, `degF`, or `K`, with timestamps and source references
- Preserve asset, location, procedure, instrument, clock, calibration, uncertainty, and environmental context
- Keep original radiometric files opaque and byte-for-byte intact
- Retain visual references without treating their colour palette as measurement data
- Validate a capture again when inspecting it or handing it to optional NET APIs

Contact values are entered or transcribed in the manifest. This release does not decode the contact source, prove a transcription matches it, extract temperatures from radiometry, or establish camera accuracy. The original manifest is retained alongside every referenced file so the declaration and its evidence can be reviewed together.

## Quick start

Install the shared public SDK and this adapter in a Python 3.11+ environment. The project dependency is pinned to the public SDK commit identified in `pyproject.toml`; no package-index release is assumed.

```sh
python -m venv .venv
. .venv/bin/activate
python -m pip install .

thermallink ingest examples/synthetic/manifest.json --output captures/synthetic.json
thermallink inspect captures/synthetic.json
```

The example is entirely synthetic. Its `.bin` file is a byte-retention fixture, not a real camera file or valid radiometry. All input files must be regular files under the manifest directory; symlink sources and path escapes are rejected. Outputs are create-only: an existing capture is never overwritten.

Expected inspection summary: `source_kind` is `simulated`, four retained sources (including the manifest), three observations, and the offline states described below. A radiometric-reference observation means only that a source is retained; it contains no decoded temperature.

For development with sibling repositories checked out, install the SDK locally first:

```sh
python -m pip install --no-deps ../machinelink
python -m pip install --no-deps .
python -m unittest discover -s tests -v
```

There are no runtime third-party dependencies beyond the shared Link SDK. Tests use the Python standard library. See [the input contract](docs/input-contract.md), [safety boundaries](docs/boundaries.md), and [NET handoff](docs/net-handoff.md).

## Honest instrument states

Connection, data availability, and procedure qualification are independent. A file that parses successfully does not establish a physical connection, trustworthy calibration, sufficient uncertainty, procedural fitness, or permission to control equipment. Physical hardware is unverified in the first build. Synthetic examples must remain labelled synthetic.

The adapter sets `connected`, `procedure_qualified`, and `physical_hardware_verified` to `false`. `data_available` reflects observation presence only. Declared calibration and procedure metadata remain declarations, not acceptance decisions.

## Interface direction

A retro-digital instrument character with clear hierarchy, restrained colour, readable units, and visible uncertainty. Dashplate is the future presentation surface where it earns its place; no decorative dashboard is required to establish the acquisition contract.

The intended company/product surface is **notations.io**; **notation.systems** is the intended technical and operational surface for Dashplate and NET. These are positioning targets, not a claim that either site is deployed or connected to this prototype.

## Hardware direction, not compatibility claims

- **Link µ:** MCU-based adapters
- **Link I/O:** MCU with optional Lattice FPGA for deterministic timing and protocol capture
- **Link Compute:** application-processor adapters

These are future hardware tiers. An FPGA does not replace transceivers, isolation, ADCs, or electrical protection. No tier, thermal camera, probe, electrical interface, or safety certification is supported by this offline build.

## Development boundaries

Only newly authored public code and synthetic fixtures belong in this repository. Private instrument profiles, customer captures, credentials, and GaugeLink implementation details must stay out. No software license has been selected yet; public visibility alone is not a license grant.
