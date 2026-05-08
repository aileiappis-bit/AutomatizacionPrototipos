from importlib.util import find_spec
from typing import Any

if find_spec("langgraph"):
    from langgraph.graph import END, StateGraph
else:
    END = "__end__"
    StateGraph = None

from app.agents.implementations import (
    AngularArchitectureAgent,
    AngularCodeGeneratorAgent,
    DatabaseAgent,
    DeploymentAgent,
    DomainModelAgent,
    DotNetArchitectureAgent,
    DotNetCodeGeneratorAgent,
    IntegrationAgent,
    PackagingAgent,
    RequirementsExtractionAgent,
    SRSAgent,
    TranscriptionAgent,
    ValidationAgent,
)

REQUIREMENTS_PIPELINE = [
    TranscriptionAgent(),
    RequirementsExtractionAgent(),
    SRSAgent(),
]

PIPELINE = [
    TranscriptionAgent(),
    RequirementsExtractionAgent(),
    SRSAgent(),
    DomainModelAgent(),
    AngularArchitectureAgent(),
    DotNetArchitectureAgent(),
    DatabaseAgent(),
    AngularCodeGeneratorAgent(),
    DotNetCodeGeneratorAgent(),
    IntegrationAgent(),
    ValidationAgent(),
    PackagingAgent(),
    DeploymentAgent(),
]


async def run_requirements_pipeline(initial_state: dict[str, Any]) -> dict[str, Any]:
    state = dict(initial_state)
    for agent in REQUIREMENTS_PIPELINE:
        result = await agent.run(state)
        state.update(result.payload)
        state.setdefault("agent_trace", []).append(result.model_dump())
    return state


async def run_generation_pipeline(initial_state: dict[str, Any]) -> dict[str, Any]:
    state = dict(initial_state)
    pipeline = PIPELINE[1:] if state.get("transcript") else PIPELINE
    for agent in pipeline:
        result = await agent.run(state)
        state.update(result.payload)
        state.setdefault("agent_trace", []).append(result.model_dump())
    return state


def build_langgraph_workflow():
    """Build a LangGraph-compatible DAG for production orchestration."""
    if StateGraph is None:
        return None
    graph = StateGraph(dict)

    def make_node(agent):
        async def node(state: dict[str, Any]) -> dict[str, Any]:
            result = await agent.run(state)
            state.update(result.payload)
            return state

        return node

    previous = None
    for agent in PIPELINE:
        graph.add_node(agent.name, make_node(agent))
        if previous:
            graph.add_edge(previous, agent.name)
        previous = agent.name
    graph.set_entry_point(PIPELINE[0].name)
    graph.add_edge(PIPELINE[-1].name, END)
    return graph.compile()
