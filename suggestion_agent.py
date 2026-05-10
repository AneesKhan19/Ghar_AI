import os
import json
import base64
from openai import OpenAI

from calculations import convert_currency

# Store OPENAI_API_KEY at top. Replace with your actual key or set it in your environment variables.
OPENAI_API_KEY = os.environ.get("OPENAI_API_KEY", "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	")

def encode_image(image_path):
    """Encodes an image to a base64 string."""
    with open(image_path, "rb") as image_file:
        return base64.b64encode(image_file.read()).decode('utf-8')

def run_suggestion_agent(rooms_data, total_cost, budget, currency, style_preference, image_path=None):
    """
    Analyzes project data (and an optional image) to provide localized Pakistani 
    interior design, material, and budget optimization suggestions using gpt-4o.
    """
    client = OpenAI(api_key=OPENAI_API_KEY)
    
    # Retrieve the exchange rate so the LLM can do accurate conversions from PKR
    try:
        # We calculate the rate from 1 PKR to the target currency
        exchange_rate = convert_currency(1, currency)
    except ValueError:
        exchange_rate = 1.0

    system_prompt = (
        "You are an expert Pakistani interior designer and construction consultant. "
        "Your task is to provide highly specific design, material, and budget suggestions. "
        "You must output a clean, beautifully formatted markdown report."
    )
    
    # Base instructions
    prompt_text = (
        f"### Project Details:\n"
        f"- **Rooms Data**: {json.dumps(rooms_data)}\n"
        f"- **Total Calculated Cost**: {total_cost} {currency}\n"
        f"- **Budget**: {budget} {currency}\n"
        f"- **Style Preference**: {style_preference}\n"
        f"- **Target Currency**: {currency} (Exchange rate to assist your calculations: 1 PKR = {exchange_rate} {currency})\n\n"
        f"### Requirements for your response:\n"
    )
    
    # Budget alert logic
    if total_cost > budget:
        prompt_text += "- **BUDGET ALERT**: The total cost exceeds the budget. This alert MUST be the very first thing in your report, highlighted clearly.\n"
        
    prompt_text += (
        "- Provide **3 budget optimization suggestions** mentioning specific Pakistani market names, localities (e.g., Golra Mor, Water Pump, Shah Alam Market), or local brands (e.g., Master Paints, Shabbir Tiles/Stile).\n"
        f"- Provide **2 color scheme suggestions** that perfectly match the '{style_preference}' style.\n"
        "- Provide **2 material upgrade or downgrade suggestions**.\n"
        "- Provide **1 local market tip** specific to Pakistan (e.g., about labor negotiations, sourcing transport, or seasonal pricing fluctuations).\n"
        f"- IMPORTANT: Whenever you mention a cost or price in your suggestions, it MUST be converted and displayed in **{currency}**.\n"
    )
    
    user_content = []
    
    if image_path and os.path.exists(image_path):
        prompt_text += (
            "\nAn image of the room is provided. Please analyze it first and include an 'Image Analysis' section detailing: "
            "the current room colors, visible materials, layout, and room type. "
            "Then, base all your subsequent suggestions heavily on what you actually see in the image."
        )
        user_content.append({"type": "text", "text": prompt_text})
        
        base64_image = encode_image(image_path)
        user_content.append({
            "type": "image_url",
            "image_url": {
                "url": f"data:image/jpeg;base64,{base64_image}"
            }
        })
    else:
        prompt_text += "\nNo image is provided. Please base your suggestions purely on the provided project brief."
        user_content.append({"type": "text", "text": prompt_text})

    response = client.chat.completions.create(
        model="gpt-4o",
        messages=[
            {"role": "system", "content": system_prompt},
            {"role": "user", "content": user_content}
        ],
        temperature=0.7
    )
    
    return response.choices[0].message.content

if __name__ == "__main__":
    # Example usage:
    sample_rooms = [
        {"room_name": "Living Room", "length": 20, "width": 18, "height": 10}
    ]
    # To test budget alert, total_cost > budget
    # print(run_suggestion_agent(
    #     rooms_data=sample_rooms, 
    #     total_cost=6000, 
    #     budget=5000, 
    #     currency="USD", 
    #     style_preference="Modern Minimalist"
    # ))
