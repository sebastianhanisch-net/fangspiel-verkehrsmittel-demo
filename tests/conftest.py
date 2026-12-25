"""Gemeinsames: Importpfad und die Mini-Instanz „Ring 4“, an der von Hand nachgerechnet wird."""

import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))


@pytest.fixture
def ring4():
    """Ring mit 4 Stationen, ein Jäger: Bus (Art 0) auf 0-1, 1-2, 2-3, Straßenbahn (Art 1) auf 0-3."""
    return (4, [(0, 1, 0), (0, 3, 1), (1, 2, 0), (2, 3, 0)])
