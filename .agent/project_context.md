# Project Context: Backend Architecture Agent

## 1. Executive Summary & Vision
The **Backend Architecture Agent** is an AI-powered multi-agent application designed to transform high-level natural language requirements into comprehensive, production-ready backend architecture reports.

Instead of generating single-prompt generic LLM answers, the system orchestrates specialized agents using **LangGraph** to model how a senior backend architect works:
1. **Interactive Requirement Gathering**: Asking targeted follow-up questions to fill missing system constraints (DAU, latency, cloud preferences, budget).
2. **Structured Architectural Planning**: Decomposing requirements into specialized design domain tasks.
3. **Specialized Agent Execution**: Generating detailed designs for Database, APIs, Caching, Messaging, Security, Deployment, and Scaling strategies.
4. **Self-Review & Critique**: Running an automated Reviewer Agent to check for bottlenecks, missing components, cost issues, and security flaws before producing the final report.

This project is designed as a **hands-on learning journey** covering modern multi-agent orchestration, state graph engineering, API design with FastAPI, and frontend integration with Next.js.

---

## 2. Technical Stack Blueprint

| Layer | Technology | Primary Role |
| :--- | :--- | :--- |
| **Agent Orchestration** | LangGraph & LangChain | Managing multi-agent workflows, state management, loops, and conditional branching. |
| **Backend API** | FastAPI + Pydantic | Exposing REST endpoints for triggering agent workflows, handling stream events, and serving reports. |
| **LLM Provider** | OpenAI / Groq / Gemini / Ollama | Flexible model provider layer supporting local/cloud LLMs. |
| **Database & Cache** | PostgreSQL + Redis | Storing report outputs, session states, and caching agent intermediate results. |
| **Frontend UI** | Next.js 14+ (React, Tailwind CSS, shadcn/ui) | Interactive dashboard for answering requirement prompts, inspecting workflow visualizers, and viewing rendered architecture reports. |

---

## 3. Multi-Agent Architecture & StateGraph Design

### State Schema (`AgentState`)
The core workflow is driven by a unified state object passed across nodes in LangGraph:
```python
# Conceptual AgentState structure
class AgentState(TypedDict):
    raw_user_input: str
    requirements: Dict[str, Any]      # Structured JSON from Requirement Agent
    clarification_needed: bool         # Trigger to prompt user for missing info
    clarification_questions: List[str] # Questions generated for missing details
    plan_tasks: List[str]             # List of architecture sub-tasks
    domain_designs: Dict[str, Any]    # Designs: db, api, cache, messaging, security, deployment, scaling
    review_feedback: List[str]        # Feedback from Reviewer Agent
    is_approved: bool                 # Final approval status
    final_report: str                 # Markdown structured output
```

### Workflow Execution DAG
```text
               +----------------------+
               |    User Input        |
               +----------+-----------+
                          |
                          v
               +----------------------+
               |  Requirement Agent   |
               +----------+-----------+
                          |
             [Missing Specs? Yes/No]
             /                     \
      (Needs Info)               (Complete)
           |                          |
           v                          v
  [Wait for User Input]     +------------------+
                            |  Planner Agent   |
                            +--------+---------+
                                     |
                                     v
                       +----------------------------+
                       | Parallel / Sequential      |
                       | Specialist Execution:      |
                       | - Architecture Agent       |
                       | - Database Agent           |
                       | - API Agent                |
                       | - Cache Agent              |
                       | - Messaging Agent          |
                       | - Security Agent           |
                       | - Deployment Agent         |
                       | - Scaling Agent            |
                       +-------------+--------------+
                                     |
                                     v
                            +------------------+
                            |  Reviewer Agent  |
                            +--------+---------+
                                     |
                          [Passes Quality Check?]
                          /                     \
                      (No)                      (Yes)
                       /                           \
        +-------------------------+                 v
        | Feedback Revision Loop  |       +-------------------+
        +-------------------------+       |  Final Report     |
                                          |  Generator        |
                                          +-------------------+
```

---

## 4. Hands-On Decision Points (Interactive Options)

As part of the hands-on learning approach, the developer will participate in key architectural decisions at each milestone:

### Decision 1: Specialist Execution Strategy (Parallel vs. Sequential)
- **Option A (Sequential Chain)**: Specialist agents run one after another. Simpler to debug and trace, ideal for Phase 1.
- **Option B (Parallel Fan-Out/Fan-In in LangGraph)**: Planner splits tasks into sub-graphs executing Database, API, Cache, Messaging, Security in parallel, then merges results. Faster execution, higher concurrency context.

### Decision 2: LLM Framework & Model Abstraction
- **Option A (LangChain ChatModel Interface)**: Standardized `ChatOpenAI`, `ChatGoogleGenerativeAI`, or `ChatOllama` switching via environment variables.
- **Option B (LiteLLM / Direct Provider Wrappers)**: Unified API interface with custom retry handling and cost monitoring.

### Decision 3: Human-In-The-Loop (HITL) Interactivity
- **Option A (CLI / REPL First)**: Interactive Python command line for rapid prototyping and state verification before touching frontend UI.
- **Option B (WebSockets / SSE API First)**: Real-time event streaming directly from FastAPI to Next.js for interactive step-by-step progress.

---

## 5. Development Roadmap & Step-by-Step Guidance

### Phase 1: Project Setup & Environment Foundation
1. Setup Python virtual environment (`venv` or `poetry`) with `fastapi`, `langgraph`, `langchain`, `pydantic`, and `uvicorn`.
2. Define folder structure (`backend/app/agents/`, `backend/app/models/`, `backend/app/api/`).
3. Build `AgentState` Pydantic models & LangGraph base setup.

### Phase 2: Requirement & Planner Agent Prototyping
1. Build the **Requirement Agent** with structured JSON output via Pydantic output parsers.
2. Implement condition branch for clarification questions.
3. Build the **Planner Agent** to translate requirements into actionable design modules.

### Phase 3: Specialist Agents & Review Loop
1. Implement individual specialist agent prompts and nodes (Database, API, Cache, Security, Deployment, Scaling).
2. Implement the **Reviewer Agent** node with critique logic and loop-back mechanisms.
3. Assemble the complete LangGraph `StateGraph` and compile with state persistence.

### Phase 4: FastAPI Web Services & Streaming
1. Expose `POST /api/v1/generate-architecture` and `POST /api/v1/clarify`.
2. Implement streaming response handlers for live graph visualization/updates.

### Phase 5: Next.js Frontend Dashboard
1. Scaffold Next.js client with Tailwind CSS and shadcn/ui.
2. Build input form, interactive clarification step, execution visualizer, and Markdown report viewer.
