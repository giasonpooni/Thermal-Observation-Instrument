"""Strict, recorded-file thermal adapter using the common public Link SDK.

Temperature values are explicitly declared/transcribed in a manifest; they are
never inferred from an image. Source files are retained byte-for-byte. Declared
source roles are not a vendor radiometry verification or authentication claim.
"""
from __future__ import annotations

import base64
from copy import deepcopy
from pathlib import Path

from notation_link.capture import (
    exact_keys, make_capture, number, source, text, timestamp, validate_capture,
)
from notation_link.io import MAX_RAW_BYTES, json_bytes, local_source, parse_json, read_file

MANIFEST_SCHEMA = "notation.thermal.manifest.v1"
ADAPTER = {"id": "notation-thermallink/offline-manifest", "version": "0.1.0"}
MANIFEST_ID = "__thermal_manifest__"
ROLES = {"contact_record", "original_radiometric", "visual_reference"}
FLOORS = {"degC": -273.15, "degF": -459.67, "K": 0}
BASE_FIELDS = {"observation_id", "source_id", "observed_at", "clock_id", "kind"}


def _manifest(value):
    exact_keys(value, {"schema", "capture_id", "captured_at", "context", "sources", "observations"})
    if value["schema"] != MANIFEST_SCHEMA:
        raise ValueError("Unsupported thermal manifest schema")
    text(value["capture_id"], "capture identity")
    timestamp(value["captured_at"])
    context = value["context"]
    exact_keys(context, {"instrument", "clock", "procedure", "calibration", "uncertainty",
                         "source_kind", "asset", "location", "environment"})
    if type(context["source_kind"]) is not str or context["source_kind"] not in {"simulated", "recorded_observation", "reference"}:
        raise ValueError("Declare the source origin")
    for key in ("instrument", "clock", "asset", "location"):
        item = context[key]
        if type(item) is not dict or "id" not in item:
            raise ValueError("Require a declared " + key + " identity")
        text(item["id"], key + " identity")
    for key in ("procedure", "calibration", "uncertainty", "environment"):
        if context[key] is not None and type(context[key]) is not dict:
            raise ValueError(key + " must be an object or explicit null")
    specifications = value["sources"]
    if type(specifications) is not list or not 1 <= len(specifications) <= 31:
        raise ValueError("Require 1..31 declared sources; one slot retains the manifest")
    roles = {}
    paths = set()
    for spec in specifications:
        exact_keys(spec, {"source_id", "path", "media_type", "role"})
        for key in spec:
            text(spec[key], key)
        if spec["source_id"] in roles or spec["source_id"] == MANIFEST_ID:
            raise ValueError("Duplicate or reserved source identity")
        if spec["role"] not in ROLES:
            raise ValueError("Unsupported thermal source role")
        # Lexical confinement is checked on inspection as well as ingestion.
        path = spec["path"]
        if "\\" in path or path.startswith("/") or any(x in {"", ".", ".."} for x in path.split("/")):
            raise ValueError("Require a confined relative source path")
        if path in paths:
            raise ValueError("A source path cannot be declared twice")
        paths.add(path)
        roles[spec["source_id"]] = spec["role"]
    observations = value["observations"]
    if type(observations) is not list or len(observations) > 10000:
        raise ValueError("Require at most 10000 thermal observations")
    observation_ids = set()
    for item in observations:
        if type(item) is not dict:
            raise ValueError("Require thermal observation objects")
        kind = item.get("kind")
        if kind == "contact_temperature":
            exact_keys(item, BASE_FIELDS | {"temperature", "unit"})
            number(item["temperature"], "temperature")
            if type(item["unit"]) is not str or item["unit"] not in FLOORS:
                raise ValueError("Temperature unit must be degC, degF, or K")
            if item["temperature"] < FLOORS[item["unit"]]:
                raise ValueError("Temperature cannot be below absolute zero")
            expected_role = "contact_record"
        elif kind == "radiometric_reference":
            exact_keys(item, BASE_FIELDS)
            expected_role = "original_radiometric"
        else:
            raise ValueError("Unsupported thermal observation kind")
        for key in BASE_FIELDS:
            text(item[key], key)
        timestamp(item["observed_at"])
        if item["observation_id"] in observation_ids:
            raise ValueError("Duplicate observation identity")
        observation_ids.add(item["observation_id"])
        if roles.get(item["source_id"]) != expected_role:
            raise ValueError("Observation requires a " + expected_role + " source; visual references are not temperatures")
        if item["clock_id"] != context["clock"]["id"]:
            raise ValueError("Observation clock differs from declared clock")
    return value


def ingest_manifest(path):
    """Read a manifest and confined files, retaining all originals unchanged."""
    path = Path(path)
    raw = read_file(path, maximum=MAX_RAW_BYTES)
    manifest = _manifest(parse_json(raw))
    retained = [source(MANIFEST_ID, raw, media_type="application/json",
                       role="acquisition_manifest", filename=path.name)]
    for spec in manifest["sources"]:
        original = read_file(local_source(path.parent, spec["path"]))
        retained.append(source(spec["source_id"], original, media_type=spec["media_type"],
                               role=spec["role"], filename=spec["path"]))
    capture = make_capture(product="ThermalLink", capture_id=manifest["capture_id"],
                           captured_at=manifest["captured_at"], adapter=ADAPTER,
                           context=deepcopy(manifest["context"]), sources=retained,
                           observations=deepcopy(manifest["observations"]))
    return validate_thermal_capture(capture)


def validate_thermal_capture(value):
    """Validate shared semantics and match domain data to the retained manifest.

    This detects inconsistent envelopes; it is not a signature, authenticity
    check, calibration assessment, radiometry decoder, or qualified conclusion.
    """
    validate_capture(value)
    if value["product"] != "ThermalLink" or value["adapter"] != ADAPTER:
        raise ValueError("Require the ThermalLink offline-manifest adapter")
    sources = {item["source_id"]: item for item in value["sources"]}
    retained = sources.get(MANIFEST_ID)
    if retained is None or retained["role"] != "acquisition_manifest" or retained["media_type"] != "application/json":
        raise ValueError("Require the original acquisition manifest")
    manifest = _manifest(parse_json(base64.b64decode(retained["bytes_b64"], validate=True)))
    for key in ("capture_id", "captured_at", "context", "observations"):
        if json_bytes(value[key]) != json_bytes(manifest[key]):
            raise ValueError("Capture differs from retained manifest: " + key)
    if len(sources) != len(manifest["sources"]) + 1:
        raise ValueError("Retained source set differs from the manifest")
    for spec in manifest["sources"]:
        item = sources.get(spec["source_id"])
        if item is None or any(item[key] != spec[key] for key in ("media_type", "role")) or item["filename"] != spec["path"]:
            raise ValueError("Retained source descriptor differs from the manifest")
    return value
