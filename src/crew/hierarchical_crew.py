"""
Hierarchical crew assembly.

Assembles a Crew with `process=Process.hierarchical` and configures the
manager agent (or manager LLM) that coordinates task delegation across
specialist agents.

Key rules for hierarchical crews:
  - Either `manager_agent` or `manager_llm` must be provided (not neither).
  - If using a custom `manager_agent`, it must NOT appear in the `agents` list.
  - The manager agent must NOT have tools -- CrewAI assigns delegation tools
    (DelegateWorkTool, AskQuestionTool) automatically.
  - Tasks do not require a pre-assigned agent; the manager delegates at runtime.
"""

import logging
from typing import Any

from crewai import Agent, Crew, Process, Task

logger = logging.getLogger(__name__)


def build_hierarchical_crew(
    agents: list[Agent],
    tasks: list[Task],
    manager_agent: Agent | None = None,
    manager_llm: str | None = None,
    verbose: bool = False,
    memory: bool = False,
    planning: bool = False,
) -> Crew:
    """Build a hierarchical crew with manager coordination.

    Provide either `manager_agent` (a custom Agent instance) or `manager_llm`
    (an LLM identifier string). When `manager_llm` is used, CrewAI creates
    a default manager agent internally.

    Args:
        agents: List of specialist agents the manager can delegate to.
        tasks: List of tasks for the crew to complete.
        manager_agent: Optional custom manager agent instance.
        manager_llm: Optional LLM identifier for auto-created manager.
        verbose: Enable verbose logging of delegation decisions.
        memory: Enable memory for cross-task context retention.
        planning: Enable planning mode (manager creates strategy first).

    Returns:
        A configured Crew instance ready for kickoff.

    Raises:
        ValueError: If neither manager_agent nor manager_llm is provided.
    """
    if manager_agent is None and manager_llm is None:
        raise ValueError(
            "Hierarchical crew requires either 'manager_agent' or "
            "'manager_llm'. Provide one of them."
        )

    crew_kwargs: dict[str, Any] = {
        "agents": agents,
        "tasks": tasks,
        "process": Process.hierarchical,
        "verbose": verbose,
        "memory": memory,
        "planning": planning,
    }

    if manager_agent is not None:
        logger.info(
            "Using custom manager agent: role='%s'", manager_agent.role
        )
        crew_kwargs["manager_agent"] = manager_agent
    else:
        logger.info("Using manager LLM: %s", manager_llm)
        crew_kwargs["manager_llm"] = manager_llm

    crew = Crew(**crew_kwargs)
    logger.info(
        "Hierarchical crew assembled with %d specialists and %d tasks",
        len(agents),
        len(tasks),
    )
    return crew
