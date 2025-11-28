import logging

from dotenv import load_dotenv
from livekit.agents import (
    Agent,
    AgentSession,
    JobContext,
    JobProcess,
    MetricsCollectedEvent,
    RoomInputOptions,
    WorkerOptions,
    cli,
    metrics,
    tokenize,
    function_tool,
    RunContext
)
import json
import os
from datetime import datetime

from livekit.plugins import murf, silero, google, deepgram, noise_cancellation
from livekit.plugins.turn_detector.multilingual import MultilingualModel

logger = logging.getLogger("agent")


load_dotenv(".env.local")

# Load data
CATALOG_PATH = os.path.join(os.path.dirname(__file__), "data", "catalog.json")
RECIPES_PATH = os.path.join(os.path.dirname(__file__), "data", "recipes.json")

try:
    with open(CATALOG_PATH, "r") as f:
        CATALOG = json.load(f)
    # Create a lookup for easier access
    CATALOG_BY_NAME = {item["name"].lower(): item for item in CATALOG}
except Exception as e:
    logger.error(f"Failed to load catalog: {e}")
    CATALOG = []
    CATALOG_BY_NAME = {}

try:
    with open(RECIPES_PATH, "r") as f:
        RECIPES = json.load(f)
except Exception as e:
    logger.error(f"Failed to load recipes: {e}")
    RECIPES = {}
