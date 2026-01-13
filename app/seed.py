import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent.parent))

from app.database import SessionLocal
from app.models import User, Conversation, ConversationParticipant

def seed():
    db = SessionLocal()

    if db.query(User).count() > 0:
        print("Data already seeded")
        return

    # Create users
    alice = User(name="Alice")
    bob = User(name="Bob")

    db.add_all([alice, bob])
    db.commit()

    # Create conversation
    convo = Conversation(type="direct")
    db.add(convo)
    db.commit()

    # Add participants
    db.add_all([
        ConversationParticipant(
            conversation_id=convo.id,
            user_id=alice.id
        ),
        ConversationParticipant(
            conversation_id=convo.id,
            user_id=bob.id
        )
    ])

    db.commit()
    print("Seed data created")

if __name__ == "__main__":
    seed()
