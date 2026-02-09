#!/usr/bin/env python3
"""
Run an AI agent with txtai.

This is the main entry point for the agent orchestration workflow.
It loads a YAML configuration, registers custom tools, builds the
agent, and enters an interactive query loop.

Usage:
    python scripts/run_agent.py --config config/default.yaml
    python scripts/run_agent.py --config config/default.yaml --query "Tell me about the Roman Empire"
    python scripts/run_agent.py --help
"""

import argparse
import logging
import sys
from pathlib import Path

# Add project root to path so src is importable
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from src.agents import AgentBuilder
from src.tools import calculate, get_current_datetime
from src.utils import load_config, setup_logging

logger = logging.getLogger(__name__)


def parse_args() -> argparse.Namespace:
    """Parse command-line arguments."""
    parser = argparse.ArgumentParser(
        description=__doc__,
        formatter_class=argparse.RawDescriptionHelpFormatter,
    )
    parser.add_argument(
        "--config",
        type=str,
        default="config/default.yaml",
        help="Path to YAML configuration file (default: config/default.yaml)",
    )
    parser.add_argument(
        "--query",
        type=str,
        default=None,
        help="Single query to run (if omitted, enters interactive mode)",
    )
    parser.add_argument(
        "--maxlength",
        type=int,
        default=None,
        help="Override max generation length from config",
    )
    parser.add_argument(
        "--log-level",
        type=str,
        default="INFO",
        choices=["DEBUG", "INFO", "WARNING", "ERROR"],
        help="Logging level (default: INFO)",
    )
    return parser.parse_args()


def build_agent(config_path: str) -> "Agent":
    """Build the agent from configuration and register custom tools.

    Args:
        config_path: Path to the YAML config file.

    Returns:
        A configured txtai Agent.
    """
    builder = AgentBuilder(config_path=config_path)

    # Register custom tools
    builder.add_tool(get_current_datetime)
    builder.add_tool(calculate)

    return builder.build()


def run_interactive(agent, maxlength: int) -> None:
    """Run the agent in an interactive query loop.

    Args:
        agent: The txtai Agent instance.
        maxlength: Maximum generation length.
    """
    print("\n=== txtai Agent Orchestration ===")
    print("Type your queries below. Press Ctrl+C or type 'exit' to quit.\n")

    while True:
        try:
            query = input("You: ").strip()
            if not query or query.lower() in ("exit", "quit", "q"):
                print("Goodbye!")
                break

            logger.info("Processing query: %s", query)
            result = agent(query, maxlength=maxlength)
            print(f"\nAgent: {result}\n")

        except KeyboardInterrupt:
            print("\nGoodbye!")
            break
        except Exception as exc:
            logger.error("Agent error: %s", exc)
            print(f"\nError: {exc}\n")


def main() -> None:
    """Main entry point."""
    args = parse_args()
    setup_logging(args.log_level)

    config = load_config(args.config)
    maxlength = args.maxlength or config.get("maxlength", 8192)

    logger.info("Loading agent from config: %s", args.config)
    agent = build_agent(args.config)
    logger.info("Agent ready.")

    if args.query:
        # Single query mode
        result = agent(args.query, maxlength=maxlength)
        print(result)
    else:
        # Interactive mode
        run_interactive(agent, maxlength)


if __name__ == "__main__":
    main()
