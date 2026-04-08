from fastapi import FastAPI, HTTPException
from motor.motor_asyncio import AsyncIOMotorClient
from bson import ObjectId
from models import Conversation, Message, Ticket
from ai_service import generate_response, should_escalate
import os
from dotenv import load_dotenv

load_dotenv()

app = FastAPI(title="AI Customer Service Agent")

MONGODB_URL = os.getenv('MONGODB_URL', 'mongodb://localhost:27017')
client = AsyncIOMotorClient(MONGODB_URL)
db = client.customer_service
conversations_collection = db.conversations
tickets_collection = db.tickets

@app.post("/chat")
async def chat(customer_id: str, message: str):
    """
    Handle customer chat message and generate AI response.
    """
    # Get or create active conversation
    conv_doc = await conversations_collection.find_one({"customer_id": customer_id, "status": "active"})
    if not conv_doc:
        conv = Conversation(customer_id=customer_id)
        result = await conversations_collection.insert_one(conv.dict(by_alias=True))
        conv.id = str(result.inserted_id)
    else:
        conv = Conversation(**conv_doc)
        conv.id = str(conv_doc["_id"])

    # Add customer message
    conv.messages.append(Message(sender="customer", content=message))

    # Generate AI response
    history = [{"sender": msg.sender, "content": msg.content} for msg in conv.messages[:-1]]  # Exclude the new message? Wait, include all before AI
    history.append({"sender": "customer", "content": message})
    ai_response = generate_response(history)

    # Add AI response
    conv.messages.append(Message(sender="agent", content=ai_response))

    # Update DB
    await conversations_collection.update_one({"_id": ObjectId(conv.id)}, {"$set": conv.dict(by_alias=True)})

    # Check for escalation
    escalated = should_escalate(ai_response)
    if escalated:
        # Create ticket
        ticket = Ticket(conversation_id=conv.id, issue=message)
        await tickets_collection.insert_one(ticket.dict(by_alias=True))
        # Update conversation status
        await conversations_collection.update_one({"_id": ObjectId(conv.id)}, {"$set": {"status": "escalated"}})

    return {"response": ai_response, "escalated": escalated}

@app.get("/conversations/{customer_id}")
async def get_conversations(customer_id: str):
    """
    Get conversation history for a customer.
    """
    conv_docs = await conversations_collection.find({"customer_id": customer_id}).to_list(length=None)
    conversations = []
    for doc in conv_docs:
        conv = Conversation(**doc)
        conv.id = str(doc["_id"])
        conversations.append(conv)
    return conversations

@app.get("/tickets")
async def get_tickets():
    """
    Get all tickets for admin.
    """
    ticket_docs = await tickets_collection.find().to_list(length=None)
    tickets = []
    for doc in ticket_docs:
        ticket = Ticket(**doc)
        ticket.id = str(doc["_id"])
        tickets.append(ticket)
    return tickets

@app.put("/tickets/{ticket_id}/assign")
async def assign_ticket(ticket_id: str, assigned_to: str):
    """
    Assign ticket to agent.
    """
    result = await tickets_collection.update_one(
        {"_id": ObjectId(ticket_id)},
        {"$set": {"assigned_to": assigned_to, "status": "assigned"}}
    )
    if result.modified_count == 0:
        raise HTTPException(status_code=404, detail="Ticket not found")
    return {"message": "Ticket assigned"}

@app.put("/tickets/{ticket_id}/resolve")
async def resolve_ticket(ticket_id: str):
    """
    Resolve ticket.
    """
    result = await tickets_collection.update_one(
        {"_id": ObjectId(ticket_id)},
        {"$set": {"status": "resolved"}}
    )
    if result.modified_count == 0:
        raise HTTPException(status_code=404, detail="Ticket not found")
    return {"message": "Ticket resolved"}

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)