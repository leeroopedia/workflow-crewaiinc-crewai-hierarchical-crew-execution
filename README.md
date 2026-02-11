# CrewAI Hierarchical Crew Execution

> Configure a multi-agent crew where a manager agent autonomously coordinates, delegates, and validates work across specialized worker agents.

## Overview

### What is this?

This workflow sets up a **hierarchical multi-agent system** using [CrewAI](https://github.com/crewAIInc/crewAI). Instead of running tasks in a fixed sequence, a manager agent receives all tasks and decides which specialist agent should handle each one. The manager reviews results, can re-delegate if quality is insufficient, and synthesizes the final output.

### Why use this?

In a standard sequential crew, you must pre-assign every task to a specific agent. This works for simple pipelines but breaks down when:

- **Optimal assignment depends on intermediate results** -- the best agent for task 3 might change based on what task 2 produced.
- **Quality review is needed between steps** -- a manager can catch issues and re-delegate before they propagate.
- **Agents have overlapping capabilities** -- a coordination layer picks the right specialist dynamically.

The hierarchical process adds an autonomous coordination layer that handles these scenarios.

### When to use this?

Use hierarchical execution when your workflow benefits from dynamic task routing and quality oversight. Choose sequential execution for simpler, predictable pipelines.

**Example use cases:**

- **Content production** -- a manager coordinates researchers, writers, and editors, routing work based on topic expertise.
- **Business analysis** -- a director delegates data analysis and strategy development to the right specialists.
- **Software development** -- a tech lead assigns coding, review, and testing tasks based on agent specializations.
- **Customer support** -- a supervisor routes tickets to agents with the right domain knowledge.

---

## Quick Start

### Prerequisites

- Python 3.10+
- An OpenAI API key (or another LLM provider supported by [LiteLLM](https://docs.litellm.ai/docs/providers))

### Installation

```bash
git clone https://github.com/leeroopedia/workflow-crewaiinc-crewai-hierarchical-crew-execution.git
cd workflow-crewaiinc-crewai-hierarchical-crew-execution
pip install -r requirements.txt
```

### Set your API key

```bash
cp .env.example .env
# Edit .env and add your OPENAI_API_KEY
```

### Basic Usage

```bash
# Run the full crew on a topic
python scripts/run_crew.py --topic "The future of renewable energy"

# Use verbose mode to see delegation decisions
python scripts/run_crew.py --topic "AI in healthcare" --verbose

# Use CrewAI's default manager instead of a custom one
python scripts/run_crew.py --topic "Space exploration" --no-custom-manager

# Override LLM models
python scripts/run_crew.py --topic "Quantum computing" \
    --manager-llm openai/gpt-4o \
    --specialist-llm openai/gpt-4o-mini
```

---

## Project Structure

```
workflow-crewaiinc-crewai-hierarchical-crew-execution/
├── README.md
├── requirements.txt
├── .env.example
├── .gitignore
├── config/
│   └── default.yaml              # Crew configuration (LLMs, flags)
├── src/
│   ├── __init__.py
│   ├── agents/
│   │   ├── __init__.py
│   │   ├── specialists.py        # Specialist agent definitions
│   │   └── manager.py            # Custom manager agent definition
│   ├── tasks/
│   │   ├── __init__.py
│   │   └── content_tasks.py      # Task definitions (no pre-assigned agent)
│   ├── crew/
│   │   ├── __init__.py
│   │   └── hierarchical_crew.py  # Crew assembly with Process.hierarchical
│   └── utils/
│       ├── __init__.py
│       └── config.py             # YAML config loader with env overrides
├── scripts/
│   ├── run_crew.py               # Main entry point (full options)
│   └── run_with_manager_llm.py   # Minimal entry point (manager_llm only)
├── examples/
│   ├── basic_example.py          # Standalone ~40-line example
│   └── custom_manager_example.py # Custom manager agent example
└── tests/
    ├── __init__.py
    └── test_crew_assembly.py     # Unit tests for crew assembly
```

**Why this structure?** The workflow has three distinct concerns -- defining agents, defining tasks, and assembling the crew -- which map naturally to the `src/agents/`, `src/tasks/`, and `src/crew/` directories. Entry points in `scripts/` keep runnable code separate from library code. The `examples/` directory provides self-contained reference implementations.

---

## Configuration

### Config File

Edit `config/default.yaml` to change default behavior:

```yaml
manager:
  llm: "openai/gpt-4o"           # LLM for the manager agent
  use_custom_agent: true          # true = custom agent, false = CrewAI default

specialists:
  llm: "openai/gpt-4o-mini"      # LLM for specialist agents

crew:
  verbose: true                   # Log delegation decisions
  memory: false                   # Cross-task memory retention
  planning: false                 # Manager creates strategy before delegating
```

### Environment Variables

Set these in `.env` or export them:

| Variable | Description | Default |
|----------|-------------|---------|
| `OPENAI_API_KEY` | OpenAI API key (required) | — |
| `MANAGER_LLM` | Override manager LLM model | `openai/gpt-4o` |
| `SPECIALIST_LLM` | Override specialist LLM model | `openai/gpt-4o-mini` |

### Key Parameters

| Parameter | Description | Default |
|-----------|-------------|---------|
| `process` | Must be `Process.hierarchical` for this workflow | `Process.hierarchical` |
| `manager_agent` | Custom manager Agent instance | `None` |
| `manager_llm` | LLM for auto-created manager (alternative to `manager_agent`) | `None` |
| `verbose` | Show delegation decisions in logs | `False` |
| `memory` | Enable memory across tasks | `False` |
| `planning` | Manager creates execution plan first | `False` |

---

## Detailed Usage

### Step-by-Step Guide

The hierarchical crew execution follows five steps:

#### 1. Define Specialist Agents

Create agents with distinct roles. Specialists should **not** have `allow_delegation=True` -- only the manager delegates.

```python
from crewai import Agent

researcher = Agent(
    role="Senior Researcher",
    goal="Find accurate, comprehensive information.",
    backstory="Expert researcher with decades of experience.",
    llm="openai/gpt-4o-mini",
    allow_delegation=False,
)
```

#### 2. Configure the Manager

**Option A: Custom manager agent** (more control)

```python
manager = Agent(
    role="Project Manager",
    goal="Coordinate the team to produce high-quality output.",
    backstory="Experienced manager who delegates effectively.",
    llm="openai/gpt-4o",
    allow_delegation=True,
    # NOTE: Do NOT assign tools -- CrewAI adds delegation tools automatically
)
```

**Option B: Manager LLM** (simpler)

```python
# Pass manager_llm to Crew instead of manager_agent
crew = Crew(..., manager_llm="openai/gpt-4o")
```

#### 3. Define Tasks

In hierarchical mode, the `agent` parameter is **optional**. The manager decides who handles each task at runtime.

```python
from crewai import Task

task = Task(
    description="Research the topic: {topic}",
    expected_output="A structured summary of key findings.",
    # agent=... is intentionally omitted
)
```

#### 4. Assemble the Crew

```python
from crewai import Crew, Process

crew = Crew(
    agents=[researcher, writer, editor],
    tasks=[research_task, writing_task, editing_task],
    process=Process.hierarchical,
    manager_agent=manager,  # or manager_llm="openai/gpt-4o"
    verbose=True,
)
```

#### 5. Execute

```python
result = crew.kickoff(inputs={"topic": "Renewable energy trends"})
print(result.raw)
```

### How Delegation Works

During execution, the manager agent receives **DelegateWorkTool** and **AskQuestionTool** automatically:

- **DelegateWorkTool** -- assigns a task to a specialist by role name, with context.
- **AskQuestionTool** -- asks a specialist a clarifying question before delegating.

The manager uses its LLM to reason about which specialist is best suited for each task, delegates work, reviews the output, and can re-delegate if quality is insufficient.

### Important Rules

1. **Manager agent must NOT be in the `agents` list** -- it coordinates the list, not part of it.
2. **Manager agent must NOT have tools** -- CrewAI assigns delegation tools automatically.
3. **Either `manager_agent` or `manager_llm` is required** -- you must provide one.
4. **Use a capable LLM for the manager** -- it needs strong reasoning for delegation decisions.

---

## Development

### Running Tests

```bash
pip install pytest
pytest tests/ -v
```

### Code Style

The project uses standard Python conventions with type hints on all function signatures.

---

## References

- [CrewAI GitHub Repository](https://github.com/crewAIInc/crewAI)
- [CrewAI Documentation](https://docs.crewai.com)
- [Hierarchical Process Documentation](https://docs.crewai.com/core-concepts/Processes)
- [CrewAI Agent Configuration](https://docs.crewai.com/core-concepts/Agents)

---

## License

MIT
