from sympy import Triangle
import os
import json
import google.generativeai as genai
from dotenv import load_dotenv

load_dotenv()
genai.configure(api_key=os.getenv("GEMINI_API_KEY"))

def get_json_from_prompt(user_input):
    model = genai.GenerativeModel(
        model_name="gemini-flash-latest",
        generation_config={"response_mime_type": "application/json"}
    )
    prompt = f"""
    You are an expert Database Designer and AI Parser. Your task is to parse a natural language description of a database system and convert it into a strictly formatted JSON object representing an Entity-Relationship (ER) diagram.

    CRITICAL INSTRUCTIONS:
    1. You MUST output ONLY valid JSON. 
    2. DO NOT include markdown formatting tags like ```json.
    3. DO NOT include any conversational text, explanations, or greetings.
    4. The output must be directly parseable by Python's json.loads().

    SCHEMA DEFINITION:
    The JSON must contain two main keys: "entities" (list) and "relationships" (list).

    1. "entities" objects can have:
    - "name" (string): Name of the entity.
    - "isWeak" (boolean): true if it is a weak entity.
    - "attributes" (list of objects): Attributes belonging to this entity.

    2. Inside "attributes", objects can have:
    - "name" (string): Attribute name.
    - "isPrimaryKey" (boolean): true if it uniquely identifies the entity.
    - "isPartialKey" (boolean): true if it is a partial key for a weak entity.
    - "isMultiValued" (boolean): true if it can have multiple values.
    - "isDerived" (boolean): true if its value is calculated from other data.
    - "composite" (list of strings): If the attribute is composed of smaller parts (e.g., ["Street", "City"]), list them here. Omit if not composite.

    3. "relationships" objects can have:
    - "name" (string): The relationship name (e.g., "Works_In").
    - "entities" (list of strings): An array of EXACTLY the entity names involved (e.g., ["Employee", "Department"]). Must support binary (2) or ternary (3) relationships.
    - "cardinalities" (list of strings): An array of cardinalities strictly matching the order of the entities array (e.g., ["M", "1"] or ["M", "N", "P"]).
    - "isIdentifying" (boolean): true if it's an identifying relationship for a weak entity.

    EXAMPLE INPUT:
    "A company has departments and employees. Each department has a unique DeptID, a Name, and multiple Locations. An employee has an SSN (which is unique), a Name (consisting of First, Middle, and Last), a BirthDate, and multiple Phone numbers. Employees work in exactly one department, but a department can have many employees."

    EXAMPLE OUTPUT:
    {{
    "entities": [
        {{
        "name": "Department",
        "attributes": [
            {{ "name": "DeptID", "isPrimaryKey": true }},
            {{ "name": "Name" }},
            {{ "name": "Location", "isMultiValued": true }}
        ]
        }},
        {{
        "name": "Employee",
        "attributes": [
            {{ "name": "SSN", "isPrimaryKey": true }},
            {{ "name": "Name", "composite": ["First", "Middle", "Last"] }},
            {{ "name": "BirthDate" }},
            {{ "name": "Phone", "isMultiValued": true }}
        ]
        }}
    ],
    "relationships": [
        {{
        "name": "Works_In",
        "entities": ["Employee", "Department"],
        "cardinalities": ["N", "1"]
        }}
    ]
    }}

    NOW, PROCESS THE FOLLOWING USER INPUT:
    {user_input}
    """
    
    response = model.generate_content(prompt)
    try:
        json_data = json.loads(response.text)
        return json_data
    except json.JSONDecodeError as e:
        print(f"Error decoding JSON: {e}")
        return None
    