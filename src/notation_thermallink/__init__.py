"""Offline thermal acquisition; no device control or qualification authority."""

from .adapter import ingest_manifest, validate_thermal_capture

__version__ = "0.1.0"
__all__ = ["ingest_manifest", "validate_thermal_capture"]
