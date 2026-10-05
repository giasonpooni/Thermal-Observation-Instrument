# Evidence and safety boundaries

## Implemented

- Strict, bounded JSON manifest ingestion
- Original manifest and source-byte retention
- Explicit contact temperature values, units, time, and reference checks
- Asset, location, instrument, clock, procedure, calibration, uncertainty, and environment context
- Opaque original-radiometric references and separate visual references
- Create-only output and semantic revalidation on inspection/export
- An optional delegation to installed public NET APIs

## Deliberately outside v0

- Live cameras, probes, serial ports, USB, network discovery, streaming, or device control
- Proprietary radiometry decoding, pixel temperatures, emissivity correction, reflected-temperature correction, or atmospheric correction
- Camera accuracy, traceable calibration, quantified uncertainty, or qualified inspection conclusions
- Connection, synchronization, procedure qualification, electrical safety, or hardware verification claims
- Pass/fail decisions, alarms, condition diagnosis, or maintenance recommendations
- A new evidence store, cryptographic sealing authority, custody/proof engine, or compute engine

Thermal interpretation depends on instrument properties and inspection conditions, among other factors. An image palette is not a temperature scale. A source labeled “radiometric” remains an unverified declaration until an appropriate supported decoder and procedure can establish its contents and meaning.

The capture's offline state flags stay false except for `data_available`, which means observations are present. A radiometric-reference observation counts as available acquisition data, not as a numeric thermal measurement.

The adapter's validation protects structural and reference consistency. It cannot prove that declared readings came from the retained file, that the instrument was calibrated, or that the retained bytes were not altered before ingestion. NET owns downstream evidence identities, retention, and validation; metrological and procedural acceptance require their own appropriate review.

## Public/private boundary

Only newly authored public code and synthetic fixtures belong here. Do not copy private GaugeLink implementation, instrument profiles, customer data, credentials, or private test captures. No software license has been selected; public visibility alone grants no license.
