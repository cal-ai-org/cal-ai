"""
Development runner script for launching Cal Assistant in development mode.
"""

import sys
import asyncio
from pathlib import Path
from cal.cli.main import async_main

if __name__ == "__main__":
    sys.argv.extend(["--config", "config/cal.yaml", "--mode", "interactive"])
    try:
        asyncio.run(async_main())
    except KeyboardInterrupt:
        print("\nCal dev runner terminated.")
