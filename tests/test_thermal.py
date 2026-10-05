import base64
from copy import deepcopy
import json
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import unittest
from unittest.mock import patch

from notation_link.io import json_bytes, parse_json, read_file, save_new
from notation_thermallink import ingest_manifest, validate_thermal_capture
from notation_thermallink.adapter import MANIFEST_ID
from notation_thermallink.cli import main

EXAMPLE = Path(__file__).resolve().parents[1] / "examples" / "synthetic"


class ThermalTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.root = Path(self.tmp.name)
        for path in EXAMPLE.iterdir():
            shutil.copyfile(path, self.root / path.name)
        self.path = self.root / "manifest.json"
        self.manifest = parse_json(read_file(self.path))

    def ingest(self, manifest=None):
        self.path.write_bytes(json_bytes(self.manifest if manifest is None else manifest))
        return ingest_manifest(self.path)

    def test_roundtrip_and_original_bytes(self):
        original = self.path.read_bytes()
        capture = ingest_manifest(self.path)
        self.assertEqual(capture["product"], "ThermalLink")
        self.assertEqual(validate_thermal_capture(parse_json(json_bytes(capture))), capture)
        self.assertEqual(capture["states"], {"connected": False, "data_available": True,
                                          "procedure_qualified": False, "physical_hardware_verified": False})
        sources = {item["source_id"]: item for item in capture["sources"]}
        self.assertEqual(base64.b64decode(sources[MANIFEST_ID]["bytes_b64"]), original)
        for spec in self.manifest["sources"]:
            self.assertEqual(base64.b64decode(sources[spec["source_id"]]["bytes_b64"]), (self.root / spec["path"]).read_bytes())
        self.assertNotIn("temperature", capture["observations"][-1])

    def test_source_only_capture_is_not_data_available(self):
        self.manifest["observations"] = []
        self.assertFalse(self.ingest()["states"]["data_available"])

    def test_supported_units_and_absolute_zero(self):
        for unit, limit in (("degC", -273.15), ("degF", -459.67), ("K", 0)):
            with self.subTest(unit=unit):
                self.manifest["observations"][0].update(unit=unit, temperature=limit)
                self.ingest()
                self.manifest["observations"][0]["temperature"] = limit - 0.001
                with self.assertRaises(ValueError):
                    self.ingest()

    def test_bad_temperature_types_and_units(self):
        for temperature in (True, False, None, "21.5", [], {}):
            with self.subTest(value=temperature):
                manifest = deepcopy(self.manifest)
                manifest["observations"][0]["temperature"] = temperature
                with self.assertRaises(ValueError):
                    self.ingest(manifest)
        for unit in ("C", "F", "°C", "kelvin", 1, True, None, []):
            with self.subTest(unit=unit):
                manifest = deepcopy(self.manifest)
                manifest["observations"][0]["unit"] = unit
                with self.assertRaises(ValueError):
                    self.ingest(manifest)

    def test_nonfinite_and_duplicate_json(self):
        text = self.path.read_text()
        for value in ("NaN", "Infinity", "-Infinity", "1e10000"):
            with self.subTest(value=value):
                self.path.write_text(text.replace("21.5", value))
                with self.assertRaises(ValueError):
                    ingest_manifest(self.path)
        self.path.write_text(text.replace('"temperature": 21.5', '"temperature": 1, "temperature": 21.5'))
        with self.assertRaises(ValueError):
            ingest_manifest(self.path)

    def test_references_and_identity_errors(self):
        for field, value in (("source_id", "missing"), ("source_id", "palette-reference"),
                             ("source_id", "radiometric-original"), ("clock_id", "other"),
                             ("observed_at", "2026-01-01T12:00:00"), ("observed_at", "garbage"),
                             ("observation_id", ""), ("kind", "image_temperature")):
            with self.subTest(field=field, value=value):
                manifest = deepcopy(self.manifest)
                manifest["observations"][0][field] = value
                with self.assertRaises(ValueError):
                    self.ingest(manifest)

    def test_duplicates(self):
        for mutation in (lambda m: m["observations"].append(deepcopy(m["observations"][0])),
                         lambda m: m["sources"].append(deepcopy(m["sources"][0])),
                         lambda m: m["sources"][1].update(path=m["sources"][0]["path"]),
                         lambda m: m["sources"][0].update(source_id=MANIFEST_ID)):
            manifest = deepcopy(self.manifest)
            mutation(manifest)
            with self.assertRaises(ValueError):
                self.ingest(manifest)

    def test_radiometry_does_not_accept_temperatures(self):
        self.manifest["observations"][-1]["temperature"] = 25
        with self.assertRaises(ValueError):
            self.ingest()

    def test_path_escape_and_aliases(self):
        for path in ("../outside.csv", "/etc/passwd", "sub/../../x", "./contact.csv", "sub//file", "sub\\file"):
            with self.subTest(path=path):
                manifest = deepcopy(self.manifest)
                manifest["sources"][0]["path"] = path
                with self.assertRaises(ValueError):
                    self.ingest(manifest)

    def test_symlink_source_and_manifest(self):
        (self.root / "link.csv").symlink_to(self.root / "contact.csv")
        self.manifest["sources"][0]["path"] = "link.csv"
        with self.assertRaises(ValueError):
            self.ingest()
        link = self.root / "link.json"
        link.symlink_to(self.path)
        with self.assertRaises(ValueError):
            ingest_manifest(link)

    def test_source_limits(self):
        for raw in (b"", b"x" * (1024 * 1024 + 1)):
            (self.root / "contact.csv").write_bytes(raw)
            with self.assertRaises(ValueError):
                self.ingest()

    def test_metadata_requirements(self):
        for field in ("instrument", "clock", "asset", "location", "procedure", "calibration", "uncertainty", "environment", "source_kind"):
            manifest = deepcopy(self.manifest)
            del manifest["context"][field]
            with self.assertRaises(ValueError):
                self.ingest(manifest)
        for field in ("asset", "location", "instrument", "clock"):
            manifest = deepcopy(self.manifest)
            manifest["context"][field] = {}
            with self.assertRaises(ValueError):
                self.ingest(manifest)

    def test_unknown_and_invalid_fields(self):
        for mutation in (lambda m: m.update(extra=True),
                         lambda m: m["sources"][0].update(role="image_temperature"),
                         lambda m: m["observations"][0].update(qualified=True),
                         lambda m: m["context"].update(source_kind=[]),
                         lambda m: m["context"].update(calibration="trusted"),
                         lambda m: m.update(sources=[])):
            manifest = deepcopy(self.manifest)
            mutation(manifest)
            with self.assertRaises(ValueError):
                self.ingest(manifest)

    def test_inspect_revalidates_manifest_semantics(self):
        capture = self.ingest()
        for mutation in (lambda c: c["observations"][0].update(temperature=99),
                         lambda c: c["context"]["asset"].update(id="other"),
                         lambda c: c.update(product="MachineLink"),
                         lambda c: c["adapter"].update(version="unrecognized"),
                         lambda c: c["sources"][1].update(role="visual_reference"),
                         lambda c: c["sources"][1].update(filename="other.csv"),
                         lambda c: c["states"].update(connected=True),
                         lambda c: c["states"].update(procedure_qualified=True),
                         lambda c: c["states"].update(physical_hardware_verified=True),
                         lambda c: c.update(authority="qualified_conclusion")):
            candidate = deepcopy(capture)
            mutation(candidate)
            with self.assertRaises(ValueError):
                validate_thermal_capture(candidate)

    def test_inspect_does_not_confuse_boolean_with_number(self):
        self.manifest["observations"][0]["temperature"] = 1
        capture = self.ingest()
        capture["observations"][0]["temperature"] = True
        with self.assertRaises(ValueError):
            validate_thermal_capture(capture)

    def test_original_manifest_required_and_strict(self):
        capture = self.ingest()
        capture["sources"][0]["role"] = "visual_reference"
        with self.assertRaises(ValueError):
            validate_thermal_capture(capture)
        capture = self.ingest()
        raw = b'{"schema":"unknown"}'
        capture["sources"][0].update(bytes_b64=base64.b64encode(raw).decode(), byte_count=len(raw))
        with self.assertRaises(ValueError):
            validate_thermal_capture(capture)

    def test_output_is_create_only(self):
        target = self.root / "capture.json"
        capture = self.ingest()
        save_new(target, capture)
        original = target.read_bytes()
        with self.assertRaises(FileExistsError):
            save_new(target, capture)
        self.assertEqual(target.read_bytes(), original)

    def test_cli_ingest_and_inspect(self):
        target = self.root / "capture.json"
        result = subprocess.run([sys.executable, "-m", "notation_thermallink", "ingest", str(self.path), "--output", str(target)], capture_output=True, text=True)
        self.assertEqual(result.returncode, 0, result.stderr)
        result = subprocess.run([sys.executable, "-m", "notation_thermallink", "inspect", str(target)], capture_output=True, text=True)
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(json.loads(result.stdout)["observations"], 3)
        self.assertEqual(main(["ingest", str(self.path), "--output", str(target)]), 2)

    def test_cli_rejects_invalid_capture_before_net_handoff(self):
        target = self.root / "capture.json"
        capture = self.ingest()
        capture["observations"][0]["temperature"] = 999
        save_new(target, capture)
        with patch("notation_thermallink.cli.retain_capture") as retain:
            self.assertEqual(main(["export-net", str(target), "--output", str(self.root / "net.json"),
                                   "--dataset-id", "synthetic", "--recorded-at", "2026-01-01T12:02:00+00:00"]), 2)
            retain.assert_not_called()

    def test_net_handoff_is_delegated_to_shared_sdk(self):
        target = self.root / "capture.json"
        save_new(target, self.ingest())
        for command in ("net-export", "export-net"):
            with self.subTest(command=command):
                output = self.root / (command + ".json")
                with patch("notation_thermallink.cli.retain_capture", return_value={"test_double": True}) as retain:
                    self.assertEqual(main([command, str(target), "--output", str(output),
                                           "--dataset-id", "synthetic", "--recorded-at", "2026-01-01T12:02:00+00:00"]), 0)
                    self.assertEqual(retain.call_args.kwargs["dataset_id"], "synthetic")
                    self.assertEqual(parse_json(output.read_bytes()), {"test_double": True})


if __name__ == "__main__":
    unittest.main()
