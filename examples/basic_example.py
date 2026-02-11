#!/usr/bin/env python3
"""
Basic example: CrewAI hierarchical crew execution in ~40 lines.

This standalone example shows the minimum code needed to set up a
hierarchical crew with a manager agent coordinating two specialists.
"""

from crewai import Agent, Crew, Process, Task


def main() -> None:
    # 1. Define specialist agents
    researcher = Agent(
        role="Researcher",
        goal="Find accurate information on the given topic.",
        backstory="You are an expert researcher who finds reliable information.",
        llm="openai/gpt-4o-mini",
        allow_delegation=False,
    )

    writer = Agent(
        role="Writer",
        goal="Write clear, engaging content based on research findings.",
        backstory="You are a skilled writer who makes complex topics accessible.",
        llm="openai/gpt-4o-mini",
        allow_delegation=False,
    )

    # 2. Define tasks (no agent assignment -- manager delegates)
    research_task = Task(
        description="Research the topic: {topic}. Provide key findings.",
        expected_output="A summary of key findings with supporting details.",
    )

    writing_task = Task(
        description="Write an article about: {topic} using the research.",
        expected_output="A well-structured article of 500+ words.",
    )

    # 3. Assemble hierarchical crew with manager_llm
    crew = Crew(
        agents=[researcher, writer],
        tasks=[research_task, writing_task],
        process=Process.hierarchical,
        manager_llm="openai/gpt-4o",
        verbose=True,
    )

    # 4. Execute
    result = crew.kickoff(inputs={"topic": "The future of quantum computing"})
    print(result.raw)


if __name__ == "__main__":
    main()
