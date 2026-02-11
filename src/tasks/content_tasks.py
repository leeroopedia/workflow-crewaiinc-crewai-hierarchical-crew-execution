"""
Task definitions for the hierarchical content-creation crew.

In hierarchical mode, the `agent` parameter on tasks is OPTIONAL. When omitted,
the manager agent decides at runtime which specialist to assign. Tasks can
still specify context dependencies, expected output, and structured output
models to guide the manager's delegation and quality assessment.
"""

from crewai import Task
from pydantic import BaseModel


class ResearchReport(BaseModel):
    """Structured output for research findings."""

    topic: str
    key_findings: list[str]
    sources: list[str]
    summary: str


def create_research_task(topic: str) -> Task:
    """Create a research task for the given topic.

    The agent field is intentionally left unset so the manager can
    delegate this task to the most suitable specialist.

    Args:
        topic: The topic to research.

    Returns:
        A Task instance describing the research work.
    """
    return Task(
        description=(
            f"Conduct comprehensive research on the following topic: {topic}. "
            "Identify key facts, recent developments, and important context. "
            "Provide well-sourced findings with references where possible."
        ),
        expected_output=(
            "A structured research report with key findings, sources, and "
            "a summary paragraph. The report should be factually accurate "
            "and cover the topic thoroughly."
        ),
    )


def create_writing_task(topic: str) -> Task:
    """Create a writing task that depends on research output.

    Args:
        topic: The topic for the article.

    Returns:
        A Task instance describing the writing work.
    """
    return Task(
        description=(
            f"Write a compelling, well-structured article about: {topic}. "
            "Use the research findings to create engaging content that is "
            "accessible to a general audience while maintaining accuracy. "
            "The article should have a clear introduction, body sections "
            "with subheadings, and a conclusion."
        ),
        expected_output=(
            "A polished article of 800-1200 words with a clear structure, "
            "engaging writing style, and accurate content based on the "
            "research findings."
        ),
    )


def create_editing_task() -> Task:
    """Create an editing/review task for the written content.

    Returns:
        A Task instance describing the editing work.
    """
    return Task(
        description=(
            "Review and edit the article for factual accuracy, grammar, "
            "clarity, tone consistency, and logical flow. Correct any errors "
            "and improve the overall quality. Provide the final polished "
            "version of the article."
        ),
        expected_output=(
            "The final edited article with all corrections applied. The "
            "article should be publication-ready with proper grammar, "
            "consistent tone, and clear structure."
        ),
    )
