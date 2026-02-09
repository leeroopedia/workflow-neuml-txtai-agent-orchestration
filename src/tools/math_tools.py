"""
Math and calculation tools for the agent.
"""


def calculate(expression: str) -> str:
    """Evaluates a mathematical expression and returns the result.

    Supports standard arithmetic operations: +, -, *, /, **, //, %.
    Does NOT support arbitrary code execution.

    Args:
        expression: A mathematical expression to evaluate (e.g. "2 + 3 * 4").

    Returns:
        The result of the calculation as a string.
    """
    # Restrict to safe mathematical operations
    allowed_chars = set("0123456789+-*/.%() eE")
    if not all(c in allowed_chars for c in expression):
        return f"Error: expression contains disallowed characters: {expression}"

    try:
        result = eval(expression, {"__builtins__": {}}, {})  # noqa: S307
        return str(result)
    except Exception as exc:
        return f"Error evaluating expression: {exc}"
