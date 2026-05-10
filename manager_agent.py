import os
from openai import OpenAI

from calculator_agent import run_calculator_agent
from suggestion_agent import run_suggestion_agent

# Store OPENAI_API_KEY at top. Replace with your actual key or set it in your environment variables.
OPENAI_API_KEY = os.environ.get("OPENAI_API_KEY", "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	")

def run_manager(rooms_data, budget, currency, style_preference, image_path=None):
    """
    Master orchestrator agent for GharAI.
    Coordinates the calculator agent and suggestion agent, then combines 
    their outputs into a final professional interior design report.
    """
    client = OpenAI(api_key=OPENAI_API_KEY)
    
    # Step 1: Call calculator agent 
    # Step 2: Extract total cost from calculator result
    calculator_report, total_cost = run_calculator_agent(
        rooms_data=rooms_data, 
        budget=budget, 
        currency=currency, 
        image_path=image_path
    )
    
    # Step 3: Call suggestion agent
    suggestion_report = run_suggestion_agent(
        rooms_data=rooms_data, 
        total_cost=total_cost, 
        budget=budget, 
        currency=currency, 
        style_preference=style_preference, 
        image_path=image_path
    )
    
    # Step 4: Send both results back to gpt-4o for final aggregation
    system_prompt = (
        "You are GharAI manager. Combine these two agent outputs into one "
        "professional, clean interior design report. Add an executive summary "
        "at the top. Keep all numbers accurate. Format beautifully in markdown."
    )
    
    user_content_text = (
        "Here is the report from the Calculator Agent:\n"
        "===========================================\n"
        f"{calculator_report}\n\n"
        "Here is the report from the Suggestion Agent:\n"
        "===========================================\n"
        f"{suggestion_report}\n\n"
        "Please combine these into the final GharAI master report. "
        "Ensure that the budget alert (if present in the suggestion report) "
        "is prominently displayed in the executive summary."
    )
    
    response = client.chat.completions.create(
        model="gpt-4o",
        messages=[
            {"role": "system", "content": system_prompt},
            {"role": "user", "content": user_content_text}
        ],
        temperature=0.7
    )
    
    return response.choices[0].message.content

if __name__ == "__main__":
    # Example usage:
    sample_rooms = [
        {"room_name": "Master Bedroom", "length": 18, "width": 14, "height": 10}
    ]
    # To test the full pipeline:
    # final_report = run_manager(
    #     rooms_data=sample_rooms, 
    #     budget=3000, 
    #     currency="USD", 
    #     style_preference="Contemporary"
    # )
    # print(final_report)
