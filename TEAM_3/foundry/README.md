# foundry/

Microsoft Foundry agent integration for ConceptCheck. The agent uses GPT-4o with two registered tool functions (`get_parametric_estimate` and `get_acf_factor`) to conduct project intake, generate cost estimates, and produce a full ConceptCheck report.

## Files

- `run_agent.py` - runs an interactive or single-message session with the registered agent. Intercepts the agent's tool calls and executes our local ACF and parametric engines in-process.
- `register_agent.py` - creates or updates the agent configuration in the Foundry sandbox. See [Re-registering the agent](#re-registering-the-agent) below for when and how to use it.
- `combined_system_prompt.txt` - the full system prompt for the agent (Phase 1 intake Q&A, Phase 2 tool calls, Phase 3 report generation). Edit this to change agent behavior.
- `get_acf_factor.json` - tool schema for the ACF function (parameters the agent sends).
- `get_parametric_estimate.json` - tool schema for the parametric function (parameters the agent sends).
- `report_template.html` - branded HTML template used to render the final ConceptCheck report. Populated with the agent's markdown output at save time.
- `generated_cc_reports/` - output reports from agent runs (HTML files, timestamped by project).

## Prerequisites

- Azure CLI installed and authenticated (run `az login`)
- Access to the Construction Check Foundry sandbox
- Both ACF and parametric model artifacts present in `../artifacts/`. These are checked into the repo, so they should already be there after cloning - no need to retrain unless you've made changes.

## Usage

The agent has already been registered in the Construction Check Foundry sandbox, so in most cases you can skip registration and go straight to running it. All commands below should be run from the `TEAM_3/` directory so that relative paths to the model artifacts in `../artifacts/` resolve correctly.

### Interactive session (recommended)
---

```bash
python foundry/run_agent.py
```

Launches the conversational intake flow. The agent will:
1. Introduce itself and ask for project details one question at a time (client name, project type, location, budget range, etc.)
2. Once it has enough information, automatically call the `get_acf_factor` and `get_parametric_estimate` tools
3. Present a cost summary with low/mid/high estimates, the ACF multiplier, and confidence level
4. Ask if you'd like to generate the full ConceptCheck report

Inside the session you have three commands:
- Type your answers normally to continue the conversation
- Type `save` after a report is generated to save it as a branded HTML file in `foundry/generated_cc_reports/`
- Type `quit` to exit the session

**Saving and viewing a report.** When the agent generates a report, you'll see a prompt telling you to type `save`. This wraps the markdown report in the `report_template.html` template (Construction Check branded header/footer) and writes it to `foundry/generated_cc_reports/conceptcheck_<project_name>_<timestamp>.html`. After saving, type `quit` to exit, then open the report in your browser:

```bash
open foundry/generated_cc_reports/conceptcheck_<project_name>_<timestamp>.html
```

Or on Windows:
```bash
start foundry\generated_cc_reports\conceptcheck_<project_name>_<timestamp>.html
```

To see an example report from a previous run:
```bash
open foundry/generated_cc_reports/conceptcheck_hotel_20260414_093215.html
```

The HTML renders with the CC branding, cost tables, CSI division breakdown, and all other report sections. You can also print to PDF from the browser if you need a shareable copy.


### Single-message mode (for scripted tests or demos)
---

Single-message mode sends one message to the agent and prints the full response without starting an interactive loop. Instead of going through the Q&A back-and-forth, you pass all your project details in one string via the `--auto` flag.

```bash
python foundry/run_agent.py --auto "Estimate cost for a 50k sqft hotel in Chicago, IL, budget 10-25M"
```

Useful for:
- **Scripted demos** where you want to show the agent's output without typing through Q&A
- **Quick smoke tests** after changing the system prompt or tool schemas - you can verify the agent still calls both tools and generates a valid report
- **Debugging tool call behavior** - the tool call logs print to the terminal so you can see exactly what parameters the agent sent and what the engines returned

To skip the intake Q&A entirely, include all required fields (client name, project type, location, project category, construction category, budget range) in the message. If the agent is missing anything required, it will still ask follow-up questions.

If a report is detected in the response, the script will ask `Save as file? (y/n)` - type `y` to save it to `foundry/generated_cc_reports/`, same as interactive mode.

## Re-registering the agent

You only need to re-register if you've changed the system prompt, tool schemas, or model configuration, **or** if you want to create a fresh agent instance under a different Foundry workspace.

`register_agent.py` has two modes - **update existing** and **create new** - and you toggle between them by commenting/uncommenting code blocks:

- **To update the existing agent** (default behavior, keeps the same `AGENT_ID`): leave the `client.update_agent(...)` block uncommented and the `client.create_agent(...)` block commented out. This is what you want if you're iterating on the system prompt or tool schemas.

- **To create a brand-new agent** (gets a new `AGENT_ID`): comment out the `client.update_agent(...)` block and uncomment the `client.create_agent(...)` block. After running, copy the new agent ID printed to the terminal and paste it into the `AGENT_ID` constant at the top of `run_agent.py`.

Then run:
```bash
python foundry/register_agent.py
python foundry/run_agent.py
```

## Open item for future cohorts

Both engines currently run **locally** through `run_agent.py`, which intercepts the agent's tool calls and executes inference in-process. To make the agent fully cloud-hosted, each engine needs to be deployed as a hosted API endpoint and the tool schemas updated to point at those endpoints. The serialized model artifacts and inference modules are structured to support this migration.