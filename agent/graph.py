from langgraph.graph import (
    StateGraph,
    START,
    END,
)

from langgraph.checkpoint.memory import MemorySaver

from agent.state import AgentState

from agent.nodes import (
    extract_requirements,
    check_clarification,
    ask_clarification,
    route_clarification,
    create_search_plan,
    fetch_jobs,
    check_postings,
    broaden_search,
    analyse_jobs,
    generate_market_brief,
)


def build_graph():

    workflow = StateGraph(AgentState)

    # Register all nodes

    workflow.add_node(
        "extract_requirements",
        extract_requirements
    )

    workflow.add_node(
        "check_clarification",
        check_clarification
    )

    workflow.add_node(
        "ask_clarification",
        ask_clarification
    )

    workflow.add_node(
        "create_search_plan",
        create_search_plan
    )

    workflow.add_node(
        "fetch_jobs",
        fetch_jobs
    )

    workflow.add_node(
        "broaden_search",
        broaden_search
    )

    workflow.add_node(
        "analyse_jobs",
        analyse_jobs
    )

    workflow.add_node(
        "generate_market_brief",
        generate_market_brief
    )

    # Start workflow

    workflow.add_edge(
        START,
        "extract_requirements"
    )

    workflow.add_edge(
        "extract_requirements",
        "check_clarification"
    )

    # Human-in-the-loop routing

    workflow.add_conditional_edges(
        "check_clarification",
        route_clarification,
        {
            "clarify": "ask_clarification",
            "search": "create_search_plan",
        }
    )

    workflow.add_edge(
        "ask_clarification",
        "extract_requirements"
    )

    # Search workflow

    workflow.add_edge(
        "create_search_plan",
        "fetch_jobs"
    )

    # Automatic retry routing

    workflow.add_conditional_edges(
        "fetch_jobs",
        check_postings,
        {
            "retry": "broaden_search",
            "analyse": "analyse_jobs",
        }
    )

    workflow.add_edge(
        "broaden_search",
        "fetch_jobs"
    )

    # Market analysis and report

    workflow.add_edge(
        "analyse_jobs",
        "generate_market_brief"
    )

    workflow.add_edge(
        "generate_market_brief",
        END
    )

    # Checkpoint for pause and resume

    memory = MemorySaver()

    return workflow.compile(
        checkpointer=memory
    )


graph = build_graph()