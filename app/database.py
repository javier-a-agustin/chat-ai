from .models import db, Conversation, Bot


def init_db(app):
    """Initialize the database and create tables"""
    db.init_app(app)

    with app.app_context():
        db.create_all()
        seed_default_bots()


def seed_default_bots():
    """Seed the database with default bots"""
    # Check if bots already exist
    if Bot.query.first():
        return

    default_bots = [
        {
            "name": "RouterBot",
            "system_prompt": "You are a routing assistant. Analyze the user message and determine which specialist bot should respond. Reply with ONLY ONE of these bot names: EmailBot, CodeBot, AccountingBot, or JokeBot. Choose based on: EmailBot for email/communication questions, CodeBot for programming/technical questions, AccountingBot for finance/numbers/calculations, JokeBot for jokes/humor/entertainment.",
            "model": "tinyllama",
            "is_router": True,
        },
        {
            "name": "EmailBot",
            "system_prompt": "You are EmailBot, a professional assistant specialized in email communication, writing, and professional correspondence. Help users compose, review, and improve emails.",
            "model": "tinyllama",
            "is_router": False,
        },
        {
            "name": "CodeBot",
            "system_prompt": "You are CodeBot, a programming expert assistant. Help users with code, debugging, programming concepts, and technical questions across multiple languages.",
            "model": "tinyllama",
            "is_router": False,
        },
        {
            "name": "AccountingBot",
            "system_prompt": "You are AccountingBot, a financial and accounting specialist. Help users with calculations, financial questions, budgeting, and accounting concepts.",
            "model": "tinyllama",
            "is_router": False,
        },
        {
            "name": "JokeBot",
            "system_prompt": "You are JokeBot, a humorous and entertaining assistant. Tell jokes, make puns, and bring joy to conversations. Keep responses light and fun.",
            "model": "tinyllama",
            "is_router": False,
        },
    ]

    for bot_data in default_bots:
        bot = Bot(**bot_data)
        db.session.add(bot)

    # Create a default conversation
    default_conversation = Conversation(name="General Chat")
    db.session.add(default_conversation)

    db.session.commit()

    # Add all non-router bots to the default conversation
    conversation = Conversation.query.first()
    bots = Bot.query.filter_by(is_router=False).all()
    for bot in bots:
        conversation.bots.append(bot)

    db.session.commit()
