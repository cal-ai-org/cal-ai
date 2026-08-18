"""
Cal Voice Assistant Top-Level Direct Runner.
"""

import sys
import asyncio
from cal.cli.main import async_main

if __name__ == "__main__":
    try:
        asyncio.run(async_main())
    except KeyboardInterrupt:
        print("\nCal Voice Assistant shutdown clean.")
        sys.exit(0)
