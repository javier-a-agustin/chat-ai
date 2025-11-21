from .ollama_service import OllamaService
from ..models import Bot


class RouterService:
    def __init__(self):
        self.ollama_service = OllamaService()

    def route_message(self, message, conversation):
        """
        Analyze the message and determine which bot should respond

        Args:
            message: The user's message text
            conversation: The conversation object with available bots

        Returns:
            The selected bot object
        """
        # Get the RouterBot
        router_bot = Bot.query.filter_by(is_router=True).first()

        if not router_bot:
            # Fallback: return first available bot
            return conversation.bots[0] if conversation.bots else None

        # Get available bot names (excluding router)
        available_bots = [bot.name for bot in conversation.bots if not bot.is_router]

        if not available_bots:
            return None

        # Create context for router
        bot_list = ", ".join(available_bots)
        routing_prompt = f"Available bots: {bot_list}\n\nUser message: {message}\n\nWhich bot should respond?"

        # Get router's decision
        router_response = self.ollama_service.generate_response(
            routing_prompt, router_bot.system_prompt, router_bot.model
        )

        # Parse the router's response to find the selected bot
        selected_bot = self._parse_router_response(router_response, available_bots)

        # Find and return the bot object
        for bot in conversation.bots:
            if bot.name == selected_bot:
                return bot

        # Fallback to first available bot if parsing fails
        return conversation.bots[0] if conversation.bots else None

    def _parse_router_response(self, response, available_bots):
        """
        Parse the router's response to extract the bot name

        Args:
            response: The router's response text
            available_bots: List of available bot names

        Returns:
            The selected bot name
        """
        response_upper = response.upper()

        # Check for each bot name in the response
        for bot_name in available_bots:
            if bot_name.upper() in response_upper:
                return bot_name

        # Default to first available bot
        return available_bots[0] if available_bots else None
