import asyncio
import sys
import os

# Add backend/src to path
sys.path.append(os.path.join(os.path.dirname(__file__), "../backend/src"))

from agent import Assistant

# Mock RunContext
class MockRunContext:
    pass

async def test_agent():
    print("Initializing Assistant...")
    agent = Assistant()
    context = MockRunContext()
    
    print("\n--- Testing get_recipes ---")
    recipes = await agent.get_recipes(context)
    print(recipes)
    
    print("\n--- Testing add_ingredients_for_dish (Thai Green Curry) ---")
    res = await agent.add_ingredients_for_dish(context, "thai green curry")
    print(res)
    
    print("\n--- Testing get_cart ---")
    cart = await agent.get_cart(context)
    print(cart)
    
    # Verify cart is not empty
    if "Your cart is empty" in cart:
        print("FAIL: Cart should not be empty after adding ingredients.")
        sys.exit(1)
    else:
        print("PASS: Cart contains items.")

if __name__ == "__main__":
    asyncio.run(test_agent())
