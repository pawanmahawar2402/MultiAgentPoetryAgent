import asyncio
import os
from picoagents import Agent
from picoagents.llm import OpenAIChatCompletionClient   # fixed typo
from picoagents.orchestration import RoundRobinOrchestrator
from picoagents.termination import MaxMessageTermination, TextMentionTermination
from picoagents.webui import serve

client = OpenAIChatCompletionClient(
    model="gpt-4.1-mini",
    api_key=os.getenv("OPENAI_API_KEY")   # fixed env variable name
)

poet = Agent(
    name="poet",
    description="Haiku Poet",
    instructions=(
        "You are a poetic assistant who writes beautiful haikus. "
        "Respond only with the haiku."
    ),
    model_client=client
)

critic = Agent(
    name="critic",
    description="Provides constructive feedback on haikus.",
    instructions=(
        "You are a haiku critic. "
        "When given a haiku, provide 2-3 specific actionable suggestions "
        "for improvement. Be constructive and brief. "
        "If satisfied with the haiku, respond with 'APPROVED'."
    ),
    model_client=client
)

#termination=(MaxMessageTermination(max_messages=8)  |TextMentionTermination("APPROVED"))
termination =( MaxMessageTermination(max_messages=8)    |TextMentionTermination("APPROVED")
)
orchestrator = RoundRobinOrchestrator(
    agents=[poet,critic],
    termination=termination,
    max_iterations=4
)


async def run_orchestration():
    task = "Write a haiku about cherry blossoms in spring"
    stream = orchestrator.run_stream(task)

    async for message in stream:
        print(f"{message}")


if __name__ == "__main__":
    print("🚀 Starting WebUI...")
    from picoagents.webui import serve
    serve(entities=[orchestrator], port=8070, auto_open=True)

