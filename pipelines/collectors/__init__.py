"""Collectors produce raw records; they never publish."""
from .sample import load_sample_records

__all__ = ["load_sample_records"]