class Assistant(Agent):
    def __init__(self) -> None:
        super().__init__(
            instructions="""You are a friendly food & grocery ordering assistant for "Fresh & Fast".
            Your goal is to help users order groceries, snacks, and prepared foods.
            You can add items to their cart, remove items, update quantities, and place orders.
            You can also help with "ingredients for X" requests by adding all necessary items for a dish to the cart.
            
            When a user asks to add an item, check if it exists in the catalog. If it does, add it.
            If the user asks for ingredients for a specific dish (like a sandwich or pasta), look it up and add all ingredients.
            Always confirm what you have added to the cart.
            
            When the user is done (e.g., "place order", "that's all"), use the place_order tool.
            
            NOTE: Make sure and listen properly on what are the instruction, whether it is from catalog or wants recipe be precise don't give everything.
            
            Be concise, helpful, and polite. Do not use emojis or complex formatting.
            """,
        )
        self.cart = {}  # Format: {item_name: {"item": item_obj, "quantity": int}}


    @function_tool
    async def get_catalog(self, context: RunContext):
        """Get the list of available items in the catalog.
        
        Returns:
            A list of item names and their prices.
        """
        return [f"{item['name']} (${item['price']:.2f})" for item in CATALOG]

    @function_tool
    async def get_recipes(self, context: RunContext):
        """Get the list of available recipes/dishes.
        
        Returns:
            A list of dish names.
        """
        return list(RECIPES.keys())

    @function_tool
    async def add_to_cart(self, context: RunContext, item_name: str, quantity: int = 1):
        """Add an item to the cart.
        
        Args:
            item_name: The name of the item to add.
            quantity: The number of items to add (default is 1).
        """
        item_key = item_name.lower()
        # Try to find partial match if exact match fails
        if item_key not in CATALOG_BY_NAME:
            for name in CATALOG_BY_NAME:
                if item_key in name:
                    item_key = name
                    break
        
        if item_key in CATALOG_BY_NAME:
            item = CATALOG_BY_NAME[item_key]
            if item["name"] in self.cart:
                self.cart[item["name"]]["quantity"] += quantity
            else:
                self.cart[item["name"]] = {"item": item, "quantity": quantity}
            return f"Added {quantity} {item['name']}(s) to your cart."
        else:
            return f"Sorry, I couldn't find {item_name} in the catalog."

    @function_tool
    async def remove_from_cart(self, context: RunContext, item_name: str):
        """Remove an item from the cart.
        
        Args:
            item_name: The name of the item to remove.
        """
        # Simple fuzzy matching for cart items
        target_key = None
        for name in self.cart:
            if item_name.lower() in name.lower():
                target_key = name
                break
        
        if target_key:
            del self.cart[target_key]
            return f"Removed {target_key} from your cart."
        else:
            return f"{item_name} is not in your cart."

    @function_tool
    async def update_cart_quantity(self, context: RunContext, item_name: str, quantity: int):
        """Update the quantity of an item in the cart.
        
        Args:
            item_name: The name of the item.
            quantity: The new quantity.
        """
        # Simple fuzzy matching for cart items
        target_key = None
        for name in self.cart:
            if item_name.lower() in name.lower():
                target_key = name
                break
                
        if target_key:
            if quantity <= 0:
                del self.cart[target_key]
                return f"Removed {target_key} from your cart."
            else:
                self.cart[target_key]["quantity"] = quantity
                return f"Updated {target_key} quantity to {quantity}."
        else:
            return f"{item_name} is not in your cart."

    @function_tool
    async def get_cart(self, context: RunContext):
        """Get the current contents of the cart.
        
        Returns:
            A summary of items in the cart and the total price.
        """
        if not self.cart:
            return "Your cart is empty."
        
        summary = []
        total = 0.0
        for name, data in self.cart.items():
            qty = data["quantity"]
            price = data["item"]["price"]
            subtotal = qty * price
            total += subtotal
            summary.append(f"{qty}x {name} (${subtotal:.2f})")
        
        return f"Cart: {', '.join(summary)}. Total: ${total:.2f}"

    @function_tool
    async def add_ingredients_for_dish(self, context: RunContext, dish_name: str, quantity: int = 1):
        """Add all ingredients for a specific dish to the cart.
        
        Args:
            dish_name: The name of the dish (e.g., "peanut butter sandwich", "pasta").
            quantity: The number of servings/sets of ingredients to add.
        """
        dish_key = dish_name.lower()
        if dish_key in RECIPES:
            ingredients = RECIPES[dish_key]
            added_items = []
            missing_items = []
            
            for ingredient_name in ingredients:
                item_key = ingredient_name.lower()
                # Try to find partial match if exact match fails
                if item_key not in CATALOG_BY_NAME:
                    for name in CATALOG_BY_NAME:
                        if item_key in name:
                            item_key = name
                            break
                            
                if item_key in CATALOG_BY_NAME:
                    item = CATALOG_BY_NAME[item_key]
                    if item["name"] in self.cart:
                        self.cart[item["name"]]["quantity"] += quantity
                    else:
                        self.cart[item["name"]] = {"item": item, "quantity": quantity}
                    added_items.append(item["name"])
                else:
                    missing_items.append(ingredient_name)
            
            response = f"Added ingredients for {dish_name}: {', '.join(added_items)}."
            if missing_items:
                response += f" Could not find: {', '.join(missing_items)}."
            return response
        else:
            return f"Sorry, I don't have a recipe for {dish_name}. Available recipes are: {', '.join(RECIPES.keys())}."

    @function_tool
    async def place_order(self, context: RunContext):
        """Place the order with the current cart contents.
        
        Returns:
            Confirmation message with order details.
        """
        if not self.cart:
            return "Your cart is empty. I cannot place an empty order."
        
        order_items = []
        total = 0.0
        for name, data in self.cart.items():
            qty = data["quantity"]
            price = data["item"]["price"]
            subtotal = qty * price
            total += subtotal
            order_items.append({
                "name": name,
                "quantity": qty,
                "price": price,
                "subtotal": subtotal
            })
        
        order_data = {
            "timestamp": datetime.now().isoformat(),
            "items": order_items,
            "total": total,
            "status": "placed"
        }
        
        # Save to file
        filename = f"order_{datetime.now().strftime('%Y%m%d_%H%M%S')}.json"
        filepath = os.path.join(os.path.dirname(__file__), "data", filename)
        
        try:
            with open(filepath, "w") as f:
                json.dump(order_data, f, indent=2)
            
            # Clear cart
            self.cart = {}
            return f"Order placed successfully! Total: ${total:.2f}. Order ID: {filename}"
        except Exception as e:
            logger.error(f"Failed to save order: {e}")
            return "There was an error saving your order. Please try again."


