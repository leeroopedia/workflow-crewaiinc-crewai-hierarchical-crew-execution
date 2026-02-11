#!/usr/bin/env python3
"""
Minimal example: hierarchical crew using manager_llm (no custom manager agent).

This demonstrates the simpler approach where you provide only a `manager_llm`
parameter and let CrewAI create the default manager agent automatically.

Usage:
    python scripts/run_with_manager_llm.py --topic "Climate change solutions"
    python scripts/run_with_manager_llm.py --help
"""

import argparse
import logging
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from src.agents.specialists import create_editor, create_researcher, create_writer
from src.crew.hierarchical_crew import build_hierarchical_crew
from src.tasks.content_tasks import (
    create_editing_task,
    create_research_task,
    create_writing_task,
)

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
        default="The impact of artificial intelligence on education",
        help="Topic for research and content creation.",
    )
    parser.add_argument(
        "--manager-llm",
        type=str,
        default="openai/gpt-4o",
        help="LLM for the auto-created manager agent.",
    )
    args = parser.parse_args()

    # Create specialist agents
    specialists = [
        create_researcher(verbose=True),
        create_writer(verbose=True),
        create_editor(verbose=True),
    ]

    # Define tasks -- no agent assignment; the manager decides
    tasks = [
        create_research_task(topic=args.topic),
        create_writing_task(topic=args.topic),
        create_editing_task(),
    ]

    # Build crew with manager_llm (CrewAI creates the manager automatically)
    crew = build_hierarchical_crew(
        agents=specialists,
        tasks=tasks,
        manager_llm=args.manager_llm,
        verbose=True,
    )

    logger.info("Kicking off hierarchical crew with auto-created manager...")
    result = crew.kickoff(inputs={"topic": args.topic})

    print("\n" + "=" * 60)
    print("RESULT")
    print("=" * 60)
    print(result.raw)


if __name__ == "__main__":
    main()
