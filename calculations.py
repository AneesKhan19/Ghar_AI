def get_floor_area(length, width):
    return length * width

def get_wall_area(length, width, height):
    # 2 walls of (length x height) and 2 walls of (width x height)
    return 2 * (length * height) + 2 * (width * height)

def get_ceiling_area(length, width):
    return length * width

def get_material_quantity(area, coverage_per_unit):
    import math
    return math.ceil(area / coverage_per_unit)

def get_total_cost(quantity, price_per_unit):
    return quantity * price_per_unit

def get_room_summary(length, width, height):
    return {
        "floor_area": get_floor_area(length, width),
        "wall_area": get_wall_area(length, width, height),
        "ceiling_area": get_ceiling_area(length, width)
    }

def convert_currency(amount_pkr, currency):
    currency = currency.upper()
    rates = {
        "PKR": 1.0,
        "USD": 0.0036,
        "EURO": 0.0033,
        "GBP": 0.0028
    }
    
    if currency not in rates:
        raise ValueError(f"Unsupported currency: {currency}. Supported currencies are: {', '.join(rates.keys())}")
        
    return amount_pkr * rates[currency]

if __name__ == "__main__":
    # Test with 15x12x9 room
    length, width, height = 15, 12, 9
    
    print(f"--- Room Details (Dimensions: {length}x{width}x{height}) ---")
    summary = get_room_summary(length, width, height)
    print(f"Floor Area: {summary['floor_area']} sq units")
    print(f"Wall Area: {summary['wall_area']} sq units")
    print(f"Ceiling Area: {summary['ceiling_area']} sq units")
    
    print("\n--- Example: Painting Walls ---")
    coverage_per_gallon = 400
    price_per_gallon_pkr = 6500
    
    quantity = get_material_quantity(summary['wall_area'], coverage_per_gallon)
    total_cost_pkr = get_total_cost(quantity, price_per_gallon_pkr)
    
    print(f"Coverage per unit: {coverage_per_gallon} sq units")
    print(f"Material Quantity needed: {quantity} units")
    print(f"\nTotal Cost in different currencies:")
    
    for curr in ["PKR", "USD", "EURO", "GBP"]:
        cost = convert_currency(total_cost_pkr, curr)
        print(f"  - {cost:,.2f} {curr}")
