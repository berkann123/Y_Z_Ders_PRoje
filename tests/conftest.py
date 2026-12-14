"""Testler proje kökünden `src` paketini içe aktarabilsin."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
