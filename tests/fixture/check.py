"""Check that the fixture project and GDAL live together in one environment."""

import sys
from importlib.metadata import version
from pathlib import Path

import click  # noqa: F401
from osgeo import gdal

lock = Path(__file__).with_name("uv.lock").read_text()
assert 'name = "gdal"' not in lock, "GDAL must not be in uv.lock"
python = sys.version.split()[0]
print(f"python {python}, gdal {gdal.__version__}, click {version('click')}")
