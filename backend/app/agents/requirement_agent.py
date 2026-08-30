import re
from typing import Dict, Any, List, Optional
from app.core.llm import get_llm, clean_and_parse_json
from app.state.state import AgentState, SystemRequirements


REQUIREMENT_PROMPT = """You are a Senior Backend Architect specializing in requirement gathering.
Analyze the user's backend request and convert it into a structured JSON object.

User Request:
"{user_input}"

Provide your output strictly in JSON with the following keys:
{{
  "application_type": "Brief name or type of application (e.g. Food Delivery, E-commerce, Real-Time Chat)",
  "target_dau": integer_value_in_numbers_or_null (extract exact DAU number e.g. 2000000 for 2 million, 500000 for 500k, or null if completely unspecified),
  "cloud_provider": "AWS / GCP / Azure / Multi-cloud" (default to AWS if unspecified),
  "latency_target": "<100ms / <200ms / standard" (default to <200ms if unspecified),
  "realtime_needed": true/false (true if real-time tracking, live updates, WebSockets, or live chat are required),
  "auth_method": "JWT / OAuth2 / Session",
  "budget_constraint": "estimated budget string or null if unspecified",
  "additional_notes": "any extra technical context",
  "clarification_questions": [
     "question 1 (ONLY include if core application requirements are missing. Return empty array [] if sufficient details are present or if this is a follow-up clarification)."
  ]
}}

Return ONLY valid JSON.
"""


def extract_dau_from_text(text: str) -> Optional[int]:
    """Parses daily active users (DAU) from natural language input (e.g. '2 million DAU', '500k users')."""
    if not text:
        return None
        
    dau_matches = re.findall(
        r'(\d+(?:[.,]\d+)?)\s*(million|m|billion|b|thousand|k)?\s*(?:daily active users|dau|users|active users)?',
        text,
        re.IGNORECASE
    )
    # Filter matches to find non-empty matches containing DAU or scale indicators
    for num_str, unit in dau_matches:
        if not num_str:
            continue
        try:
            num = float(num_str.replace(',', ''))
            unit_lower = unit.lower() if unit else ''
            if unit_lower in ['million', 'm']:
                return int(num * 1_000_000)
            elif unit_lower in ['billion', 'b']:
                return int(num * 1_000_000_000)
            elif unit_lower in ['thousand', 'k']:
                return int(num * 1_000)
            elif 'dau' in text.lower() or 'daily active' in text.lower():
                return int(num)
        except ValueError:
            continue
            
    return None


def process_requirements(state: AgentState) -> dict:
    """Processes user input using LLM to extract structured SystemRequirements and clarification questions."""
    print("\n--- [AGENT] Requirement Agent Processing ---")
    user_input = state.get("raw_user_input", "")
    existing_reqs = state.get("requirements") or {}
    clarification_count = state.get("clarification_count", 0) or 0
    has_clarification_context = "Additional User Clarification:" in user_input or clarification_count > 0
    
    llm = get_llm(temperature=0.1, json_mode=True)
    prompt = REQUIREMENT_PROMPT.format(user_input=user_input)
    
    try:
        response = llm.invoke(prompt)
        raw_text = response.content if hasattr(response, "content") else str(response)
        parsed_data = clean_and_parse_json(raw_text)
    except Exception as e:
        print(f"[ERROR] Requirement Agent execution failed: {e}")
        parsed_data = {}
        
    # Extract questions
    questions: List[str] = parsed_data.get("clarification_questions", [])
    if not isinstance(questions, list):
        questions = []
        
    # If user already provided clarification or reached clarification threshold, suppress questions
    if has_clarification_context:
        questions = []
        
    # Clean parsed_data by removing clarification_questions from system requirements dict
    req_dict = {k: v for k, v in parsed_data.items() if k != "clarification_questions"}
    
    # Fallback/Regex fix for target_dau if text explicitly specifies it
    parsed_dau = extract_dau_from_text(user_input)
    if parsed_dau is not None:
        req_dict["target_dau"] = parsed_dau
        
    # Merge existing and newly parsed requirements
    merged_reqs = {**existing_reqs, **req_dict}
    
    # Validate against SystemRequirements schema fallback
    try:
        validated_reqs = SystemRequirements(**merged_reqs).model_dump()
    except Exception:
        validated_reqs = merged_reqs or {"application_type": user_input}
        
    needs_clarification = len(questions) > 0
    
    print(f"-> Extracted Application Type: {validated_reqs.get('application_type')}")
    print(f"-> Target DAU: {validated_reqs.get('target_dau')}")
    print(f"-> Realtime Needed: {validated_reqs.get('realtime_needed')}")
    if questions:
        print(f"-> Generated Clarification Questions: {questions}")
        
    return {
        "requirements": validated_reqs,
        "clarification_needed": needs_clarification,
        "clarification_questions": questions if needs_clarification else []
    }

