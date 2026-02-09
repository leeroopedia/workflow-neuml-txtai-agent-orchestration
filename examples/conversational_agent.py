#!/usr/bin/env python3
"""
Example: Agent with conversational memory.

Demonstrates how to enable memory so the agent retains context
from prior exchanges, enabling follow-up questions.
"""

from datetime import datetime

from txtai import Agent


def get_current_datetime() -> str:
    """Gets the current date and time.

    Returns:
        The current date and time as an ISO-formatted string.
    """
    return datetime.now().isoformat()


# Create agent with memory (retains last 5 exchanges)
agent = Agent(
    model="Qwen/Qwen3-4B-Instruct-2507",
    tools=[
        {
            "name": "wikipedia",
            "description": "Searches a Wikipedia database",
            "provider": "huggingface-hub",
            "container": "neuml/txtai-wikipedia",
        },
        get_current_datetime,
        "websearch",
    ],
    max_steps=10,
    memory=5,
)

if __name__ == "__main__":
    # First query establishes context
    print("Q: Tell me about the history of Rome.")
    print(f"A: {agent('Tell me about the history of Rome.')}\n")

    # Follow-up question uses conversational memory
    print("Q: What was its population at its peak?")
    print(f"A: {agent('What was its population at its peak?')}\n")

    # Reset memory for a fresh start
    print("Q: What is Python? (with memory reset)")
    print(f"A: {agent('What is Python?', reset=True)}")
