#!/usr/bin/env python3
"""
Example: Creating an agent with multiple custom tools.

Demonstrates how to define domain-specific Python functions as agent
tools and use them alongside embeddings databases.
"""

import json
from datetime import datetime

from txtai import Agent


# --- Custom Tools ---

def get_current_datetime() -> str:
    """Gets the current date and time.

    Returns:
        The current date and time as an ISO-formatted string.
    """
    return datetime.now().isoformat()


def calculate(expression: str) -> str:
    """Evaluates a mathematical expression and returns the result.

    Supports standard arithmetic: +, -, *, /, **, //, %.

    Args:
        expression: A mathematical expression to evaluate.

    Returns:
        The result of the calculation as a string.
    """
    allowed_chars = set("0123456789+-*/.%() eE")
    if not all(c in allowed_chars for c in expression):
        return f"Error: expression contains disallowed characters"
    try:
        return str(eval(expression, {"__builtins__": {}}, {}))  # noqa: S307
    except Exception as exc:
        return f"Error: {exc}"


def format_as_json(data: str) -> str:
    """Formats a string as pretty-printed JSON.

    Args:
        data: A JSON-parseable string.

    Returns:
        Pretty-printed JSON string, or an error message.
    """
    try:
        parsed = json.loads(data)
        return json.dumps(parsed, indent=2)
    except json.JSONDecodeError as exc:
        return f"Invalid JSON: {exc}"


# --- Agent Setup ---

tools = [
    {
        "name": "wikipedia",
        "description": "Searches a Wikipedia database",
        "provider": "huggingface-hub",
        "container": "neuml/txtai-wikipedia",
    },
    get_current_datetime,
    calculate,
    format_as_json,
]

agent = Agent(
    model="Qwen/Qwen3-4B-Instruct-2507",
    tools=tools,
    max_steps=10,
)

if __name__ == "__main__":
    print(agent("What is 2**10 + 3**10?"))
    print(agent("What is the current date?"))
