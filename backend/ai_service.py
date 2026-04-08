import openai
from dotenv import load_dotenv
import os

load_dotenv()

openai.api_key = os.getenv('OPENAI_API_KEY')

def generate_response(conversation_history: list) -> str:
    """
    Generate AI response based on conversation history.
    """
    messages = [{"role": "system", "content": "You are a helpful customer service AI. Provide intelligent responses. If the query is complex or you cannot resolve it, suggest escalating to a human agent."}]
    
    for msg in conversation_history:
        role = "user" if msg['sender'] == 'customer' else "assistant"
        messages.append({"role": role, "content": msg['content']})
    
    try:
        response = openai.ChatCompletion.create(
            model="gpt-3.5-turbo",
            messages=messages,
            max_tokens=150
        )
        return response.choices[0].message.content.strip()
    except Exception as e:
        return "Sorry, I'm having trouble responding right now. Please try again or contact support."

def should_escalate(response: str) -> bool:
    """
    Simple check if response suggests escalation.
    """
    return "escalate" in response.lower() or "human" in response.lower()