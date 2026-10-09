import json 
import streamlit as st
from main import generate_er_diagram
diagram = { "entities": [ { "name": "Employee", "attributes": [ { "name": "SSN", "isPrimaryKey": True }, { "name": "Name", "composite": ["FirstName", "LastName"] }, { "name": "Phone", "isMultiValued": True }, { "name": "Address", "composite": ["Street", "City", "State", "ZIP"] } ] }, { "name": "Department", "attributes": [ { "name": "DeptID", "isPrimaryKey": True }, { "name": "Name" }, { "name": "Location", "isMultiValued": True } ] } ], "relationships": [ { "entity1": "Employee", "entity2": "Department", "name": "Works_In", "cardinality": "N:1" } ] }

st.set_page_config(page_title="ER Diagram Generator", layout="wide")
st.title("ER Diagram Generator")

prompt_tab , json_tab = st.tabs(["Prompt Input", "JSON Input"])

with prompt_tab :
    st.header("Describe your ER diagram")
    prompt = st.text_area("Enter a Description for the ER diagram", height=100)
    
    if st.button("Generate ER Diagram" , key = "generate_from_prompt"):
        try:
            data = json.loads(json_data)
            er_diagram = generate_er_diagram(data)
            st.image(er_diagram, caption="ER Diagram", use_column_width=True)
            st.download_button("Download ER Diagram", er_diagram, file_name="er_diagram.png", mime="image/png")
        except Exception as e:
            st.error(f"Error generating ER diagram: {e}")
    

with json_tab :
    st.header("Enter your ER diagram data")
    json_data = st.text_area("Paste your JSON data here", height=300, value=json.dumps(diagram, indent=4))
    if st.button("Generate ER Diagram" , key = "generate_from_json"):
        try:
            data = json.loads(json_data)
            er_diagram = generate_er_diagram(data)
            st.image(er_diagram, caption="ER Diagram", use_column_width=True)
            st.download_button("Download ER Diagram", er_diagram, file_name="er_diagram.png", mime="image/png")
        except Exception as e:
            st.error(f"Error generating ER diagram: {e}")