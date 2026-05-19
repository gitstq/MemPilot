"""Entry point for running MemPilot as a module: python -m mempilot"""

import sys
from mempilot.cli import main

if __name__ == "__main__":
    sys.exit(main())
