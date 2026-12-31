"""vrt/__init__.py — VA Rating Tool (VRT) package initializer.

PROGRAM:       vrt/__init__.py
PROGRAMMER:    Magi 3 (antigravity)
LAST MODIFIED: 2026-12-31
PURPOSE:       Marks `vrt` as a Python package and exposes the package version and
               core deterministic exports for VA disability exam preparation.
               Follows GPL-3.0-or-later and Rule 16 self-documenting standards.
"""

# Semantic version aligned with Milestone M1 of docs/04_SCOPELOCK_AND_MILESTONES.md.
__version__ = "1.0.0-m1"

# Public package exports for clean imports in tests and FastAPI handlers.
__all__ = ["__version__"]
