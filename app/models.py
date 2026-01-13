import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent.parent))
from sqlalchemy import (
    Column,
    Integer,
    String,
    Text,
    ForeignKey,
    DateTime,
    Table
)
from sqlalchemy.sql import func
from sqlalchemy.orm import relationship

from app.database import Base

# --------------------
# Users
# --------------------
class User(Base):
    __tablename__ = "users"

    id = Column(Integer, primary_key=True)
    name = Column(String, nullable=False)

# --------------------
# Conversations
# --------------------
class Conversation(Base):
    __tablename__ = "conversations"

    id = Column(Integer, primary_key=True)
    type = Column(String, nullable=False)  # 'direct' or 'group'
    created_at = Column(DateTime(timezone=True), server_default=func.now())

# --------------------
# Conversation Participants
# --------------------
class ConversationParticipant(Base):
    __tablename__ = "conversation_participants"

    conversation_id = Column(
        Integer, ForeignKey("conversations.id"), primary_key=True
    )
    user_id = Column(
        Integer, ForeignKey("users.id"), primary_key=True
    )
    joined_at = Column(DateTime(timezone=True), server_default=func.now())

# --------------------
# Messages
# --------------------
class Message(Base):
    __tablename__ = "messages"

    id = Column(Integer, primary_key=True)
    conversation_id = Column(Integer, ForeignKey("conversations.id"))
    sender_id = Column(Integer, ForeignKey("users.id"))
    content = Column(Text, nullable=False)
    created_at = Column(DateTime(timezone=True), server_default=func.now())

# --------------------
# Message Read Receipts
# --------------------
class MessageRead(Base):
    __tablename__ = "message_reads"

    message_id = Column(
        Integer, ForeignKey("messages.id"), primary_key=True
    )
    user_id = Column(
        Integer, ForeignKey("users.id"), primary_key=True
    )
    read_at = Column(DateTime(timezone=True), server_default=func.now())
