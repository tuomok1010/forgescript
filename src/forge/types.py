"""
Custom classes
"""

from pathlib import Path
from dataclasses import dataclass

@dataclass
class BuildStats:
    compiled: int
    skipped: int
    failed: int
    linked: bool
    build_start: float
    build_end: float
    
@dataclass
class CompileCommand:
    directory: Path
    command: str
    source: Path
