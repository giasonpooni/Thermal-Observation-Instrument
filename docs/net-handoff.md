# Optional NET handoff

ThermalLink imports the public `notation_link.net.retain_capture` adapter from the [MachineLink repository](https://github.com/atomtrapping/Notations-MachineLink). It does not copy NET source or implement NET evidence identities.

The reference NET API is commit [`bbbfd9b01c1f398ff4513330c8d858d2fbb0a241`](https://github.com/atomtrapping/Notations-Engineering-Terminal/commit/bbbfd9b01c1f398ff4513330c8d858d2fbb0a241), associated with [draft PR #200](https://github.com/atomtrapping/Notations-Engineering-Terminal/pull/200). It is a development reference, not a guarantee that NET's default branch exposes the same API. NET is optional; the offline ingest/inspect commands require no NET installation.

With a compatible NET build installed:

```sh
thermallink net-export captures/synthetic.json \
  --dataset-id thermal-synthetic \
  --recorded-at 2026-01-01T12:02:00+00:00 \
  --output captures/synthetic.net.json
```

`net-export` is the common Link-family spelling; `export-net` remains an alias. `--revision` defaults to 1 and must be positive. `--parent-source-id` is optional; subsequent-revision rules are owned by NET. The adapter validates the ThermalLink capture before asking the shared SDK to call NET's `ciw.control_contracts.artifact`, `validate_artifact`, and `ciw.data_sources.retain_record`.

The complete capture, including original bytes, is retained in native metadata by the shared SDK. This is a local API handoff and create-only file export, not a server upload or a claim that NET has accepted a measurement for a particular purpose. If NET APIs are unavailable, the CLI fails with a clear error rather than substituting fabricated evidence.

Unit tests use an explicitly labeled handoff test double to verify delegation and validate-before-handoff ordering. These tests do not constitute hardware verification or an end-to-end test of every NET deployment.
