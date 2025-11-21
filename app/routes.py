from flask import Blueprint, render_template, request, make_response
from .models import db, Conversation, Bot, Message
from .services.ollama_service import OllamaService
from .services.router_service import RouterService

bp = Blueprint("main", __name__)
ollama_service = OllamaService()
router_service = RouterService()


@bp.route("/")
def index():
    """Main chatroom interface"""
    conversations = Conversation.query.all()
    bots = Bot.query.filter_by(is_router=False).all()
    return render_template("index.html", conversations=conversations, bots=bots)


@bp.route("/conversations", methods=["POST"])
def create_conversation():
    """Create a new conversation"""
    name = request.form.get("name", "New Conversation")

    conversation = Conversation(name=name)
    db.session.add(conversation)
    db.session.commit()

    conversations = Conversation.query.all()
    return render_template(
        "partials/conversation_list.html", conversations=conversations
    )


@bp.route("/conversations/<int:conv_id>/view", methods=["GET"])
def get_conversation_view(conv_id):
    """Get conversation view (messages + form)"""
    conversation = Conversation.query.get_or_404(conv_id)
    messages = (
        Message.query.filter_by(conversation_id=conv_id)
        .order_by(Message.timestamp)
        .all()
    )
    return render_template(
        "partials/conversation_view.html", messages=messages, conversation=conversation
    )


@bp.route("/conversations/<int:conv_id>/messages", methods=["GET"])
def get_messages(conv_id):
    """Get all messages for a conversation"""
    conversation = Conversation.query.get_or_404(conv_id)
    messages = (
        Message.query.filter_by(conversation_id=conv_id)
        .order_by(Message.timestamp)
        .all()
    )
    return render_template(
        "partials/messages.html", messages=messages, conversation=conversation
    )


@bp.route("/conversations/<int:conv_id>/message", methods=["POST"])
def send_message(conv_id):
    """Send a message and get bot response"""
    conversation = Conversation.query.get_or_404(conv_id)

    # Get message from form data (HTMX sends as form data)
    content = request.form.get("message", "").strip()

    if not content:
        return "", 400

    # Save user message
    user_message = Message(conversation_id=conv_id, content=content, is_bot=False)
    db.session.add(user_message)
    db.session.commit()

    # Route message to appropriate bot
    selected_bot = router_service.route_message(content, conversation)

    if selected_bot:
        # Generate bot response
        bot_response = ollama_service.generate_response(
            content, selected_bot.system_prompt, selected_bot.model
        )

        # Save bot message
        bot_message = Message(
            conversation_id=conv_id,
            bot_id=selected_bot.id,
            content=bot_response,
            is_bot=True,
        )
        db.session.add(bot_message)
        db.session.commit()

    # Return only bot message (user message already shown in frontend)
    if selected_bot:
        return render_template("partials/message.html", message=bot_message)

    # TODO: add error partial
    return ""


@bp.route("/bots", methods=["POST"])
def create_bot():
    """Create a new bot"""
    name = request.form.get("name")
    system_prompt = request.form.get("system_prompt")
    model = request.form.get("model", "tinyllama")

    if not name or not system_prompt:
        return (
            "<div class='text-red-500'>Name and system prompt are required</div>",
            400,
        )

    # Check if bot name already exists
    if Bot.query.filter_by(name=name).first():
        return "<div class='text-red-500'>Bot name already exists</div>", 400

    bot = Bot(name=name, system_prompt=system_prompt, model=model)
    db.session.add(bot)
    db.session.commit()

    # Trigger page reload via HX-Redirect
    response = make_response("", 200)
    response.headers["HX-Redirect"] = "/"
    return response


@bp.route("/conversations/<int:conv_id>/bots/<int:bot_id>", methods=["POST"])
def add_bot_to_conversation(conv_id, bot_id):
    """Add a bot to a conversation"""
    conversation = Conversation.query.get_or_404(conv_id)
    bot = Bot.query.get_or_404(bot_id)

    if bot not in conversation.bots and not bot.is_router:
        conversation.bots.append(bot)
        db.session.commit()

    return render_template("partials/bot_list.html", conversation=conversation)


@bp.route("/conversations/<int:conv_id>/bots/<int:bot_id>", methods=["DELETE"])
def remove_bot_from_conversation(conv_id, bot_id):
    """Remove a bot from a conversation"""
    conversation = Conversation.query.get_or_404(conv_id)
    bot = Bot.query.get_or_404(bot_id)

    if bot in conversation.bots:
        conversation.bots.remove(bot)
        db.session.commit()

    return render_template("partials/bot_list.html", conversation=conversation)


@bp.route("/conversations/<int:conv_id>/bots", methods=["GET"])
def get_conversation_bots(conv_id):
    """Get all bots in a conversation"""
    conversation = Conversation.query.get_or_404(conv_id)
    return render_template("partials/bot_list.html", conversation=conversation)
