"""
Cal Command Line Interface (CLI).
Interactive terminal shell for starting the voice assistant, listing plugins, and testing interactions.
"""

import sys
import argparse
import asyncio
from pathlib import Path

from cal.services.assistant import CalAssistant
from cal.core.logging import get_logger

logger = get_logger(__name__)


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Cal - Modular Python Voice Assistant Framework")
    parser.add_argument("--config", type=str, default="config/cal.yaml", help="Path to cal.yaml configuration file")
    parser.add_argument("--mode", type=str, choices=["interactive", "daemon", "test"], default="interactive", help="Execution mode")
    parser.add_argument("--query", type=str, help="Single query to process and exit")
    return parser.parse_args()


async def run_interactive_shell(assistant: CalAssistant) -> None:
    print("\n" + "=" * 65)
    print(" 🎙️  CAL VOICE ASSISTANT — Modular Event-Driven Framework")
    print("     Type your prompt, 'status', 'plugins', or 'exit' to quit.")
    print("=" * 65 + "\n")

    while True:
        try:
            user_input = input("cal> ").strip()
            if not user_input:
                continue

            if user_input.lower() in ("exit", "quit", "q"):
                print("Stopping Cal Voice Assistant...")
                break

            if user_input.lower() == "status":
                stats = assistant.telemetry.get_system_stats()
                print(f"System Status: {stats}")
                continue

            if user_input.lower() == "plugins":
                plugins = assistant.plugin_registry.list_plugins()
                print("\nRegistered Plugins:")
                for p in plugins:
                    print(f"  - {p['name']} (v{p['version']}): {p['description']}")
                print("")
                continue

            # Process query through assistant pipeline
            response = await assistant.interact(user_input)
            print(f"\n🤖 Cal: {response}\n")

        except (KeyboardInterrupt, EOFError):
            print("\nExiting...")
            break
        except Exception as exc:
            print(f"\n❌ Error processing request: {exc}\n")


async def async_main() -> None:
    args = parse_args()
    config_path = Path(args.config)

    assistant = CalAssistant(config_path=config_path)

    try:
        await assistant.start()

        if args.query:
            response = await assistant.interact(args.query)
            print(f"Cal: {response}")
        elif args.mode == "daemon":
            print(f"Cal is running as a daemon server at http://{assistant.config.networking.host}:{assistant.config.networking.port}...")
            print("Press Ctrl+C to stop.")
            while True:
                await asyncio.sleep(3600)
        else:
            await run_interactive_shell(assistant)

    finally:
        await assistant.stop()


def main() -> None:
    """CLI Entrypoint invoked by the 'cal' executable."""
    try:
        asyncio.run(async_main())
    except KeyboardInterrupt:
        sys.exit(0)


if __name__ == "__main__":
    main()
