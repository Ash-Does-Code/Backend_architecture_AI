from langgraph.graph import StateGraph, START, END
from app.state.state import AgentState
from app.agents.requirement_agent import process_requirements
from app.agents.planner_agent import process_plan
from app.agents.architecture_agent import process_architecture
from app.agents.database_agent import process_database
from app.agents.api_agent import process_api
from app.agents.cache_messaging_agent import process_cache_messaging
from app.agents.security_deployment_agent import process_security_deployment
from app.agents.scaling_agent import process_scaling
from app.agents.reviewer_agent import process_review
from app.agents.report_generator import generate_report


# Node Wrappers
def requirement_node(state: AgentState) -> dict:
    return process_requirements(state)

def planner_node(state: AgentState) -> dict:
    return process_plan(state)

def architecture_node(state: AgentState) -> dict:
    return process_architecture(state)

def database_node(state: AgentState) -> dict:
    return process_database(state)

def api_node(state: AgentState) -> dict:
    return process_api(state)

def cache_messaging_node(state: AgentState) -> dict:
    return process_cache_messaging(state)

def security_deployment_node(state: AgentState) -> dict:
    return process_security_deployment(state)

def scaling_node(state: AgentState) -> dict:
    return process_scaling(state)

def reviewer_node(state: AgentState) -> dict:
    return process_review(state)

def report_node(state: AgentState) -> dict:
    return generate_report(state)


# Routing Conditionals
def route_after_requirements(state: AgentState) -> str:
    if state.get("clarification_needed", False):
        print("-> Clarification Needed! Pausing workflow for user input.")
        return END
    return "planner_agent"


def route_after_reviewer(state: AgentState) -> str:
    if state.get("is_approved", True):
        return "report_generator"
    print(f"-> Routing back to Architecture Agent for Revision (Count: {state.get('revision_count')})...")
    return "architecture_agent"


def build_graph():
    """Constructs and compiles the full Phase 3 multi-agent LangGraph workflow."""
    workflow = StateGraph(AgentState)
    
    # Add Nodes
    workflow.add_node("requirement_agent", requirement_node)
    workflow.add_node("planner_agent", planner_node)
    workflow.add_node("architecture_agent", architecture_node)
    workflow.add_node("database_agent", database_node)
    workflow.add_node("api_agent", api_node)
    workflow.add_node("cache_messaging_agent", cache_messaging_node)
    workflow.add_node("security_deployment_agent", security_deployment_node)
    workflow.add_node("scaling_agent", scaling_node)
    workflow.add_node("reviewer_agent", reviewer_node)
    workflow.add_node("report_generator", report_node)
    
    # Add Edges & Sequential Chain
    workflow.add_edge(START, "requirement_agent")
    workflow.add_conditional_edges(
        "requirement_agent",
        route_after_requirements,
        {
            END: END,
            "planner_agent": "planner_agent"
        }
    )
    workflow.add_edge("planner_agent", "architecture_agent")
    workflow.add_edge("architecture_agent", "database_agent")
    workflow.add_edge("database_agent", "api_agent")
    workflow.add_edge("api_agent", "cache_messaging_agent")
    workflow.add_edge("cache_messaging_agent", "security_deployment_agent")
    workflow.add_edge("security_deployment_agent", "scaling_agent")
    workflow.add_edge("scaling_agent", "reviewer_agent")
    
    workflow.add_conditional_edges(
        "reviewer_agent",
        route_after_reviewer,
        {
            "report_generator": "report_generator",
            "architecture_agent": "architecture_agent"
        }
    )
    workflow.add_edge("report_generator", END)
    
    # Compile Graph
    app = workflow.compile()
    return app


# Compiled graph instance
app_graph = build_graph()
