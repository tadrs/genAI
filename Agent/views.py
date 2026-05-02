from django.shortcuts import render
from django.views.decorators.csrf import csrf_exempt
from django.views.decorators.http import require_http_methods
from django.http import JsonResponse
import json
from langchain.messages import HumanMessage
from .agent import get_agent
import base64
from rest_framework import status


def index(request):
    return render(request, 'base.html')

@csrf_exempt
@require_http_methods(["POST"])
def chat(request):
    try:
        data = json.loads(request.body)
        message = data.get("message", "").strip()
        image = data.get("image", "")
        thread_id = data.get("thread_id", "1")

        if not message:
            return JsonResponse({"error": "Message is required"}, status=400)

        if image:
            human_message = HumanMessage(
                content=[
                    {"type": "text",
                     "text": message},
                    {"type": "image",
                     "base64": image,
                     "mime_type": "image/jpeg"}
                ]
            )
        else:
            human_message = HumanMessage(content=message)

        agent = get_agent()
        response = agent.invoke(
            {
                "messages": [human_message]   
            },
            config={"configurable": {"thread_id": thread_id}}
        )
        
        response_text = response["messages"][-1].content

        return JsonResponse({"response": response_text , "thread_id": thread_id})

    except Exception as e:
        return JsonResponse({"error": str(e)}, status=status.HTTP_500_INTERNAL_SERVER_ERROR)
    
