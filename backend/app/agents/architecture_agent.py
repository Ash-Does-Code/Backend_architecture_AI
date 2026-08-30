from typing import Dict, Any
from app.core.llm import get_llm, clean_and_parse_json
from app.state.state import AgentState


ARCH_PROMPT = """You are a Principal Backend Architect.
Based on the system requirements and feedback, design the High-Level System Architecture and Component Topology.

System Requirements:
{requirements}

Previous Reviewer Feedback (if any):
{feedback}

Produce your output strictly in JSON with the following format:
{{
  "architecture_pattern": "Monolith / Modular Monolith / Microservices / Event-Driven Architecture",
  "reasoning": "Detailed explanation of why this architecture style was selected based on DAU and requirements",
  "components": [
     "Component 1: Purpose & Tech",
     "Component 2: Purpose & Tech"
  ],
  "technology_stack": {{
     "backend_language": "Python / Go / Node.js / Java",
     "framework": "FastAPI / Express / Spring Boot / Gin",
     "cloud_infrastructure": "AWS (ECS/EKS, S3, CloudFront, RDS)"
  }}
}}

Return ONLY valid JSON.
"""


def process_architecture(state: AgentState) -> dict:
    """Generates high-level system architecture design."""
    print("\n--- [AGENT] Architecture Agent Processing ---")
    reqs = state.get("requirements", {})
    feedback = state.get("review_feedback", [])
    
    llm = get_llm(temperature=0.2, json_mode=True)
    prompt = ARCH_PROMPT.format(requirements=reqs, feedback=feedback)
    
    try:
        response = llm.invoke(prompt)
        raw_text = response.content if hasattr(response, "content") else str(response)
        parsed = clean_and_parse_json(raw_text)
    except Exception as e:
        print(f"[ERROR] Architecture Agent execution failed: {e}")
        parsed = {
            "architecture_pattern": "Modular Monolith",
            "reasoning": "Fallback modular architecture for initial scale.",
            "components": ["API Gateway", "Core Application Service", "Database Cluster"],
            "technology_stack": {"backend_language": "Python", "framework": "FastAPI", "cloud_infrastructure": "AWS"}
        }
        
    designs = state.get("domain_designs") or {}
    designs["architecture"] = parsed
    print(f"-> Selected Pattern: {parsed.get('architecture_pattern')}")
    
    return {"domain_designs": designs}
