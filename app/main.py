# Updated by Arushi
from fastapi import FastAPI, Depends
from sqlalchemy import text
from sqlalchemy.orm import Session

from app.database import engine, Base
from app import models
from app.db import get_db
from app.schemas import MessageCreate

app = FastAPI(title="Chat Application")

@app.on_event("startup")
def startup():
    Base.metadata.create_all(bind=engine)

@app.get("/")
def health_check():
    with engine.connect() as conn:
        conn.execute(text("SELECT 1"))
    return {"status": "ok", "db": "connected"}

@app.post("/messages")
def send_message(
    message: MessageCreate,
    db: Session = Depends(get_db)
):
    new_message = models.Message(
        conversation_id=message.conversation_id,
        sender_id=message.sender_id,
        content=message.content
    )
    db.add(new_message)
    db.commit()
    db.refresh(new_message)

    return {
        "id": new_message.id,
        "conversation_id": new_message.conversation_id,
        "sender_id": new_message.sender_id,
        "content": new_message.content,
        "created_at": new_message.created_at
    }

@app.get("/conversations/{conversation_id}/messages")
def get_messages(
    conversation_id: int,
    user_id: int,
    db: Session = Depends(get_db)
):
    # Fetch messages
    messages = (
        db.query(models.Message)
        .filter(models.Message.conversation_id == conversation_id)
        .order_by(models.Message.created_at)
        .all()
    )

    # Mark unread messages as read
    for msg in messages:
        if msg.sender_id != user_id:
            already_read = (
                db.query(models.MessageRead)
                .filter(
                    models.MessageRead.message_id == msg.id,
                    models.MessageRead.user_id == user_id
                )
                .first()
            )

            if not already_read:
                db.add(
                    models.MessageRead(
                        message_id=msg.id,
                        user_id=user_id
                    )
                )

    db.commit()

    return [
        {
            "id": m.id,
            "sender_id": m.sender_id,
            "content": m.content,
            "created_at": m.created_at
        }
        for m in messages
    ]

@app.get("/conversations")
def list_conversations(
    user_id: int,
    db: Session = Depends(get_db)
):
    conversations = (
        db.query(models.Conversation)
        .join(
            models.ConversationParticipant,
            models.Conversation.id == models.ConversationParticipant.conversation_id
        )
        .filter(models.ConversationParticipant.user_id == user_id)
        .all()
    )

    result = []

    for convo in conversations:
        unread_count = (
            db.query(models.Message)
            .outerjoin(
                models.MessageRead,
                (models.Message.id == models.MessageRead.message_id)
                & (models.MessageRead.user_id == user_id)
            )
            .filter(models.Message.conversation_id == convo.id)
            .filter(models.Message.sender_id != user_id)
            .filter(models.MessageRead.message_id.is_(None))
            .count()
        )

        result.append({
            "conversation_id": convo.id,
            "type": convo.type,
            "unread_count": unread_count
        })

    return result
