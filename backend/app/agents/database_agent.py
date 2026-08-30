from typing import Dict, Any
from app.core.llm import get_llm, clean_and_parse_json
from app.state.state import AgentState


DB_PROMPT = """You are a Database Architect.
Design the database architecture, schema entities, indexing, and storage strategy for the given system.

System Requirements:
{requirements}

High-Level Architecture:
{arch_design}

Produce your output strictly in JSON with the following format:
{{
  "primary_database": "PostgreSQL / MySQL / MongoDB",
  "secondary_databases": ["Redis", "Elasticsearch"],
  "entity_models": [
     {{
       "entity": "User",
       "fields": "id, email, password_hash, created_at",
       "relationships": "One-to-Many with Orders"
     }},
     {{
       "entity": "Order",
       "fields": "id, user_id, status, total_amount, created_at",
       "relationships": "Many-to-One with User"
     }}
  ],
  "indexing_strategy": "B-Tree indexes on user_id, created_at, compound index on (status, created_at)",
  "partitioning_replication": "Read-replicas for heavy read traffic, hash partitioning on user_id if DAU > 500K"
}}

Return ONLY valid JSON.
"""


def process_database(state: AgentState) -> dict:
    """Generates database architecture design."""
    print("\n--- [AGENT] Database Agent Processing ---")
    reqs = state.get("requirements", {})
    designs = state.get("domain_designs") or {}
    arch_design = designs.get("architecture", {})
    
    llm = get_llm(temperature=0.2, json_mode=True)
    prompt = DB_PROMPT.format(requirements=reqs, arch_design=arch_design)
    
    try:
        response = llm.invoke(prompt)
        raw_text = response.content if hasattr(response, "content") else str(response)
        parsed = clean_and_parse_json(raw_text)
    except Exception as e:
        print(f"[ERROR] Database Agent execution failed: {e}")
        parsed = {
            "primary_database": "PostgreSQL",
            "secondary_databases": ["Redis"],
            "entity_models": [{"entity": "CoreEntity", "fields": "id, data, created_at", "relationships": "N/A"}],
            "indexing_strategy": "B-Tree indexes on primary key and query filters.",
            "partitioning_replication": "Primary-Replica setup with 1 read replica."
        }
        
    designs["database"] = parsed
    print(f"-> Primary DB: {parsed.get('primary_database')}, Secondary: {parsed.get('secondary_databases')}")
    
    return {"domain_designs": designs}
