from typing import Dict, Any
from app.core.llm import get_llm, clean_and_parse_json
from app.state.state import AgentState


CACHE_QUEUE_PROMPT = """You are a Distributed Systems & Caching Architect.
Design the Caching and Asynchronous Messaging Queue architecture for the system.

System Requirements:
{requirements}

Produce your output strictly in JSON with the following format:
{{
  "caching_strategy": {{
     "technology": "Redis",
     "cache_keys": ["user_session:{{id}}", "hot_catalog:{{item_id}}"],
     "ttl_policy": "Session: 24h, Static Catalog: 15m",
     "invalidation_strategy": "Write-through / Cache-aside with pub-sub invalidation",
     "cdn": "CloudFront for static assets and API edge caching"
  }},
  "messaging_strategy": {{
     "broker": "Kafka / RabbitMQ / BullMQ",
     "topics": ["order.created", "notification.send", "user.signup"],
     "dead_letter_queue": "Configured DLQ with 3 automatic retries before alerting",
     "asynchronous_workflows": "Order processing, email dispatch, analytics telemetry"
  }}
}}

Return ONLY valid JSON.
"""


def process_cache_messaging(state: AgentState) -> dict:
    """Generates caching and asynchronous messaging queue designs."""
    print("\n--- [AGENT] Cache & Messaging Agent Processing ---")
    reqs = state.get("requirements", {})
    designs = state.get("domain_designs") or {}
    
    llm = get_llm(temperature=0.2, json_mode=True)
    prompt = CACHE_QUEUE_PROMPT.format(requirements=reqs)
    
    try:
        response = llm.invoke(prompt)
        raw_text = response.content if hasattr(response, "content") else str(response)
        parsed = clean_and_parse_json(raw_text)
    except Exception as e:
        print(f"[ERROR] Cache & Messaging Agent execution failed: {e}")
        parsed = {
            "caching_strategy": {"technology": "Redis", "ttl_policy": "15m", "invalidation_strategy": "Cache-aside"},
            "messaging_strategy": {"broker": "RabbitMQ", "topics": ["events"], "dead_letter_queue": "Enabled"}
        }
        
    designs["cache_messaging"] = parsed
    cache_tech = parsed.get("caching_strategy", {}).get("technology", "Redis")
    msg_broker = parsed.get("messaging_strategy", {}).get("broker", "RabbitMQ")
    print(f"-> Cache: {cache_tech}, Queue Broker: {msg_broker}")
    
    return {"domain_designs": designs}
