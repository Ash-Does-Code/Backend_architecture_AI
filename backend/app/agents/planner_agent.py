from typing import List, Dict, Any
from app.core.llm import get_llm, clean_and_parse_json
from app.state.state import AgentState


PLANNER_PROMPT = """You are a Lead Backend Architect & System Planner.
Given the following structured backend requirements, generate a step-by-step list of specific architecture design tasks required to complete the system design.

System Requirements:
{requirements}

Produce your output strictly in JSON format as follows:
{{
  "plan_tasks": [
     "1. Design High-Level System Topology & Microservices/Monolith boundaries",
     "2. Design Relational (PostgreSQL) and NoSQL (MongoDB/Redis) Data Models",
     "3. Design RESTful & WebSocket API Endpoint specifications",
     "4. Design Caching Strategy (Redis TTL, invalidation, CDN)",
     "5. Design Async Message Queue architecture (Kafka/RabbitMQ/BullMQ)",
     "6. Design Authentication (JWT/OAuth2) & Security Policies",
     "7. Design Containerized Deployment (Docker/Kubernetes) & CI/CD",
     "8. Design Traffic Scaling & Failover Roadmap (10K to 1M DAU)"
  ]
}}

Return ONLY valid JSON.
"""


def process_plan(state: AgentState) -> dict:
    """Processes system requirements using LLM to output a list of architecture plan tasks."""
    print("\n--- [AGENT] Planner Agent Processing ---")
    reqs = state.get("requirements", {})
    
    llm = get_llm(temperature=0.1, json_mode=True)
    prompt = PLANNER_PROMPT.format(requirements=reqs)
    
    try:
        response = llm.invoke(prompt)
        raw_text = response.content if hasattr(response, "content") else str(response)
        parsed = clean_and_parse_json(raw_text)
        tasks: List[str] = parsed.get("plan_tasks", [])
    except Exception as e:
        print(f"[ERROR] Planner Agent execution failed: {e}")
        tasks = []
        
    # Default task list fallback if LLM returns empty
    if not tasks:
        app_type = reqs.get("application_type", "Backend Application")
        tasks = [
            f"1. Design High-Level System Architecture for {app_type}",
            "2. Design Database Schema & Storage Strategy",
            "3. Design API Specifications & Endpoints",
            "4. Design Caching & In-Memory Layer",
            "5. Design Asynchronous Messaging & Task Queue",
            "6. Design Security, Authentication & Authorization",
            "7. Design Deployment & Infrastructure Plan",
            "8. Design Scaling Roadmap (10K -> 1M Users)"
        ]
        
    print(f"-> Planned {len(tasks)} Architectural Sub-Tasks:")
    for task in tasks:
        print(f"   • {task}")
        
    return {"plan_tasks": tasks}
