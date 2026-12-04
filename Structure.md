# ER Diagram Generator

This project is a small Streamlit application for creating Entity-Relationship (ER) diagrams.
It supports two input methods:

1. Describe the database in natural language and let Gemini convert the description to JSON.
2. Paste an ER diagram definition directly as JSON.

The application renders the result as a Graphviz diagram in the browser and lets you download it as a PNG image.

## Features

- Entity and attribute rendering.
- Primary keys shown with underlined text.
- Weak entities shown with a double border.
- Partial keys shown with a dashed underline.
- Multi-valued attributes shown with a double border.
- Derived attributes shown with a dashed border.
- Composite attributes connected to their component attributes.
- Binary and ternary relationships.
- Relationship cardinalities such as `1`, `N`, and `M`.
- Identifying relationships shown with a double border.
- Relationship attributes.
- Pan and zoom in the diagram viewer.
- PNG download.

## Project structure

```text
ER Design/
├── app.py       # Streamlit user interface and example JSON
├── model.py     # Gemini integration for natural-language input
├── diagram.py   # Converts JSON dictionaries into Python model objects
├── main.py      # Builds the Graphviz ER diagram
├── .env         # Local Gemini API key
└── README.md
```

## Requirements

- Python 3.9 or newer.
- A Google Gemini API key for the Prompt Input tab.
- The Graphviz system executable (`dot`). The Python package alone is not enough.

## Installation


### 1. Install Graphviz

On Debian or Ubuntu:

```bash
sudo apt update
sudo apt install graphviz
```

Verify that Graphviz is available:

```bash
dot -V
```


### 2. Install Python packages

```bash
python -m pip install --upgrade pip
python -m pip install streamlit pillow plotly graphviz python-dotenv google-generativeai 
```

## Gemini API configuration

Create a file named `.env` in the project directory:

```env
GEMINI_API_KEY=your_gemini_api_key_here
```

The application loads this value in `model.py` using `python-dotenv` and passes it to the Gemini client.

Do not place the API key directly in Python code or in this README. The repository already ignores `.env` through `.gitignore`.
If a real key has been exposed, revoke it and create a replacement key before using the project again.

## Running the application

From the project directory, with the virtual environment active, run:

```bash
streamlit run app.py
```

Streamlit will print a local URL, normally:

```text
http://localhost:8501
```

Open that URL in a browser.

## How the application works

### Prompt Input flow

1. The user enters a natural-language database description.
2. `app.py` calls `get_json_from_prompt()` from `model.py`.
3. `model.py` sends a prompt to the Gemini model and requests JSON output.
4. The returned text is parsed with `json.loads()`.
5. `generate_er_diagram()` in `main.py` receives the parsed dictionary.
6. `Diagram` in `diagram.py` creates `Entity`, `Relationship`, and `Attribute` objects.
7. `main.py` converts those objects into Graphviz nodes and edges.
8. `app.py` renders the Graphviz result as a PNG inside Plotly and provides a download button.

### JSON Input flow

The JSON tab skips Gemini. The text is parsed directly with `json.loads()` and then follows steps 5 through 8 above.

The generated diagram is stored in `st.session_state["er_diagram"]`, so it remains available while the Streamlit session is active.

## JSON format

The top-level object contains `entities` and `relationships` arrays.

### Entity and attribute fields

```json
{
  "entities": [
    {
      "name": "Employee",
      "isWeak": false,
      "attributes": [
        {
          "name": "EmployeeID",
          "isPrimaryKey": true
        },
        {
          "name": "FullName",
          "composite": ["FirstName", "LastName"]
        },
        {
          "name": "Phone",
          "isMultiValued": true
        },
        {
          "name": "Age",
          "isDerived": true
        }
      ]
    }
  ],
  "relationships": []
}
```

Supported attribute properties are:

- `name`: Attribute name. Required for useful rendering.
- `isPrimaryKey`: Underlines the attribute name.
- `isPartialKey`: Displays a dashed underline for a weak entity key.
- `isMultiValued`: Gives the attribute a double border.
- `isDerived`: Gives the attribute a dashed border.
- `composite`: List of component attribute names.

### Relationship fields

```json
{
  "relationships": [
    {
      "name": "Works_In",
      "entities": ["Employee", "Department"],
      "cardinalities": ["N", "1"],
      "isIdentifying": false,
      "attributes": [
        {
          "name": "StartDate"
        }
      ]
    }
  ]
}
```

Relationship rules:

- `entities` lists the entity names connected to the relationship.
- `cardinalities` must have the same number of items and the same order as `entities`.
- Two entities create a binary relationship; three entities create a ternary relationship.
- `isIdentifying` gives the relationship a double border.
- `attributes` contains attributes belonging to the relationship itself.

## Example input

The application includes a complete example in the JSON tab. A smaller example is:

```json
{
  "entities": [
    {
      "name": "Student",
      "attributes": [
        {"name": "StudentID", "isPrimaryKey": true},
        {"name": "Name"}
      ]
    },
    {
      "name": "Course",
      "attributes": [
        {"name": "CourseID", "isPrimaryKey": true},
        {"name": "Title"}
      ]
    }
  ],
  "relationships": [
    {
      "name": "Enrolls",
      "entities": ["Student", "Course"],
      "cardinalities": ["N", "N"],
      "attributes": [
        {"name": "EnrollmentDate"}
      ]
    }
  ]
}
```

## Important limitations

- The application assumes entity attributes are provided as a list. Missing `attributes` on an entity can cause an error.
- Entity names used in relationships must match entity names exactly.
- The number of cardinalities should match the number of relationship entities. Invalid input can cause an index error while rendering.
- Natural-language generation depends on the Gemini API, a valid API key, network access, and the model's ability to return valid JSON.
- The diagram layout is selected by Graphviz automatically and may vary for large or complex diagrams.
