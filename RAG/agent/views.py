import uuid
from django.shortcuts import render
from django.http import JsonResponse
from django.views.decorators.csrf import csrf_exempt
from django.views.decorators.http import require_http_methods
import json
from .models import ChatSession, ChatMessage
from .agent import get_agent
from langchain.schema import HumanMessage


def index(request):
    return render(request, 'base.html')


@csrf_exempt
@require_http_methods(["POST"])
def chat(request):
    """Handle a chat message from the user."""
    try:
        data = json.loads(request.body)
        user_message = data.get('message', '').strip()
        thread_id = data.get("thread_id", "1")

        if not user_message:
            return JsonResponse({'error': 'Empty message'})

        
        ChatMessage.objects.create(
            role='user',
            content=user_message,
        )

        agent = get_agent()
        response = agent.invoke(
            {"messages": [HumanMessage(content=user_message)]},
            config={"configurable": {"thread_id": thread_id}},
        )

        assistant_reply = response["messages"][-1].content

        ChatMessage.objects.create(
            role='assistant',
            content=assistant_reply,
        )

        return JsonResponse({'reply': assistant_reply})

    except Exception as e:
        return JsonResponse({'error': str(e)})

