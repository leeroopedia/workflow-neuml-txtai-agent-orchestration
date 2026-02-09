"""
Agent builder module.

Constructs a txtai Agent from a YAML configuration file and
registered custom tool functions.
"""

import logging
from typing import Any, Callable, Dict, List, Optional

import yaml
from txtai import Agent

logger = logging.getLogger(__name__)


class AgentBuilder:
    """Builds a fully configured txtai Agent from a config file and tool registry.

    The builder reads a YAML config, merges in any programmatically registered
    custom tools and embeddings databases, and returns an Agent ready for queries.
    """

    def __init__(self, config_path: Optional[str] = None, config_dict: Optional[Dict[str, Any]] = None) -> None:
        """Initialize the builder with a configuration source.

        Args:
            config_path: Path to a YAML configuration file.
            config_dict: Configuration as a Python dictionary (overrides config_path).
        """
        if config_dict is not None:
            self.config = config_dict
        elif config_path is not None:
            with open(config_path, "r", encoding="utf-8") as f:
                self.config = yaml.safe_load(f)
        else:
            self.config = {}

        self._custom_tools: List[Any] = []

    def add_tool(self, tool: Callable) -> "AgentBuilder":
        """Register a custom Python function as an agent tool.

        The function must have a Google-style docstring so the agent
        understands when and how to call it.

        Args:
            tool: A callable with a descriptive docstring.

        Returns:
            self, for method chaining.
        """
        self._custom_tools.append(tool)
        return self

    def add_embeddings(self, name: str, description: str, **kwargs: Any) -> "AgentBuilder":
        """Register an embeddings database for the agent to search.

        Args:
            name: Tool name the agent will use to refer to this database.
            description: Description of what this database contains.
            **kwargs: Additional config keys (path, provider, container).

        Returns:
            self, for method chaining.
        """
        entry = {"name": name, "description": description, **kwargs}
        self._custom_tools.append(entry)
        return self

    def build(self) -> Agent:
        """Construct the Agent from the merged configuration.

        Returns:
            A configured txtai Agent instance.
        """
        tools = self._build_tools_list()
        model = self.config.get("model", "Qwen/Qwen3-4B-Instruct-2507")
        max_steps = self.config.get("max_steps", 10)
        memory = self.config.get("memory")

        logger.info("Building agent: model=%s, max_steps=%d, tools=%d", model, max_steps, len(tools))

        kwargs: Dict[str, Any] = {
            "model": model,
            "tools": tools,
            "max_steps": max_steps,
        }
        if memory is not None:
            kwargs["memory"] = memory

        return Agent(**kwargs)

    def _build_tools_list(self) -> List[Any]:
        """Assemble the full tools list from config and registered tools.

        Returns:
            A list of tool specifications (dicts, callables, strings).
        """
        tools: List[Any] = []

        # Add embeddings databases from config
        for emb in self.config.get("embeddings", []):
            tools.append(emb)

        # Add built-in tools from config
        for builtin in self.config.get("builtin_tools", []):
            tools.append(builtin)

        # Add programmatically registered tools
        tools.extend(self._custom_tools)

        return tools
