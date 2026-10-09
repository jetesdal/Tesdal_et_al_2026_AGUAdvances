#!/usr/bin/env python3
"""Backward-compatible entry point for the local analysis-data build.

Use build_analysis_data.py in new documentation. This filename is retained so
existing links do not break; it no longer builds a second published dataset.
"""

from build_analysis_data import main


if __name__ == "__main__":
    main()
