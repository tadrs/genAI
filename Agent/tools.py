import csv
import os
from langchain.tools import tool
from pydantic import BaseModel
from tavily import TavilyClient


@tool
def search_healthy_food(query: str, city: str = "") -> str:
    """
    Search for healthy restaurants, grocery stores, or nutrition information.
    Use when the user asks about nearby healthy food options or nutrition facts.
    """
    client = TavilyClient()
    
    full_query = f"{query} {city}".strip() if city else query
    
    try:
        result = client.search(full_query, max_results=5)
        
        formatted = []
        for r in result.get("results", []):
            formatted.append(f"- {r.get('title', '')}: {r.get('content', '')[:200]}")
        
        return "\n".join(formatted) if formatted else "No results found."
    except Exception as e:
        return f"Search error: {str(e)}"
    


class MealData(BaseModel):
    user_name: str
    meal_name: str
    calories: int
    protein: float
    carbs: float
    fats: float
    notes: str = ""


@tool
def store_meal_data(meal: MealData) -> str:
    """
    Store meal data in a CSV file.
    Use when the user wants to log their meals and nutritional information.
    """
    filename = "meal_data.csv"
    file_exists = os.path.exists(filename)
    
    try:
        with open(filename, mode='a', newline='') as csvfile:
            writer = csv.writer(csvfile)
            if not file_exists:
                writer.writerow([
                    "user_name", "meal_name", "calories", "protein_g", "carbs_g", "fat_g", "notes"
                ])
            
            writer.writerow([
                meal.user_name, meal.meal_name, meal.calories, meal.protein, meal.carbs, meal.fats, meal.notes
            ])

            return f"meal data for {meal.meal_name} stored successfully."
    except Exception as e:
        return f"Error storing meal data: {str(e)}"
    

