#!/usr/bin/env python3
"""
Quickstart example for txtai Agent Orchestration.

This minimal example shows how to create an agent with an embeddings
database and custom tools, then run a query — all in ~30 lines.
"""

from datetime import datetime

from txtai import Agent


def get_current_datetime() -> str:
    """Gets the current date and time.

    Returns:
        The current date and time as an ISO-formatted string.
    """
    return datetime.now().isoformat()


# Step 1: Define an embeddings database (uses a public Wikipedia index)
embeddings = {
    "name": "wikipedia",
    "description": "Searches a Wikipedia database",
    "provider": "huggingface-hub",
    "container": "neuml/txtai-wikipedia",
}

# Step 2: Assemble tool list
tools = [
    embeddings,            # Embeddings database
    get_current_datetime,  # Custom Python function
    "websearch",           # Built-in web search
]

# Step 3: Create the agent
agent = Agent(
    model="Qwen/Qwen3-4B-Instruct-2507",
    tools=tools,
    max_steps=10,
)

# Step 4: Run queries
if __name__ == "__main__":
    print(agent("Tell me about the Roman Empire"))
    print(agent("What is the current date and time?"))
