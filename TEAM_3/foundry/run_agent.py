"""
run_agent.py
This runs a conversation with the team 3 conceptcheck agent and handles tool calls by executing our local acf and parametric engines.

run from: regression/spring_2026/TEAM_3/
usage:    python foundry/run_agent.py
          python foundry/run_agent.py --auto "Estimate cost for a 50k sqft hotel in Chicago, IL, budget 10-25M"

reference:
  https://learn.microsoft.com/en-us/azure/foundry/agents/how-to/tools/function-calling

debugged with: Claude (Anthropic)
"""

import sys
import os
import json
import time
import argparse
from datetime import datetime

# add team_3 directory to path to import src.acf_engine etc
TEAM3_DIR = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
if TEAM3_DIR not in sys.path:
    sys.path.insert(0, TEAM3_DIR)

from azure.ai.agents import AgentsClient
from azure.identity import DefaultAzureCredential
from src.acf_engine import predict_acf
from src.parametric_engine import predict_cost

# config
PROJECT_ENDPOINT = "https://constructioncheck-ai-dev.services.ai.azure.com/api/projects/construction-check-sandbox/"
AGENT_ID = "asst_9govu8EVt2Pe9PW5YtUY7dMU"

# ------------------------------------------------------
# tool handlers
# ------------------------------------------------------
# these catch the tool calls from the agent and run our local ml models
def handle_get_acf_factor(args: dict) -> str:
    """runs the acf engine and returns result as json"""
    result = predict_acf(
        features_row={},
        city=args.get("city", ""),
        state=args.get("state", ""),
    )
    return json.dumps(result)


def handle_get_parametric_estimate(args: dict) -> str:
    """runs the parametric engine and returns result as json.
    field names match what the agent sends from get_parametric_estimate.json schema
    AND what parametric_engine.py predict_cost() expects as feature keys.
    numeric features default to 0 since the agent doesnt send them but the
    pipelines imputer handles missing values."""
    project_inputs = {
        "type": args.get("type", ""),
        "project_city": args.get("project_city", ""),
        "project_state": args.get("project_state", ""),
        "project_category": args.get("project_category", ""),
        "construction_category": args.get("construction_category", ""),
        "cost_bin": args.get("cost_bin", ""),
        "project_description": args.get("project_description", ""),
        "cnt_division": args.get("cnt_division", 0),
        "cnt_item_code": args.get("cnt_item_code", 0),
        "cnt_subdivision": args.get("cnt_subdivision", 0),
        "cnt_line_items": args.get("cnt_line_items", 0),
        "cost_per_sf": args.get("cost_per_sf", 0),
        "cost_per_lf": args.get("cost_per_lf", 0),
        "cost_per_cy": args.get("cost_per_cy", 0),
        "cost_per_ton": args.get("cost_per_ton", 0),
        "cost_per_hr": args.get("cost_per_hr", 0),
        "other_unit_cost": args.get("other_unit_cost", 0),
    }
    result = predict_cost(project_inputs)
    return json.dumps(result)


# map tool names to their handler functions
TOOL_HANDLERS = {
    "get_acf_factor": handle_get_acf_factor,
    "get_parametric_estimate": handle_get_parametric_estimate,
}

#---------------------------------------------------
# run processing 
#---------------------------------------------------
# polls the run status and intercepts tool calls when the agent needs our local engines to execute

def process_run(client, thread_id, run):
    """poll run status and handle tool calls until the run completes"""
    while run.status in ["queued", "in_progress", "requires_action"]:
        time.sleep(1)
        run = client.runs.get(thread_id=thread_id, run_id=run.id)

        if run.status == "requires_action":
            tool_calls = run.required_action.submit_tool_outputs.tool_calls
            tool_outputs = []

            for tool_call in tool_calls:
                func_name = tool_call.function.name
                func_args = json.loads(tool_call.function.arguments)

                print(f"\n  [TOOL] {func_name}")
                print(f"  Args: {json.dumps(func_args, indent=2)}")

                handler = TOOL_HANDLERS.get(func_name)
                if handler:
                    try:
                        output = handler(func_args)
                        print(f"  Result: {output[:200]}...")
                    except Exception as e:
                        output = json.dumps({"error": str(e)})
                        print(f"  Error: {e}")
                else:
                    output = json.dumps({"error": f"Unknown tool: {func_name}"})
                    print(f"  Unknown tool: {func_name}")

                tool_outputs.append({
                    "tool_call_id": tool_call.id,
                    "output": output,
                })

            # send the tool results back to the agent so it can continue
            client.runs.submit_tool_outputs(
                thread_id=thread_id,
                run_id=run.id,
                tool_outputs=tool_outputs,
            )
            print("  Tool outputs submitted\n")

    return run

def get_latest_assistant_message(client, thread_id):
    """grab the most recent assistant message from the thread"""
    messages = client.messages.list(thread_id=thread_id)
    for msg in messages:
        if msg.role == "assistant":
            texts = []
            for block in msg.content:
                if hasattr(block, "text"):
                    texts.append(block.text.value)
            return "\n".join(texts)
    return ""

