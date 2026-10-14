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

    2. Inside entity "attributes", objects can have:
    - "name" (string): Attribute name.
    - "isPrimaryKey" (boolean): true if it uniquely identifies the entity.
    - "isPartialKey" (boolean): true if it is a partial key for a weak entity.
    - "isMultiValued" (boolean): true if it can have multiple values.
    - "isDerived" (boolean): true if its value is calculated from other data.
    - "composite" (list of strings): If the attribute is composed of smaller parts (e.g., ["Street", "City"]), list them here. Omit if not composite.

    3. "relationships" objects can have:
    - "name" (string): The relationship name (e.g., "Works_In").
    - "entities" (list of strings): An array of the entity names involved (e.g., ["Employee", "Department"]). Must support binary (2 entities) or ternary (3 entities) relationships.
    - "cardinalities" (list of strings): An array of cardinalities strictly matching the order of the entities array (e.g., ["M", "1"] or ["M", "N", "P"]).
    - "attributes" (list of objects): Attributes belonging directly to the relationship itself (e.g., a "Vote" attribute on a voting relationship). Use the same attribute schema as entity attributes.
    - "isIdentifying" (boolean): true if it's an identifying relationship for a weak entity.

    EXAMPLE INPUT:
    "A company has departments, employees, and projects. Employees work in departments. Furthermore, there is a ternary relationship 'Assigned' involving Employee, Department, and Project with cardinalities M, N, and P. A voting relationship between CongressPerson and Bill has an attribute 'Vote'."

    EXAMPLE OUTPUT:
    {{
        "entities": [
            {{
                "name": "Employee",
                "attributes": [
                    {{ "name": "FullName", "composite": ["FirstName", "LastName"], "isPrimaryKey": true }},
                    {{ "name": "Address", "composite": ["Street", "City", "State", "ZIP"] }},
                    {{ "name": "Phone", "isMultiValued": true }},
                    {{ "name": "BirthDate" }},
                    {{ "name": "Age", "isDerived": true }},
                    {{ "name": "Email" }},
                    {{ "name": "Salary" }}
                ]
            }},
            {{
                "name": "Department",
                "attributes": [
                    {{ "name": "DeptID", "isPrimaryKey": true }},
                    {{ "name": "DeptName" }},
                    {{ "name": "Location", "isMultiValued": true }}
                ]
            }},
            {{
                "name": "Dependent",
                "isWeak": true,
                "attributes": [
                    {{ "name": "DependentName", "isPartialKey": true }},
                    {{ "name": "BirthDate" }},
                    {{ "name": "Age", "isDerived": true }},
                    {{ "name": "Relationship" }}
                ]
            }},
            {{
                "name": "Project",
                "attributes": [
                    {{ "name": "ProjectID", "isPrimaryKey": true }},
                    {{ "name": "ProjectName" }},
                    {{ "name": "Budget" }},
                    {{ "name": "Duration" }}
                ]
            }},
            {{
                "name": "Manager",
                "attributes": [
                    {{ "name": "ManagerID", "isPrimaryKey": true }},
                    {{ "name": "Name" }},
                    {{ "name": "Experience" }}
                ]
            }}
        ],
        "relationships": [
            {{
                "name": "Works_In",
                "entities": ["Employee", "Department"],
                "cardinalities": ["N", "1"],
                "attributes": [
                    {{ "name": "StartDate" }},
                    {{ "name": "JobTitle" }}
                ]
            }},
            {{
                "name": "Has_Dependent",
                "entities": ["Employee", "Dependent"],
                "cardinalities": ["1", "N"],
                "isIdentifying": true,
                "attributes": [
                    {{ "name": "SupportAmount" }},
                    {{ "name": "DependentAddress", "composite": ["Street", "City"] }}
                ]
            }},
            {{
                "name": "Works_On",
                "entities": ["Employee", "Project"],
                "cardinalities": ["N", "N"],
                "attributes": [
                    {{ "name": "Hours" }},
                    {{ "name": "AssignmentDate" }}
                ]
            }},
            {{
                "name": "Controls",
                "entities": ["Department", "Project", "Manager"],
                "cardinalities": ["1", "N", "1"],
                "attributes": [
                    {{ "name": "ControlDate" }}
                ]
            }},
            {{
                "name": "Supervises",
                "entities": ["Employee", "Employee"],
                "cardinalities": ["1", "N"],
                "attributes": [
                    {{ "name": "SupervisionDate" }}
                ]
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
    