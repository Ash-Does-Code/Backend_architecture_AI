from typing import Dict, Any
from app.core.llm import get_llm, clean_and_parse_json
from app.state.state import AgentState


SCALING_PROMPT = """You are a Principal Infrastructure & Capacity Planning Architect.
Design the Scaling Roadmap showing how the architecture evolves across traffic growth milestones.

System Requirements:
{requirements}

Produce your output strictly in JSON with the following format:
{{
  "scaling_milestones": [
     {{
       "stage": "10K DAU (MVP Stage)",
       "infrastructure": "Single Monolith / Microservice instance, single PostgreSQL DB with local Redis cache.",
       "bottlenecks": "Single point of failure on database read load."
     }},
     {{
       "stage": "100K DAU (Growth Stage)",
       "infrastructure": "Introduce ALB load balancing, 2+ app replicas, PostgreSQL Read Replica, Redis Cluster.",
       "bottlenecks": "Synchronous inter-service API calls during high peak traffic."
     }},
     {{
       "stage": "1M DAU (Scale Stage)",
       "infrastructure": "Decompose into Microservices, Kafka event streaming, DB Sharding/Partitioning, CDN static caching.",
       "bottlenecks": "Global latency and cross-region replication."
     }}
  ],
  "monitoring_alerting": "Prometheus + Grafana dashboards, Datadog APM, CloudWatch alarm triggers"
}}

Return ONLY valid JSON.
"""


def process_scaling(state: AgentState) -> dict:
    """Generates scaling roadmap and capacity planning strategy."""
    print("\n--- [AGENT] Scaling Agent Processing ---")
    reqs = state.get("requirements", {})
    designs = state.get("domain_designs") or {}
    
    llm = get_llm(temperature=0.2, json_mode=True)
    prompt = SCALING_PROMPT.format(requirements=reqs)
    
    try:
        response = llm.invoke(prompt)
        raw_text = response.content if hasattr(response, "content") else str(response)
        parsed = clean_and_parse_json(raw_text)
    except Exception as e:
        print(f"[ERROR] Scaling Agent execution failed: {e}")
        parsed = {
            "scaling_milestones": [
                {"stage": "10K DAU", "infrastructure": "Single node + DB"},
                {"stage": "1M DAU", "infrastructure": "Distributed Microservices"}
            ],
            "monitoring_alerting": "Prometheus & Grafana"
        }
        
    designs["scaling"] = parsed
    milestones = len(parsed.get("scaling_milestones", []))
    print(f"-> Generated {milestones} Scaling Roadmap Milestones")
    
    return {"domain_designs": designs}