def save_report(content, project_name="project"):
    """Save the agent's response as an HTML report using the template."""
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    safe_name = project_name.replace(" ", "_").lower()[:30]
    filename = f"conceptcheck_{safe_name}_{timestamp}.html"

    # Strip markdown code block wrappers if present
    if "```markdown" in content:
        start = content.find("```markdown") + len("```markdown")
        end = content.rfind("```")
        if end > start:
            content = content[start:end].strip()
    elif "```html" in content:
        start = content.find("```html") + len("```html")
        end = content.rfind("```")
        if end > start:
            content = content[start:end].strip()

    # Remove terminal-only header line
    content = content.replace("# ConceptCheck Report\n", "")

    # Remove save instructions that LLM includes in output
    for phrase in ["Type 'save'", "Type 'quit'", "open foundry/generated_cc_reports", "Image input capabilities"]:
        lines = content.split("\n")
        lines = [l for l in lines if phrase not in l]
        content = "\n".join(lines)
    
    # Add model version for footer
    content += "\n\n**Model Version:** team3_parametric_rf_v1 | team3_acf_rf_v1"

    # Load the HTML template
    template_path = os.path.join(os.path.dirname(__file__), "report_template.html")
    with open(template_path, "r") as f:
        template = f.read()

    # Inject markdown content into template
    import json
    html = template.replace("{{REPORT_CONTENT}}", json.dumps(content))

    # Save
    filepath = os.path.join(os.path.dirname(__file__), "generated_cc_reports", filename)
    with open(filepath, "w") as f:
        f.write(html)

    print(f"\n  Report saved: {filepath}")
    return filepath


#-------------------------------------------------
# interactive mode 
# ------------------------------------------------
# this is the main way to use the agent. starts a back and forth conversation where the agent asks questions, you answer, it calls the tools, and generates the conceptcheck report

def run_interactive():
    client = AgentsClient(
        endpoint=PROJECT_ENDPOINT,
        credential=DefaultAzureCredential(),
    )
    print("Connected to Foundry\n")

    thread = client.threads.create()
    print(f"Thread: {thread.id}")
    print("=" * 60)
    print("  ConceptCheck Construction Cost Assistant")
    print("  Type your messages below. Type 'quit' to exit.")
    print("  Type 'save' to save the last response as a report.")
    print("=" * 60)

    last_response = ""
    last_report = ""

    # kick off the conversation so the agent asks the first question
    client.messages.create(
        thread_id=thread.id,
        role="user",
        content="Hello, I need a construction cost estimate for a project.",
    )

    run = client.runs.create(thread_id=thread.id, agent_id=AGENT_ID)
    run = process_run(client, thread.id, run)

    if run.status == "completed":
        last_response = get_latest_assistant_message(client, thread.id)
        print(f"\nAgent:\n{last_response}\n")

    # keep going until the user types quit
    while True:
        user_input = input("You: ").strip()

        if not user_input:
            continue

        if user_input.lower() == "quit":
            print("\nGoodbye!")
            break

        if user_input.lower() == "save":
            if last_report:
                save_report(last_report)
            else:
                print("  No report to save yet. Generate a report first.")
            continue

        # send the users message to the thread
        client.messages.create(
            thread_id=thread.id,
            role="user",
            content=user_input,
        )

        # start a new run and process any tool calls
        run = client.runs.create(thread_id=thread.id, agent_id=AGENT_ID)
        run = process_run(client, thread.id, run)

        if run.status == "completed":
            last_response = get_latest_assistant_message(client, thread.id)
            print(f"\nAgent:\n{last_response}\n")
            if "# ConceptCheck" in last_response or "Class 5" in last_response:
                last_report = last_response
                print("  >> Report detected. Type 'save' to save, then 'quit' to exit.")
                print("  >> After quitting, open with: open foundry/generated_cc_reports/<filename>\n")

#----------------------------------------------
# single message mode
# ----------------------------------------------
# for scripted demos or quick tests. sends one message and prints the
# response without starting an interactive loop

def run_single_message(message: str):
    client = AgentsClient(
        endpoint=PROJECT_ENDPOINT,
        credential=DefaultAzureCredential(),
    )
    print("Connected to Foundry\n")

    thread = client.threads.create()

    client.messages.create(
        thread_id=thread.id,
        role="user",
        content=message,
    )
    print(f"Sent: {message[:80]}...\n")

    run = client.runs.create(thread_id=thread.id, agent_id=AGENT_ID)
    run = process_run(client, thread.id, run)

    if run.status == "completed":
        response = get_latest_assistant_message(client, thread.id)
        print("=" * 60)
        print("AGENT RESPONSE:")
        print("=" * 60)
        print(response)
        print("=" * 60)
        if "# ConceptCheck" in response or "Class 5" in response:
            print("\n  Report detected.")
            save_choice = input("  Save as file? (y/n): ").strip().lower()
            if save_choice == "y":
                save_report(response)
    elif run.status == "failed":
        print(f"Error: {run.last_error}")

# ------------------------------------------------------
#entry point 
# ------------------------------------------------------
# no args = interactive mode
# --auto "message" = single message mode

if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="ConceptCheck Agent Runner")
    parser.add_argument("--auto", type=str, help="Send a single message (non-interactive mode)")
    args = parser.parse_args()

    if args.auto:
        run_single_message(args.auto)
    else:
        run_interactive()