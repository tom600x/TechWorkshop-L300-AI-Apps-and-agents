import os
import sys
sys.path.append(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
from azure.ai.projects import AIProjectClient
from azure.ai.projects.models import (
    PromptAgentDefinition,
    PromptAgentDefinitionText,
    ResponseTextFormatConfigurationJsonSchema
) 
from azure.identity import DefaultAzureCredential, AzureCliCredential
from dotenv import load_dotenv
from services.handoff_service import IntentClassification

load_dotenv()

HANDOFF_AGENT_PROMPT_PATH = os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))), 'prompts', 'HandoffAgentPrompt.txt')
with open(HANDOFF_AGENT_PROMPT_PATH, 'r', encoding='utf-8') as file:
    HANDOFF_AGENT_PROMPT = file.read()

project_endpoint = os.environ["FOUNDRY_ENDPOINT"]

# Prefer Azure CLI credential for local dev, fall back to DefaultAzureCredential
try:
    cli_cred = AzureCliCredential()
    # Quick token check to ensure CLI is usable
    cli_cred.get_token("https://management.azure.com/.default")
    credential = cli_cred
    print("Using AzureCliCredential")
except Exception:
    credential = DefaultAzureCredential()
    print("Using DefaultAzureCredential")

project_client = AIProjectClient(
    endpoint=project_endpoint,
    credential=credential,
)

project_client=project_client
model=os.environ["gpt_deployment"]
name="handoff-service"
description="Zava Handoff Service Agent"
instructions=HANDOFF_AGENT_PROMPT


with project_client:
    agent = project_client.agents.create_version(
        agent_name=name,
        description=description,
        definition=PromptAgentDefinition(
            model=model,
            text=PromptAgentDefinitionText(
                format=ResponseTextFormatConfigurationJsonSchema(
                    name="IntentClassification", schema=IntentClassification.model_json_schema()
                )
            ),
            instructions=instructions
        )
    )
    print(f"Created {name} agent, ID: {agent.id}")
