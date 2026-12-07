"""A11yLens: a lightweight static accessibility checker."""

from .models import Issue
from .scanner import scan_file, scan_html, scan_path

__version__ = "0.1.0"

__all__ = ["Issue", "__version__", "scan_file", "scan_html", "scan_path"]
