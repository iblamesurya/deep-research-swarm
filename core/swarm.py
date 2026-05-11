import asyncio
from core.agent import Agent
from core.coordinator import Coordinator

class Swarm:
    def __init__(self):
        self.coordinator = Coordinator()
        
        # Initialize the Synthesizer
        self.synthesizer = Agent(
            name="Synthesizer",
            model="gemini-2.5-pro",
            prompt_file="agents/synthesizer.md",
            use_search=False
        )

    def _create_agent_for_role(self, role: str, index: int) -> Agent:
        """Factory method to dynamically create an agent based on the planned role."""
        # Map roles to their specific setups
        if role == "researcher":
            return Agent(name=f"Researcher-{index}", model="gemini-2.5-flash", prompt_file="agents/researcher.md", use_search=True)
        elif role == "analyst":
            return Agent(name=f"Analyst-{index}", model="gemini-2.5-flash", prompt_file="agents/analyst.md", use_search=False)
        else: # Default to writer
            return Agent(name=f"Writer-{index}", model="gemini-2.5-flash", prompt_file="agents/writer.md", use_search=False)

    async def execute(self, topic: str, status_callback=None):
        """Main entry point to execute the dynamic swarm pattern."""
        
        # Step 1: Coordinator Planning
        if status_callback: status_callback("Coordinator is analyzing the task and creating a plan...", "coordinator")
        plan = await self.coordinator.create_plan(topic)
        
        if status_callback: status_callback(f"Plan created with {len(plan.sub_tasks)} tasks. Instantiating swarm...", "plan", data=plan.model_dump())
        
        # Step 2: Dynamically instantiate subagents
        agents_and_tasks = []
        for i, sub_task in enumerate(plan.sub_tasks):
            agent = self._create_agent_for_role(sub_task.role, i+1)
            agents_and_tasks.append((agent, sub_task.task))
            
        # Step 3: Run parallel execution
        if status_callback: status_callback(f"Executing {len(agents_and_tasks)} subagents in parallel...", "execution")
        
        # Wrapper to handle callbacks for individual agent completion
        async def run_and_notify(agent: Agent, task_desc: str):
            if status_callback: status_callback(f"[{agent.name}] Started: {task_desc}", "agent_start")
            result = await agent.run(overarching_topic=topic, specific_task=task_desc)
            if status_callback: status_callback(f"[{agent.name}] Completed.", "agent_done", data={"name": agent.name, "task": task_desc, "result": result})
            return f"=== Output from {agent.name} (Role: {task_desc}) ===\n{result}\n\n"

        coroutines = [run_and_notify(agent, task_desc) for agent, task_desc in agents_and_tasks]
        
        # Fan-out: run all concurrently
        results = await asyncio.gather(*coroutines)
        
        # Step 4: Fan-in Synthesis
        if status_callback: status_callback("All subagents finished. Synthesizer is writing the final report...", "synthesizer")
        
        combined_inputs = "\n".join(results)
        synthesis_prompt = f"Original User Task: {topic}\n\nSubagent Outputs:\n{combined_inputs}"
        
        final_output = await self.synthesizer.run(overarching_topic=topic, specific_task=synthesis_prompt)
        
        if status_callback: status_callback("Synthesis complete!", "done", data=final_output)
        
        return final_output
