"""
Date and time tools for the agent.
"""

from datetime import datetime


def get_current_datetime() -> str:
    """Gets the current date and time in ISO 8601 format.

    Returns:
        The current date and time as an ISO-formatted string.
    """
    return datetime.now().isoformat()
