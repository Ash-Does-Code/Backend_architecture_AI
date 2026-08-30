import json
from app.state.state import AgentState


def generate_report(state: AgentState) -> dict:
    """Compiles all domain designs into the structured 12-section Markdown Architecture Report."""
    print("\n--- [REPORT GENERATOR] Assembling Final Architecture Report ---")
    
    reqs = state.get("requirements") or {}
    designs = state.get("domain_designs") or {}
    arch = designs.get("architecture") or {}
    db = designs.get("database") or {}
    api = designs.get("api") or {}
    cache_msg = designs.get("cache_messaging") or {}
    sec_dep = designs.get("security_deployment") or {}
    scaling = designs.get("scaling") or {}
    feedback = state.get("review_feedback") or []
    
    cache = cache_msg.get("caching_strategy") or {}
    msg = cache_msg.get("messaging_strategy") or {}
    sec = sec_dep.get("security_design") or {}
    dep = sec_dep.get("deployment_design") or {}
    
    def format_list(items):
        if isinstance(items, list):
            return ", ".join([f"`{item}`" for item in items])
        elif isinstance(items, str):
            return f"`{items}`"
        return "N/A"

    report_md = f"""# System Architecture Report: {reqs.get('application_type', 'Backend Application')}

## 1. Executive Summary
This architecture report defines a production-ready, scalable backend system tailored for **{reqs.get('application_type')}**. 
The design targets an estimated **{reqs.get('target_dau', 'Unspecified')} DAU** using a **{arch.get('architecture_pattern', 'Microservices')}** pattern deployed on **{reqs.get('cloud_provider', 'AWS')}**.

---

## 2. Requirement Analysis
- **Application Type**: {reqs.get('application_type')}
- **Target DAU**: {reqs.get('target_dau')}
- **Target Latency SLA**: {reqs.get('latency_target')}
- **Real-Time Communication Needed**: {reqs.get('realtime_needed')}
- **Cloud Infrastructure**: {reqs.get('cloud_provider')}
- **Authentication Scheme**: {reqs.get('auth_method')}
- **Budget / Constraints**: {reqs.get('budget_constraint', 'None specified')}

---

## 3. High-Level Architecture Topology
- **Pattern Selected**: {arch.get('architecture_pattern')}
- **Architecture Tradeoff Reasoning**: {arch.get('reasoning')}
- **Core Components**:
"""

    for comp in arch.get("components", []):
        if isinstance(comp, dict):
            purpose = comp.get("purpose", comp.get("name", "Component"))
            tech_info = comp.get("tech", comp.get("technology", ""))
            report_md += f"  - **{purpose}**: `{tech_info}`\n" if tech_info else f"  - **{purpose}**\n"
        else:
            report_md += f"  - {comp}\n"
        
    tech = arch.get("technology_stack", {})
    report_md += f"""
- **Primary Tech Stack**:
  - Language / Runtime: `{tech.get('backend_language')}`
  - Web Framework: `{tech.get('framework')}`
  - Cloud Infrastructure: `{tech.get('cloud_infrastructure')}`

---

## 4. Component Breakdown & Service Interactions
Detailed service interactions rely on decoupled REST/gRPC endpoints with event-driven message queues to handle peak load spikes without cascading service failures.

---

## 5. Database Architecture & Storage Design
- **Primary Database**: `{db.get('primary_database')}`
- **Secondary / Search Databases**: {format_list(db.get('secondary_databases', []))}
- **Entity Models & Schema**:
"""

    for model in db.get("entity_models", []):
        if isinstance(model, dict):
            report_md += f"  - **{model.get('entity', 'Entity')}**: `{model.get('fields', '')}` | *Relationships*: {model.get('relationships', 'N/A')}\n"
        else:
            report_md += f"  - {model}\n"
        
    report_md += f"""
- **Indexing Strategy**: {db.get('indexing_strategy')}
- **Partitioning & Replication**: {db.get('partitioning_replication')}

---

## 6. API Specification & Protocols
- **API Style**: `{api.get('api_style')}`
- **Versioning Strategy**: {api.get('versioning')}
- **Pagination**: {api.get('pagination_strategy')}
- **Rate Limiting**: {api.get('rate_limiting')}
- **Key Endpoints**:
"""

    for ep in api.get("key_endpoints", []):
        if isinstance(ep, dict):
            report_md += f"  - `{ep.get('method', 'GET')} {ep.get('path', '/')}` - {ep.get('description', '')}\n"
        else:
            report_md += f"  - {ep}\n"
        
    report_md += f"""
---

## 7. Caching Strategy
- **Technology**: `{cache.get('technology')}`
- **Cache Invalidation Policy**: {cache.get('invalidation_strategy')}
- **TTL Policy**: {cache.get('ttl_policy')}
- **CDN Edge Caching**: {cache.get('cdn')}
- **Key Cache Keys**: {format_list(cache.get('cache_keys', []))}

---

## 8. Asynchronous Messaging & Queue Strategy
- **Message Broker**: `{msg.get('broker')}`
- **Configured Topics**: {format_list(msg.get('topics', []))}
- **Dead Letter Queue (DLQ)**: {msg.get('dead_letter_queue')}
- **Asynchronous Workflows**: {msg.get('asynchronous_workflows')}

---

## 9. Security & Compliance Design
- **Authentication**: {sec.get('authentication')}
- **Authorization**: {sec.get('authorization')}
- **Data Protection**: {sec.get('data_protection')}
- **Secrets Management**: {sec.get('secrets_management')}
- **Security Headers & Policies**: {sec.get('security_headers')}

---

## 10. Deployment & Infrastructure Plan
- **Containerization**: {dep.get('containerization')}
- **Orchestration**: {dep.get('orchestration')}
- **Load Balancer**: {dep.get('load_balancer')}
- **CI/CD Pipeline**: {dep.get('cicd_pipeline')}

---

## 11. Scaling & Capacity Roadmap
"""

    for milestone in scaling.get("scaling_milestones", []):
        if isinstance(milestone, dict):
            report_md += f"### {milestone.get('stage', 'Stage')}\n"
            report_md += f"- **Infrastructure**: {milestone.get('infrastructure', '')}\n"
            report_md += f"- **Known Bottlenecks**: {milestone.get('bottlenecks', '')}\n\n"
        else:
            report_md += f"### Milestone\n- {milestone}\n\n"
        
    report_md += f"""- **Monitoring & Alerting Stack**: {scaling.get('monitoring_alerting')}

---

## 12. Reviewer Feedback & Tradeoff Notes
- **Reviewer Pass Status**: Approved
- **Audited Review Comments**:
"""

    if feedback:
        for fb in feedback:
            report_md += f"  - {fb}\n"
    else:
        report_md += "  - No critical architecture issues detected during automated review.\n"
        
    print("-> Final Architecture Report generated successfully!")
    return {"final_report": report_md}
