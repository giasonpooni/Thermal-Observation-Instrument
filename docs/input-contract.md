# Offline manifest contract

The [synthetic manifest](../examples/synthetic/manifest.json) is a complete runnable example. All examples are synthetic; substitute your own files and declarations deliberately.

## Envelope

The UTF-8 JSON manifest has exactly these fields:

- `schema`: `notation.thermal.manifest.v1`
- `capture_id`: nonempty declared identity
- `captured_at`: ISO 8601 timestamp with explicit UTC offset
- `context`: acquisition and inspection context
- `sources`: 1–31 source descriptors
- `observations`: up to 10,000 declared observations, including zero

Duplicate JSON keys, NaN, infinities, unsupported fields, and overly nested input are rejected. The manifest itself and each original source are limited to 1 MiB. The shared capture profile allows at most 4 MiB total retained bytes, including the manifest, and 8 MiB serialized JSON. The adapter does not truncate to fit these limits.

## Context

Exactly nine context fields are required:

- `instrument`, `clock`, `asset`, `location`: objects with a nonempty `id`; additional descriptive metadata is preserved
- `clock.time_scale`: explicit nonempty time scale, such as `UTC`
- `procedure`, `calibration`, `uncertainty`, `environment`: objects, or explicit `null` for unknown information
- `source_kind`: `simulated`, `recorded_observation`, or `reference`

Metadata is user-declared context. Its presence does not validate calibration, uncertainty, synchronization, environmental corrections, or procedural fitness. Unknown values should remain explicit; do not invent a calibration or uncertainty budget.

## Sources

Each descriptor has exactly `source_id`, `path`, `media_type`, and `role`.

`path` is a relative file path under the manifest directory. Absolute paths, `.` or `..` segments, empty segments, backslashes, symlinks, duplicate paths, empty files, and non-regular files are rejected. Source IDs must be unique; `__thermal_manifest__` is reserved for the retained original manifest.

The declared role is one of:

- `contact_record`: the recorded evidence from which contact values were declared/transcribed
- `original_radiometric`: an original file retained as opaque bytes; its format and radiometry are not verified
- `visual_reference`: an image or other visual reference that cannot back a temperature observation

Source IDs are local references, not NET identities. File contents are retained byte-for-byte as base64 in the common capture envelope. Media types and roles are declarations. Mislabeling a file cannot make it a valid thermal measurement, and the adapter cannot authenticate what a vendor file contains.

## Observations

Each observation has `observation_id`, `source_id`, `observed_at`, `clock_id`, and `kind`. IDs must be nonempty, observation IDs unique, sources retained, timestamps offset-aware, and clocks identical to `context.clock.id`.

For `kind: contact_temperature`, exactly two additional fields are required:

- `temperature`: a finite JSON number; booleans and numeric strings are rejected
- `unit`: exactly `degC`, `degF`, or `K`

Temperatures below absolute zero are rejected. No conversion, inferred units, uncertainty calculation, threshold judgment, or acceptance decision is performed. The source must have role `contact_record`. Values are declarations in the manifest; the adapter does not parse the contact source to verify transcription.

For `kind: radiometric_reference`, no extra fields or temperatures are permitted. The source must have role `original_radiometric`. This observation preserves a link to an original file at a declared time, not a decoded measurement.

## Validation and output

The resulting `notation.link.capture.v1` uses the shared public SDK. Inspection reruns shared and domain validation, reparses the retained manifest, and compares the canonical JSON of context, IDs, timestamps, and observations with the envelope. Source descriptors must match the manifest. This catches inconsistent extraction or editing; it is not cryptographic authentication and does not prove a declared observation is physically true.

The original retained files cannot be reconstructed from filenames alone; the bytes in `sources[*].bytes_b64` are the preserved originals. Raw evidence should be handled as untrusted input by any later viewer. The CLI does not execute source contents.
