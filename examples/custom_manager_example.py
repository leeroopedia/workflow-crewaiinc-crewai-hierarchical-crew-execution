#!/usr/bin/env python3
"""
Custom manager example: full control over the manager agent.

Shows how to define a custom manager agent with specific role, goal, and
backstory instead of relying on CrewAI's default manager. This gives you
more control over delegation behavior and coordination style.
"""

from crewai import Agent, Crew, Process, Task


def main() -> None:
    # Specialist agents
    analyst = Agent(
        role="Data Analyst",
        goal="Analyze data and extract meaningful insights.",
        backstory=(
            "You are a data analyst with expertise in statistical analysis "
            "and data visualization. You excel at finding patterns in data."
        ),
        llm="openai/gpt-4o-mini",
        allow_delegation=False,
    )

    strategist = Agent(
        role="Business Strategist",
        goal="Develop actionable business strategies based on data insights.",
        backstory=(
            "You are a business strategist who translates data insights "
            "into concrete, actionable recommendations for stakeholders."
        ),
        llm="openai/gpt-4o-mini",
        allow_delegation=False,
    )

    # Custom manager agent
    # NOTE: Manager must NOT have tools and must NOT be in the agents list.
    manager = Agent(
        role="Strategy Director",
        goal=(
            "Coordinate the analysis and strategy team to deliver a "
            "comprehensive business intelligence report."
        ),
        backstory=(
            "You are a seasoned director who understands both data analysis "
            "and business strategy. You delegate analysis work to the analyst "
            "and strategy work to the strategist, reviewing each output "
            "before accepting it."
        ),
        llm="openai/gpt-4o",
        allow_delegation=True,
    )

    # Tasks -- agent is optional in hierarchical mode
    analysis_task = Task(
        description=(
            "Analyze the current trends in {industry} and identify the "
            "top 3 growth opportunities and top 3 risks."
        ),
        expected_output=(
            "A structured analysis with growth opportunities and risks, "
            "each supported by data points or reasoning."
        ),
    )

    strategy_task = Task(
        description=(
            "Based on the analysis, develop a strategic plan for a company "
            "entering the {industry} market. Include timeline and priorities."
        ),
        expected_output=(
            "A strategic plan with prioritized actions, timeline, and "
            "expected outcomes for each recommendation."
        ),
    )

    # Assemble with custom manager_agent
    crew = Crew(
        agents=[analyst, strategist],
        tasks=[analysis_task, strategy_task],
        process=Process.hierarchical,
        manager_agent=manager,
        verbose=True,
    )

    result = crew.kickoff(inputs={"industry": "electric vehicles"})

    print("\n" + "=" * 60)
    print("STRATEGIC REPORT")
    print("=" * 60)
    print(result.raw)

    if result.token_usage:
        print(f"\nToken usage: {result.token_usage}")


if __name__ == "__main__":
    main()
