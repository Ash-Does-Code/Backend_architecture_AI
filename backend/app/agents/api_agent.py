from typing import Dict, Any
from app.core.llm import get_llm, clean_and_parse_json
from app.state.state import AgentState


API_PROMPT = """You are an API Infrastructure Architect.
Design the API specifications, protocol strategy, and endpoint definitions for the application.

System Requirements:
{requirements}

Database & Architecture Context:
{db_design}

Produce your output strictly in JSON with the following format:
{{
  "api_style": "RESTful / GraphQL / gRPC / WebSockets",
  "key_endpoints": [
     {{
       "method": "POST",
       "path": "/api/v1/auth/login",
       "description": "Authenticate user & issue JWT tokens"
     }},
     {{
       "method": "GET",
       "path": "/api/v1/resource",
       "description": "Fetch resource with pagination (cursor-based)"
     }}
  ],
  "pagination_strategy": "Cursor-based pagination (limit/cursor)",
  "versioning": "URI path versioning (/api/v1/)",
  "rate_limiting": "Token bucket rate limiting (100 req/min per IP)"
}}

Return ONLY valid JSON.
"""


def process_api(state: AgentState) -> dict:
    """Generates API specifications design."""
    print("\n--- [AGENT] API Agent Processing ---")
    reqs = state.get("requirements", {})
    designs = state.get("domain_designs") or {}
    db_design = designs.get("database", {})
    
    llm = get_llm(temperature=0.2, json_mode=True)
    prompt = API_PROMPT.format(requirements=reqs, db_design=db_design)
    
    try:
        response = llm.invoke(prompt)
        raw_text = response.content if hasattr(response, "content") else str(response)
        parsed = clean_and_parse_json(raw_text)
    except Exception as e:
        print(f"[ERROR] API Agent execution failed: {e}")
        parsed = {
            "api_style": "RESTful API",
            "key_endpoints": [{"method": "GET", "path": "/api/v1/health", "description": "Health check"}],
            "pagination_strategy": "Offset pagination",
            "versioning": "URI versioning",
            "rate_limiting": "60 req/min"
        }
        
    designs["api"] = parsed
    print(f"-> API Style: {parsed.get('api_style')}, Endpoints Count: {len(parsed.get('key_endpoints', []))}")
    
    return {"domain_designs": designs}
