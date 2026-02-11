#!/usr/bin/env python3
"""
Run a hierarchical crew to produce content on a given topic.

The manager agent coordinates specialist agents (researcher, writer, editor)
to research a topic, write an article, and edit it to publication quality.

Usage:
    python scripts/run_crew.py --topic "The future of renewable energy"
    python scripts/run_crew.py --topic "AI in healthcare" --config config/default.yaml
    python scripts/run_crew.py --topic "Space exploration" --manager-llm openai/gpt-4o
    python scripts/run_crew.py --help
"""

import argparse
import logging
import sys
from pathlib import Path

# Allow imports from project root
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from src.agents.manager import create_manager_agent
from src.agents.specialists import create_editor, create_researcher, create_writer
from src.crew.hierarchical_crew import build_hierarchical_crew
from src.tasks.content_tasks import (
    create_editing_task,
    create_research_task,
    create_writing_task,
)
from src.utils.config import load_config

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s | %(levelname)s | %(name)s | %(message)s",
)
logger = logging.getLogger(__name__)


def main() -> None:
    parser = argparse.ArgumentParser(
        description=__doc__,
        formatter_class=argparse.RawDescriptionHelpFormatter,
    )
    parser.add_argument(
        "--topic",
        type=str,
        required=True,
        help="Topic for the crew to research and write about.",
    )
    parser.add_argument(
        "--config",
        type=str,
        default="config/default.yaml",
        help="Path to YAML configuration file (default: config/default.yaml).",
    )
    parser.add_argument(
        "--manager-llm",
        type=str,
        default=None,
        help="Override the manager LLM model (e.g., openai/gpt-4o).",
    )
    parser.add_argument(
        "--specialist-llm",
        type=str,
        default=None,
        help="Override the specialist agent LLM model.",
    )
    parser.add_argument(
        "--no-custom-manager",
        action="store_true",
        help="Use CrewAI's default manager instead of a custom manager agent.",
    )
    parser.add_argument(
        "--verbose",
        action="store_true",
        help="Enable verbose output showing delegation decisions.",
    )
    args = parser.parse_args()

    # Load configuration
    config = load_config(args.config)
    manager_config = config.get("manager", {})
    specialist_config = config.get("specialists", {})
    crew_config = config.get("crew", {})

    # Resolve LLM models (CLI args override config)
    manager_llm = args.manager_llm or manager_config.get("llm", "openai/gpt-4o")
    specialist_llm = args.specialist_llm or specialist_config.get(
        "llm", "openai/gpt-4o-mini"
    )
    verbose = args.verbose or crew_config.get("verbose", False)
    use_custom_manager = (
        not args.no_custom_manager
        and manager_config.get("use_custom_agent", True)
    )

    logger.info("Topic: %s", args.topic)
    logger.info("Manager LLM: %s", manager_llm)
    logger.info("Specialist LLM: %s", specialist_llm)
    logger.info("Custom manager agent: %s", use_custom_manager)

    # Step 1: Create specialist agents
    logger.info("Creating specialist agents...")
    researcher = create_researcher(llm=specialist_llm, verbose=verbose)
    writer = create_writer(llm=specialist_llm, verbose=verbose)
    editor = create_editor(llm=specialist_llm, verbose=verbose)
    specialists = [researcher, writer, editor]

    # Step 2: Configure manager
    manager_agent = None
    manager_llm_param = None
    if use_custom_manager:
        logger.info("Creating custom manager agent...")
        manager_agent = create_manager_agent(llm=manager_llm, verbose=verbose)
    else:
        logger.info("Using default manager with LLM: %s", manager_llm)
        manager_llm_param = manager_llm

    # Step 3: Define tasks (agent assignment is optional in hierarchical mode)
    logger.info("Defining tasks...")
    research_task = create_research_task(topic=args.topic)
    writing_task = create_writing_task(topic=args.topic)
    editing_task = create_editing_task()
    tasks = [research_task, writing_task, editing_task]

    # Step 4: Assemble hierarchical crew
    logger.info("Assembling hierarchical crew...")
    crew = build_hierarchical_crew(
        agents=specialists,
        tasks=tasks,
        manager_agent=manager_agent,
        manager_llm=manager_llm_param,
        verbose=verbose,
        memory=crew_config.get("memory", False),
        planning=crew_config.get("planning", False),
    )

    # Step 5: Execute
    logger.info("Starting hierarchical crew execution...")
    result = crew.kickoff(inputs={"topic": args.topic})

    # Process output
    logger.info("Execution complete!")
    print("\n" + "=" * 60)
    print("FINAL OUTPUT")
    print("=" * 60)
    print(result.raw)
    print("=" * 60)

    # Show per-task outputs
    if result.tasks_output:
        print(f"\nTask outputs ({len(result.tasks_output)} tasks):")
        for i, task_output in enumerate(result.tasks_output, 1):
            print(f"\n--- Task {i} ---")
            preview = task_output.raw[:200] if task_output.raw else "(empty)"
            print(preview + ("..." if len(task_output.raw or "") > 200 else ""))

    # Show token usage
    if result.token_usage:
        print(f"\nToken usage: {result.token_usage}")


if __name__ == "__main__":
    main()
