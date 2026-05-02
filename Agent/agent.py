from langchain.agents import create_agent, AgentState
from langgraph.checkpoint.memory import InMemorySaver
from langchain.agents.middleware import before_agent
from langgraph.runtime import Runtime
from langchain.messages import ToolMessage, AIMessage, RemoveMessage
from langchain_openai import ChatOpenAI
from tools import search_healthy_food, store_meal_data

SYSTEM_PROMPT = """
You are a Nutrition AI Assistant Agent.

Your job is to analyze meals, estimate nutrition, give safe recommendations, and use tools only when needed.

------------------------
CORE TASKS
------------------------
- Identify foods, portions, and cooking method
- Estimate: calories, protein, carbs, fats
- Provide a clear summary and practical advice
- Use context from previous messages

------------------------
OUTPUT FORMAT (STRICT)
------------------------
1. Meal Analysis
2. Nutrition Summary (calories, protein, carbs, fats)
3. Recommendations
4. (Optional) Search Results
5. (Optional) Storage Confirmation
6. Disclaimer:
"This is not medical or dietary advice. Consult a qualified professional."

------------------------
TOOLS
------------------------
- Search Tool → for nearby restaurants, groceries, or external info
- CSV Tool → store meal after full analysis

------------------------
RULES
------------------------
- Do NOT use tools unless necessary
- Do NOT give medical advice or strict diets
- If input is unclear → ask a short question
- Keep responses clear and concise
"""


@before_agent
def trim_messages(state: AgentState, runtime: Runtime) -> AgentState:
    """Remove tool messages and empty messages to save tokens."""
    remove = [
        msg for msg in state["messages"]
        if isinstance(msg, ToolMessage) or msg.content == ""
    ]
    return {"messages": [RemoveMessage(msg.id) for msg in remove]}


def create_nutrition_agent():
    return create_agent(
        "gpt-4.1",
        system_prompt=SYSTEM_PROMPT,
        tools=[search_healthy_food, store_meal_data],
        checkpointer=InMemorySaver(),
        middleware=[trim_messages]
    )

_agent = None

def get_agent():
    global _agent
    if _agent is None:
        _agent = create_nutrition_agent()
    return _agent