#!/usr/bin/env python3
"""
Run batch queries through the agent.

Reads queries from a text file (one per line) and writes results
to an output file.

Usage:
    python scripts/run_batch.py --config config/default.yaml --input queries.txt --output results.txt
    python scripts/run_batch.py --help
"""

import argparse
import logging
import sys
from pathlib import Path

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
        help="Path to YAML configuration file",
    )
    parser.add_argument(
        "--input",
        type=str,
        required=True,
        help="Path to input file with one query per line",
    )
    parser.add_argument(
        "--output",
        type=str,
        required=True,
        help="Path to output file for results",
    )
    parser.add_argument(
        "--maxlength",
        type=int,
        default=None,
        help="Override max generation length",
    )
    parser.add_argument(
        "--log-level",
        type=str,
        default="INFO",
        choices=["DEBUG", "INFO", "WARNING", "ERROR"],
        help="Logging level",
    )
    return parser.parse_args()


def main() -> None:
    """Main entry point."""
    args = parse_args()
    setup_logging(args.log_level)

    config = load_config(args.config)
    maxlength = args.maxlength or config.get("maxlength", 8192)

    # Build agent
    builder = AgentBuilder(config_path=args.config)
    builder.add_tool(get_current_datetime)
    builder.add_tool(calculate)
    agent = builder.build()

    # Read queries
    input_path = Path(args.input)
    if not input_path.exists():
        logger.error("Input file not found: %s", args.input)
        sys.exit(1)

    queries = [line.strip() for line in input_path.read_text(encoding="utf-8").splitlines() if line.strip()]
    logger.info("Loaded %d queries from %s", len(queries), args.input)

    # Process queries
    results = []
    for i, query in enumerate(queries, 1):
        logger.info("[%d/%d] Processing: %s", i, len(queries), query)
        try:
            result = agent(query, maxlength=maxlength)
            results.append(f"Q: {query}\nA: {result}\n")
        except Exception as exc:
            logger.error("Error on query %d: %s", i, exc)
            results.append(f"Q: {query}\nA: ERROR: {exc}\n")

    # Write results
    output_path = Path(args.output)
    output_path.write_text("\n".join(results), encoding="utf-8")
    logger.info("Results written to %s", args.output)


if __name__ == "__main__":
    main()
