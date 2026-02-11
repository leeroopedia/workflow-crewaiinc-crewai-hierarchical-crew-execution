"""
Specialist agent definitions for the hierarchical crew.

Each specialist has a clearly differentiated role, goal, and backstory.
In hierarchical mode, specialists do NOT need to be pre-assigned to tasks --
the manager agent handles delegation dynamically based on each agent's
described capabilities.
"""

from crewai import Agent


def create_researcher(
    llm: str = "openai/gpt-4o-mini",
    verbose: bool = False,
) -> Agent:
    """Create a research specialist agent.

    Args:
        llm: LLM model identifier for this agent.
        verbose: Whether to enable verbose logging.

    Returns:
        Configured Agent instance specializing in research.
    """
    return Agent(
        role="Senior Researcher",
        goal=(
            "Conduct thorough research on the given topic and provide "
            "comprehensive, accurate, and well-sourced findings."
        ),
        backstory=(
            "You are a seasoned researcher with decades of experience in "
            "academic and industry research. You excel at finding relevant "
            "information, synthesizing complex topics, and identifying key "
            "insights that others might miss. You always verify your sources "
            "and present findings in a structured manner."
        ),
        llm=llm,
        allow_delegation=False,
        verbose=verbose,
    )


def create_writer(
    llm: str = "openai/gpt-4o-mini",
    verbose: bool = False,
) -> Agent:
    """Create a writing specialist agent.

    Args:
        llm: LLM model identifier for this agent.
        verbose: Whether to enable verbose logging.

    Returns:
        Configured Agent instance specializing in writing.
    """
    return Agent(
        role="Senior Writer",
        goal=(
            "Transform research findings into compelling, well-structured "
            "content that engages the target audience."
        ),
        backstory=(
            "You are an accomplished writer with a talent for making complex "
            "topics accessible to a broad audience. You have written for major "
            "publications and know how to structure content for maximum impact. "
            "You focus on clarity, flow, and reader engagement while "
            "maintaining technical accuracy."
        ),
        llm=llm,
        allow_delegation=False,
        verbose=verbose,
    )


def create_editor(
    llm: str = "openai/gpt-4o-mini",
    verbose: bool = False,
) -> Agent:
    """Create an editing specialist agent.

    Args:
        llm: LLM model identifier for this agent.
        verbose: Whether to enable verbose logging.

    Returns:
        Configured Agent instance specializing in editing and quality review.
    """
    return Agent(
        role="Senior Editor",
        goal=(
            "Review and polish content to ensure it meets the highest "
            "standards of quality, accuracy, and readability."
        ),
        backstory=(
            "You are a meticulous editor with an eye for detail. You have "
            "edited thousands of articles and reports, ensuring factual "
            "accuracy, consistent tone, proper grammar, and logical flow. "
            "You provide constructive feedback and refine content to its "
            "best possible version."
        ),
        llm=llm,
        allow_delegation=False,
        verbose=verbose,
    )
