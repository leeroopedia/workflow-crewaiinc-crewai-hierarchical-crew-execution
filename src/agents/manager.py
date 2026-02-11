"""
Manager agent configuration for hierarchical crew execution.

The manager agent coordinates the crew by delegating tasks to specialists,
reviewing their output, and synthesizing final results. CrewAI automatically
equips the manager with DelegateWorkTool and AskQuestionTool.

There are two approaches to manager configuration:
  1. Provide a custom manager_agent with full control over role/goal/backstory
  2. Provide only a manager_llm and let CrewAI create a default manager

This module supports the custom manager_agent approach (option 1).
"""

from crewai import Agent


def create_manager_agent(
    llm: str = "openai/gpt-4o",
    verbose: bool = False,
) -> Agent:
    """Create a custom manager agent for hierarchical crew coordination.

    The manager agent should NOT have any tools assigned -- CrewAI
    automatically provides DelegateWorkTool and AskQuestionTool.
    The manager agent must also NOT be included in the crew's agents list.

    A more capable LLM (e.g., GPT-4, Claude 3.5 Sonnet) is recommended
    for the manager since it needs strong reasoning to make delegation
    decisions and evaluate specialist output.

    Args:
        llm: LLM model identifier. Use a capable model for best results.
        verbose: Whether to enable verbose logging of delegation decisions.

    Returns:
        Configured manager Agent instance.
    """
    return Agent(
        role="Project Manager",
        goal=(
            "Efficiently coordinate the team to produce high-quality output "
            "by delegating tasks to the most suitable specialists, reviewing "
            "their work, and ensuring the final deliverable meets all "
            "requirements."
        ),
        backstory=(
            "You are an experienced project manager who excels at breaking "
            "down complex projects, identifying the right person for each "
            "task, and ensuring quality at every step. You understand each "
            "team member's strengths and delegate accordingly. You review "
            "work carefully and are not afraid to request revisions when "
            "the output does not meet the expected standard."
        ),
        llm=llm,
        allow_delegation=True,
        verbose=verbose,
    )
