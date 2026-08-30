from typing import Dict, Any
from app.core.llm import get_llm, clean_and_parse_json
from app.state.state import AgentState


SEC_DEP_PROMPT = """You are a DevOps & Security Infrastructure Architect.
Design Security policies and Deployment architecture for the backend system.

System Requirements:
{requirements}

Produce your output strictly in JSON with the following format:
{{
  "security_design": {{
     "authentication": "JWT with short-lived access token (15m) + refresh token (7d)",
     "authorization": "Role-Based Access Control (RBAC)",
     "data_protection": "TLS 1.3 in transit, AES-256 for data at rest",
     "secrets_management": "AWS Secrets Manager / HashiCorp Vault",
     "security_headers": "CORS, CSP, HSTS, Rate Limiting"
  }},
  "deployment_design": {{
     "containerization": "Multi-stage Dockerfile (lightweight Alpine base)",
     "orchestration": "Kubernetes / AWS ECS with Horizontal Pod Autoscaler (HPA)",
     "load_balancer": "Application Load Balancer (ALB) with SSL Termination",
     "cicd_pipeline": "GitHub Actions -> Docker Build -> ECR -> Helm Deploy to EKS"
  }}
}}

Return ONLY valid JSON.
"""


def process_security_deployment(state: AgentState) -> dict:
    """Generates Security and Deployment designs."""
    print("\n--- [AGENT] Security & Deployment Agent Processing ---")
    reqs = state.get("requirements", {})
    designs = state.get("domain_designs") or {}
    
    llm = get_llm(temperature=0.2, json_mode=True)
    prompt = SEC_DEP_PROMPT.format(requirements=reqs)
    
    try:
        response = llm.invoke(prompt)
        raw_text = response.content if hasattr(response, "content") else str(response)
        parsed = clean_and_parse_json(raw_text)
    except Exception as e:
        print(f"[ERROR] Security & Deployment Agent execution failed: {e}")
        parsed = {
            "security_design": {"authentication": "JWT", "authorization": "RBAC", "secrets_management": "Env Vars"},
            "deployment_design": {"containerization": "Docker", "orchestration": "AWS ECS", "load_balancer": "ALB"}
        }
        
    designs["security_deployment"] = parsed
    auth_tech = parsed.get("security_design", {}).get("authentication", "JWT")
    dep_tech = parsed.get("deployment_design", {}).get("orchestration", "Docker/ECS")
    print(f"-> Auth: {auth_tech}, Deployment: {dep_tech}")
    
    return {"domain_designs": designs}
