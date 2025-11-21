from datetime import datetime
from flask_sqlalchemy import SQLAlchemy

db = SQLAlchemy()

conversation_bots = db.Table(
    "conversation_bots",
    db.Column(
        "conversation_id",
        db.Integer,
        db.ForeignKey("conversations.id"),
        primary_key=True,
    ),
    db.Column("bot_id", db.Integer, db.ForeignKey("bots.id"), primary_key=True),
)


class Conversation(db.Model):
    __tablename__ = "conversations"

    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100), nullable=False)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

    messages = db.relationship(
        "Message", backref="conversation", lazy=True, cascade="all, delete-orphan"
    )
    bots = db.relationship("Bot", secondary=conversation_bots, backref="conversations")

    def to_dict(self):
        return {
            "id": self.id,
            "name": self.name,
            "created_at": self.created_at.isoformat(),
            "bot_count": len(self.bots),
        }


class Bot(db.Model):
    __tablename__ = "bots"

    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100), nullable=False, unique=True)
    system_prompt = db.Column(db.Text, nullable=False)
    model = db.Column(db.String(50), default="tinyllama")
    is_router = db.Column(db.Boolean, default=False)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

    messages = db.relationship("Message", backref="bot", lazy=True)

    def to_dict(self):
        return {
            "id": self.id,
            "name": self.name,
            "system_prompt": self.system_prompt,
            "model": self.model,
            "is_router": self.is_router,
            "created_at": self.created_at.isoformat(),
        }


class Message(db.Model):
    __tablename__ = "messages"

    id = db.Column(db.Integer, primary_key=True)
    conversation_id = db.Column(
        db.Integer, db.ForeignKey("conversations.id"), nullable=False
    )
    bot_id = db.Column(db.Integer, db.ForeignKey("bots.id"), nullable=True)
    content = db.Column(db.Text, nullable=False)
    is_bot = db.Column(db.Boolean, default=False)
    timestamp = db.Column(db.DateTime, default=datetime.utcnow)

    def to_dict(self):
        return {
            "id": self.id,
            "conversation_id": self.conversation_id,
            "bot_id": self.bot_id,
            "bot_name": self.bot.name if self.bot else "User",
            "content": self.content,
            "is_bot": self.is_bot,
            "timestamp": self.timestamp.isoformat(),
        }
