"""Tests for hierarchical crew assembly logic."""

import pytest

from src.agents.manager import create_manager_agent
from src.agents.specialists import create_editor, create_researcher, create_writer
from src.crew.hierarchical_crew import build_hierarchical_crew
from src.tasks.content_tasks import (
    create_editing_task,
    create_research_task,
    create_writing_task,
)


def test_build_crew_requires_manager():
    """Crew assembly should fail without manager_agent or manager_llm."""
    agents = [create_researcher(), create_writer()]
    tasks = [create_research_task("test topic")]

    with pytest.raises(ValueError, match="manager_agent.*manager_llm"):
        build_hierarchical_crew(agents=agents, tasks=tasks)


def test_create_specialist_agents():
    """Specialist agents should have correct roles and no delegation."""
    researcher = create_researcher()
    writer = create_writer()
    editor = create_editor()

    assert researcher.role == "Senior Researcher"
    assert writer.role == "Senior Writer"
    assert editor.role == "Senior Editor"
    assert not researcher.allow_delegation
    assert not writer.allow_delegation
    assert not editor.allow_delegation


def test_create_manager_agent():
    """Manager agent should allow delegation."""
    manager = create_manager_agent()
    assert manager.role == "Project Manager"
    assert manager.allow_delegation is True


def test_create_tasks_without_agent():
    """Tasks in hierarchical mode should not require an agent."""
    research = create_research_task("test")
    writing = create_writing_task("test")
    editing = create_editing_task()

    assert research.agent is None
    assert writing.agent is None
    assert editing.agent is None
