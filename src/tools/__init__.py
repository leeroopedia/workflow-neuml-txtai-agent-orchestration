"""
Custom tool definitions for the agent.

Each tool is a Python function with a descriptive docstring.
The agent uses the docstring to decide when and how to invoke the tool.
"""

from .datetime_tools import get_current_datetime
from .math_tools import calculate

__all__ = ["get_current_datetime", "calculate"]
