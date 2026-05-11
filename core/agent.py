import os
from google import genai
from google.genai import types

class Agent:
    def __init__(self, name: str, model: str, prompt_file: str, use_search: bool = False):
        self.name = name
        self.model = model
        self.use_search = use_search
        
        # Load system prompt from markdown file
        try:
            with open(prompt_file, 'r', encoding='utf-8') as f:
                self.system_instruction = f.read()
        except FileNotFoundError:
            raise FileNotFoundError(f"Agent prompt file not found at {prompt_file}")

        # Initialize Google GenAI client (picks up GOOGLE_API_KEY from environment)
        self.client = genai.Client()

    async def run(self, overarching_topic: str, specific_task: str) -> str:
        """Runs the agent asynchronously on the given specific task."""
        print(f"[{self.name}] Starting work on: {specific_task}")
        
        # Configure tools if needed
        tools = [{"google_search": {}}] if self.use_search else None
        
        config = types.GenerateContentConfig(
            system_instruction=self.system_instruction,
            tools=tools,
            temperature=0.7,
        )

        try:
            # Use the official async API
            prompt = f"Overarching Topic: {overarching_topic}\n\nYour Specific Task: {specific_task}"
            response = await self.client.aio.models.generate_content(
                model=self.model,
                contents=prompt,
                config=config
            )
            print(f"[{self.name}] Completed work.")
            return response.text
        except Exception as e:
            print(f"[{self.name}] Error: {e}")
            return f"Error from {self.name}: {str(e)}"
