from dotenv import load_dotenv
load_dotenv()
import os
import json
import base64
from openai import OpenAI


from calculations import get_room_summary, get_material_quantity, get_total_cost, convert_currency
from market_rates import MARKET_RATES

# Store OPENAI_API_KEY at top. Replace with your actual key or set it in your environment variables.
OPENAI_API_KEY = os.environ.get("OPENAI_API_KEY", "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")

def encode_image(image_path):
    """Encodes an image to a base64 string."""
    with open(image_path, "rb") as image_file:
        return base64.b64encode(image_file.read()).decode('utf-8')

def run_calculator_agent(rooms_data, budget, currency, image_path=None):
    """
    Calculates material quantities and costs for a list of rooms, 
    converts to a selected currency, and uses gpt-4o to return a formatted markdown report.
    """
    client = OpenAI(api_key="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")
    
    calculated_rooms = []
    grand_total_pkr = 0
    
    # 1. Perform calculations for each room
    for room in rooms_data:
        name = room.get("room_name", "Unnamed Room")
        l = room.get("length", 0)
        w = room.get("width", 0)
        h = room.get("height", 0)
        
        # Get areas
        summary = get_room_summary(l, w, h)
        floor_area = summary["floor_area"]
        wall_area = summary["wall_area"]
        ceiling_area = summary["ceiling_area"]
        
        # Calculate marble tiles needed and cost
        marble_qty = get_material_quantity(floor_area, MARKET_RATES["marble_tiles"]["coverage_per_unit"])
        marble_cost_pkr = get_total_cost(marble_qty, MARKET_RATES["marble_tiles"]["price_pkr"])
        
        # Calculate wall paint needed and cost
        paint_qty = get_material_quantity(wall_area, MARKET_RATES["wall_paint"]["coverage_per_unit"])
        paint_cost_pkr = get_total_cost(paint_qty, MARKET_RATES["wall_paint"]["price_pkr"])
        
        # Calculate POP ceiling cost
        pop_qty = get_material_quantity(ceiling_area, MARKET_RATES["POP_ceiling"]["coverage_per_unit"])
        pop_cost_pkr = get_total_cost(pop_qty, MARKET_RATES["POP_ceiling"]["price_pkr"])
        
        room_total_pkr = marble_cost_pkr + paint_cost_pkr + pop_cost_pkr
        grand_total_pkr += room_total_pkr
        
        # Convert to requested currency
        room_data_converted = {
            "room_name": name,
            "dimensions": f"{l}x{w}x{h}",
            "areas": {
                "floor": floor_area,
                "wall": wall_area,
                "ceiling": ceiling_area
            },
            "costs": {
                "marble_tiles": {
                    "quantity": marble_qty,
                    "unit": MARKET_RATES["marble_tiles"]["unit"],
                    "cost": convert_currency(marble_cost_pkr, currency)
                },
                "wall_paint": {
                    "quantity": paint_qty,
                    "unit": MARKET_RATES["wall_paint"]["unit"],
                    "cost": convert_currency(paint_cost_pkr, currency)
                },
                "pop_ceiling": {
                    "quantity": pop_qty,
                    "unit": MARKET_RATES["POP_ceiling"]["unit"],
                    "cost": convert_currency(pop_cost_pkr, currency)
                }
            },
            "room_total_cost": convert_currency(room_total_pkr, currency)
        }
        calculated_rooms.append(room_data_converted)
        
    grand_total_converted = convert_currency(grand_total_pkr, currency)

    # 2. Build the messages for OpenAI
    system_prompt = (
        "You are an expert construction estimator and interior design agent. "
        "Your task is to take the provided calculated room data and output a clean, "
        "beautifully formatted markdown report detailing the breakdown for each room. "
        f"All costs are provided in {currency}."
    )
    
    prompt_text = (
        f"Here is the calculated material and cost data for the project:\n"
        f"```json\n{json.dumps(calculated_rooms, indent=2)}\n```\n\n"
        f"The user's budget is {budget} {currency}. "
        f"The grand total calculated cost is {grand_total_converted} {currency}.\n\n"
        f"Please provide a detailed per-room breakdown and a final summary comparing the total cost "
        f"against the budget."
    )
    
    user_content = [{"type": "text", "text": prompt_text}]
    
    # 3. Handle optional image processing with gpt-4o vision
    if image_path and os.path.exists(image_path):
        base64_image = encode_image(image_path)
        vision_instructions = (
            "An image of one of the rooms has been provided. "
            "Please analyze it and include a section titled 'Image Analysis' in your report. "
            "Extract and estimate the following from the image: approximate dimensions, "
            "visible materials currently in use, and the room type."
        )
        user_content.append({"type": "text", "text": vision_instructions})
        user_content.append({
            "type": "image_url",
            "image_url": {
                "url": f"data:image/jpeg;base64,{base64_image}"
            }
        })

    # 4. Call gpt-4o API
    response = client.chat.completions.create(
        model="gpt-4o",
        messages=[
            {"role": "system", "content": system_prompt},
            {"role": "user", "content": user_content}
        ],
        temperature=0.7
    )
    
    return response.choices[0].message.content, grand_total_converted

if __name__ == "__main__":
    test_rooms = [
        {"room_name": "Bedroom", "length": 15, "width": 12, "height": 9},
        {"room_name": "Living Room", "length": 20, "width": 15, "height": 10}
    ]

    report, total_cost = run_calculator_agent(
        rooms_data=test_rooms,
        budget=800000,
        currency="PKR",
        image_path=None
    )

    print("--- Final Report ---")
    print(report)
    print(f"\nTotal Cost Extracted: {total_cost} PKR")