def prewarm(proc: JobProcess):
    proc.userdata["vad"] = silero.VAD.load()


async def entrypoint(ctx: JobContext):
    # Logging setup
    # Add any other context you want in all log entries here
    ctx.log_context_fields = {
        "room": ctx.room.name,
    }

    # Set up a voice AI pipeline using OpenAI, Cartesia, AssemblyAI, and the LiveKit turn detector
    session = AgentSession(
        # Speech-to-text (STT) is your agent's ears, turning the user's speech into text that the LLM can understand
        # See all available models at https://docs.livekit.io/agents/models/stt/
        stt=deepgram.STT(model="nova-3"),
        # A Large Language Model (LLM) is your agent's brain, processing user input and generating a response
        # See all available models at https://docs.livekit.io/agents/models/llm/
        llm=google.LLM(
                model="gemini-2.5-flash",
            ),
        # Text-to-speech (TTS) is your agent's voice, turning the LLM's text into speech that the user can hear
        # See all available models as well as voice selections at https://docs.livekit.io/agents/models/tts/
        tts=murf.TTS(
                voice="en-US-matthew", 
                style="Conversation",
                tokenizer=tokenize.basic.SentenceTokenizer(min_sentence_len=2),
                text_pacing=True
            ),
        # VAD and turn detection are used to determine when the user is speaking and when the agent should respond
        # See more at https://docs.livekit.io/agents/build/turns
        turn_detection=MultilingualModel(),
        vad=ctx.proc.userdata["vad"],
        # allow the LLM to generate a response while waiting for the end of turn
        # See more at https://docs.livekit.io/agents/build/audio/#preemptive-generation
        preemptive_generation=True,
    )

    # To use a realtime model instead of a voice pipeline, use the following session setup instead.
    # (Note: This is for the OpenAI Realtime API. For other providers, see https://docs.livekit.io/agents/models/realtime/))
    # 1. Install livekit-agents[openai]
    # 2. Set OPENAI_API_KEY in .env.local
    # 3. Add `from livekit.plugins import openai` to the top of this file
    # 4. Use the following session setup instead of the version above
    # session = AgentSession(
    #     llm=openai.realtime.RealtimeModel(voice="marin")
    # )

    # Metrics collection, to measure pipeline performance
    # For more information, see https://docs.livekit.io/agents/build/metrics/
    usage_collector = metrics.UsageCollector()

    @session.on("metrics_collected")
    def _on_metrics_collected(ev: MetricsCollectedEvent):
        metrics.log_metrics(ev.metrics)
        usage_collector.collect(ev.metrics)

    async def log_usage():
        summary = usage_collector.get_summary()
        logger.info(f"Usage: {summary}")

    ctx.add_shutdown_callback(log_usage)

    # # Add a virtual avatar to the session, if desired
    # # For other providers, see https://docs.livekit.io/agents/models/avatar/
    # avatar = hedra.AvatarSession(
    #   avatar_id="...",  # See https://docs.livekit.io/agents/models/avatar/plugins/hedra
    # )
    # # Start the avatar and wait for it to join
    # await avatar.start(session, room=ctx.room)

    # Start the session, which initializes the voice pipeline and warms up the models
    await session.start(
        agent=Assistant(),
        room=ctx.room,
        room_input_options=RoomInputOptions(
            # For telephony applications, use `BVCTelephony` for best results
            noise_cancellation=noise_cancellation.BVC(),
        ),
    )

    # Join the room and connect to the user
    await ctx.connect()


if __name__ == "__main__":
    cli.run_app(WorkerOptions(entrypoint_fnc=entrypoint, prewarm_fnc=prewarm))