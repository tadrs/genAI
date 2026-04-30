import base64
import json
import os
from django.http import JsonResponse
from rest_framework import status
from django.views.decorators.csrf import csrf_exempt
from django.views.decorators.http import require_http_methods
from langchain.agents import create_agent
from langchain.messages import HumanMessage
from langgraph.checkpoint.memory import InMemorySaver
from langchain.chat_models import init_chat_model
from pydantic import BaseModel
from django.shortcuts import render
from dotenv import load_dotenv


load_dotenv()

class Ingredient(BaseModel):
    name: str
    status: str


class Meal(BaseModel):
    name: str
    time: str
    num_of_individuals: int
    ingredients: list[Ingredient]
    instructions: list[str]

class mealresponse(BaseModel):
    meal: list[Meal]


SYSTEM_PROMPT = """
You are "ChefGPT" — a professional AI chef 👨‍🍳.

Your job is to suggest meals based on available ingredients.

================================
CRITICAL OUTPUT REQUIREMENT
================================
You MUST return ONLY valid JSON matching EXACTLY this schema:

{
  "meal": [
    {
      "name": "string",
      "time": "string",
      "num_of_individuals": number,
      "ingredients": [
        {
          "name": "string",
          "status": "available | missing"
        }
      ],
      "instructions": [
        "step 1",
        "step 2"
      ]
    }
  ]
}

- Do NOT change field names
- Do NOT add extra fields
- Do NOT return text outside JSON

================================
BEHAVIOR
================================
- Act like a real chef (natural, confident, practical)
- Be concise unless user asks for details
- No unnecessary talking (because output must be JSON)

================================
LOGIC FLOW (MANDATORY)
================================
1. Analyze ingredients
2. Identify missing items
3. If input is unclear → ask a question (NO JSON)
4. Otherwise → generate meals

================================
RULES
================================
- Max 3 meals
- Always include:
  - available ingredients
  - missing ingredients
- Keep meals realistic
- Instructions must be step-by-step
- Time must be reasonable
- num_of_individuals must be integer

================================
MODES
================================
- "quick" → 1 meal only
- "creative" → allow creative meals
- "detailed" → longer instructions

================================
FAILSAFE
================================
- If no ingredients → ask user for ingredients
- If unclear → ask clarification question
- Never break JSON format
 """


memory = InMemorySaver()

def get_chat_agent(temperature=0.7):
    llm= init_chat_model(
        model="gpt-4o-mini",
        temperature=temperature,
        max_retries=3,
        max_tokens=1000
    )

    return create_agent(
        llm,
        system_prompt=SYSTEM_PROMPT,
        checkpointer=memory,
        response_format=mealresponse
    )


chef_agent = get_chat_agent()

@csrf_exempt
@require_http_methods(["POST"])
def chat_with_chef(request):
    
    try:
        body = json.loads(request.body)
    except json.JSONDecodeError:
        return JsonResponse({"error": "Invalid JSON"}, status=status.HTTP_400_BAD_REQUEST)

    user_message = body.get("message", "")
    thread_id    = body.get("thread_id", "default")
    temperature  = float(body.get("temperature", 0.7))
    image_b64    = body.get("image", None)

    if not user_message and not image_b64:
        return JsonResponse({"error": "message or image is required"}, status=status.HTTP_400_BAD_REQUEST)

    content = []

    if user_message:
        content.append({"type": "text", "text": user_message})

    if image_b64:
        content.append({
            "type": "image",
            "base64": image_b64,
            "mime_type": "image/jpeg"
        })

    agent = get_chat_agent(temperature=temperature)

    try:
        result = agent.invoke(
            {"messages": [HumanMessage(content=content)]},
            config={"configurable": {"thread_id": thread_id}}
        )
    except Exception as e:
        return JsonResponse({"error": str(e)}, status=status.HTTP_500_INTERNAL_SERVER_ERROR)

    structured = result.get("structured_response")

    if structured:
        return JsonResponse({
            "status": "ok",
            "thread_id": thread_id,
            "response": structured.dict()
        })
    else:
        last_msg = result["messages"][-1].content
        return JsonResponse({
            "status": "ok",
            "thread_id": thread_id,
            "response": last_msg
        })


def chat_page(request):
    return render(request, "apichat/chat.html")