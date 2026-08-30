import argparse
import sys
import os

# Ensure backend root is on sys.path
sys.path.insert(0, os.path.abspath(os.path.dirname(__file__)))

from app.graph.workflow import app_graph
from app.state.state import AgentState


def parse_args():
    parser = argparse.ArgumentParser(
        description="Backend Architecture Agent CLI - Multi-Agent System Design Generator"
    )
    parser.add_argument(
        "--prompt", "-p",
        type=str,
        default="",
        help="Backend project requirements prompt (enables non-interactive mode if provided)."
    )
    parser.add_argument(
        "--out", "-o",
        type=str,
        default="",
        help="Output markdown file path (defaults to architecture_report.md in backend directory)."
    )
    parser.add_argument(
        "--non-interactive", "--no-input",
        action="store_true",
        help="Run in non-interactive mode without prompting for user clarification."
    )
    return parser.parse_args()


def run_cli():
    args = parse_args()

    print("==================================================")
    print("   Backend Architecture Agent - CLI (Phase 3)    ")
    print("==================================================")
    
    prompt = args.prompt.strip()
    if not prompt:
        prompt = input("\nEnter backend project requirements (or press Enter for default): ").strip()
        if not prompt:
            prompt = "Design an Amazon-like e-commerce backend supporting 2 million daily active users with secure payments."
            print(f"Using default prompt: '{prompt}'")
    else:
        print(f"\nUsing prompt: '{prompt}'")
        
    current_state: AgentState = {
        "raw_user_input": prompt,
        "requirements": None,
        "clarification_needed": False,
        "clarification_questions": [],
        "clarification_count": 0,
        "plan_tasks": [],
        "domain_designs": {},
        "review_feedback": [],
        "revision_count": 0,
        "is_approved": False,
        "final_report": ""
    }
    
    print("\n[INFO] Starting Multi-Agent LangGraph execution...\n")
    output = app_graph.invoke(current_state)
    
    # Handle Clarification Loop if needed
    max_clarifications = 2
    clarification_count = 0
    while output.get("clarification_needed") and clarification_count < max_clarifications:
        clarification_count += 1
        print("\n==================================================")
        print("          Clarification Required                 ")
        print("==================================================")
        questions = output.get("clarification_questions", [])
        for idx, q in enumerate(questions, 1):
            print(f" {idx}. {q}")
            
        if args.non_interactive or args.prompt:
            print("\n[INFO] Non-interactive mode: proceeding with standard defaults for missing specs.")
            output["clarification_needed"] = False
            output["clarification_count"] = clarification_count
            output = app_graph.invoke(output)
            break
        else:
            print("\nPlease provide additional details to clarify missing specs:")
            user_response = input("> ").strip()
            
            # Merge context and re-run workflow
            output["raw_user_input"] += f"\nAdditional User Clarification: {user_response}"
            output["clarification_needed"] = False
            output["clarification_count"] = clarification_count
            print("\n[INFO] Resuming workflow with clarified context...\n")
            output = app_graph.invoke(output)
        
    print("\n==================================================")
    print("             FINAL SYSTEM ARCHITECTURE REPORT     ")
    print("==================================================")
    final_report = output.get("final_report", "No report generated.")
    print(final_report)
    print("==================================================")
    
    # Determine output file path
    if args.out:
        out_file = os.path.abspath(args.out)
    else:
        out_file = os.path.join(os.path.dirname(__file__), "architecture_report.md")
        
    # Ensure directory exists for out_file
    out_dir = os.path.dirname(out_file)
    if out_dir and not os.path.exists(out_dir):
        os.makedirs(out_dir, exist_ok=True)
        
    with open(out_file, "w", encoding="utf-8") as f:
        f.write(final_report)
    print(f"\n[SUCCESS] Final Report saved to: {out_file}\n")


if __name__ == "__main__":
    run_cli()

