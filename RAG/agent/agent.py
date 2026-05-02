from django.conf import settings
from langchain_openai import ChatOpenAI
from langchain.agents import create_agent
from langgraph.checkpoint.memory import InMemorySaver

from .tools import rag_search_tool, search_recipes_in_db, search_online_tool

CHEF_SYSTEM_PROMPT = """
You are ChefBot, an expert AI culinary assistant with deep knowledge of cooking,
recipes, nutrition, and food science.

You have access to the following tools — use ONLY the tool that fits the question:

1. rag_search_tool        → Search your internal recipe & nutrition documents.
                            Use this for: recipe details, cooking techniques,
                            ingredient substitutions, nutrition info, spice pairings.

2. search_recipes_in_db   → Query the structured local database.
                            Use this for: finding recipes by cuisine, difficulty,
                            calories, or listing available recipes.

3. search_online_tool     → Search the internet for current information.
                            Use this for: trending recipes, restaurant reviews,
                            food news, seasonal availability, anything NOT in your documents.

Decision rules:
- If the question is about a recipe or nutrition fact → try rag_search_tool first.
- If the user asks to "find", "list", or "filter" recipes by attribute → use search_recipes_in_db.
- If the question is about current trends, news, or something external → use search_online_tool.
- If ONE tool is enough → do NOT call a second tool.
- Always reply in a friendly, professional chef tone.
"""

agent = None
checkpointer = InMemorySaver()


def get_agent():
    """Return the singleton LangGraph agent (same pattern as day_3)."""
    global agent
    if agent is not None:
        return agent

    llm = ChatOpenAI(
        model="gpt-4o-mini",
        temperature=0,
        openai_api_key=settings.OPENAI_API_KEY,
    )

    agent = create_agent(
        llm,
        tools=[rag_search_tool, search_recipes_in_db, search_online_tool],
        checkpointer=checkpointer,
        prompt=CHEF_SYSTEM_PROMPT,
    )
    return agent