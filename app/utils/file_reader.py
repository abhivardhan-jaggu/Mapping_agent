"""
Utility for reading input files from disk.
"""

import os


def read_file(filepath: str) -> str:
    """
    Read and return the full text content of a file.
    Raises FileNotFoundError with a clear message if the path is invalid.
    """
    abs_path = os.path.abspath(filepath)
    if not os.path.isfile(abs_path):
        raise FileNotFoundError(f"File not found: {abs_path}")
    with open(abs_path, "r", encoding="utf-8") as fh:
        return fh.read()
