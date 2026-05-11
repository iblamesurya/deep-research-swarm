import os
from google import genai
from google.genai import types
from pydantic import BaseModel, Field

class SubTask(BaseModel):
    task: str = Field(description="The specific instruction for the subagent")
    role: str = Field(description="The role of the subagent. Must be one of: researcher, analyst, writer")

class Plan(BaseModel):
    sub_tasks: list[SubTask] = Field(description="List of sub-tasks to execute")

class Coordinator:
    def __init__(self):
        self.model = "gemini-2.5-pro"
        
        # Load system prompt
        prompt_file = "agents/coordinator.md"
        try:
            with open(prompt_file, 'r', encoding='utf-8') as f:
                self.system_instruction = f.read()
        except FileNotFoundError:
            self.system_instruction = "You are a coordinator."

        self.client = genai.Client()

    async def create_plan(self, topic: str) -> Plan:
        """Asks Gemini to create a structured JSON plan for the topic."""
        print(f"[Coordinator] Creating plan for: {topic}")
        
        config = types.GenerateContentConfig(
            system_instruction=self.system_instruction,
            temperature=0.2,
            response_mime_type="application/json",
            response_schema=Plan,
        )

        try:
            response = await self.client.aio.models.generate_content(
                model=self.model,
                contents=f"User Request: {topic}",
                config=config
            )
            
            # The response is guaranteed to match the Pydantic schema
            # We can parse it directly
            plan = Plan.model_validate_json(response.text)
            print(f"[Coordinator] Plan created with {len(plan.sub_tasks)} tasks.")
            return plan
            
        except Exception as e:
            print(f"[Coordinator] Error: {e}")
            # Fallback plan if something goes wrong
            return Plan(sub_tasks=[
                SubTask(task=f"Research {topic}", role="researcher"),
                SubTask(task=f"Analyze {topic}", role="analyst"),
                SubTask(task=f"Write overview of {topic}", role="writer")
            ])
