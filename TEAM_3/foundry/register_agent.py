"""
register_agent.py
-----------------
Registers the Team 3 ConceptCheck agent with Foundry.
Uses the combined system prompt for Q&A + tool calling + report generation.

Run from: regression/spring_2026/TEAM_3/foundry/
Usage:    python register_agent.py

IMPORTANT: This creates a NEW agent each time you run it.
           Save the agent ID from the output and update run_agent.py.
"""

import json
from azure.ai.agents import AgentsClient
from azure.identity import DefaultAzureCredential

# Project Endpoint
PROJECT_ENDPOINT = "https://constructioncheck-ai-dev.services.ai.azure.com/api/projects/construction-check-sandbox/"

# Connect to Foundry
client = AgentsClient(
    endpoint=PROJECT_ENDPOINT,
    credential=DefaultAzureCredential()
)

# Load tool schemas
with open("get_acf_factor.json", "r") as f:
    acf_schema = json.load(f)

with open("get_parametric_estimate.json", "r") as f:
    parametric_schema = json.load(f)

# Load combined system prompt
with open("combined_system_prompt.txt", "r") as f:
    system_prompt = f.read()

# ---- To UPDATE an existing agent instead of creating new comment out below text ----
# # CREATE the agent
# agent = client.create_agent(
#     model="gpt-4o",
#     name="Team3-ConceptCheck-Agent",
#     instructions=system_prompt,
#     tools=[
#         {
#             "type": "function",
#             "function": acf_schema
#         },
#         {
#             "type": "function",
#             "function": parametric_schema
#         }
#     ]
# )

# print(f"Agent created! ID: {agent.id}")
# print(f"Name: {agent.name}")
# print(f"Tools registered: {[t['function']['name'] for t in agent.tools]}")
# print(f"\n>>> Update AGENT_ID in run_agent.py to: {agent.id}")


# ---- To CREATE a new agent instead of updating exisitng comment out below ----
# Uncomment the block below and comment out the create_agent block above
#
AGENT_ID = "asst_9govu8EVt2Pe9PW5YtUY7dMU"
agent = client.update_agent(
    agent_id=AGENT_ID,
    model="gpt-4o",
    name="Team3-ConceptCheck-Agent",
    instructions=system_prompt,
    tools=[
        {
            "type": "function",
            "function": acf_schema
        },
        {
            "type": "function",
            "function": parametric_schema
        }
    ]
)
print(f"Agent updated! ID: {agent.id}")