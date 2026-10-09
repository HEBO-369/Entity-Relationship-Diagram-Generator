import json 
from PIL import Image
import plotly.express as px
import io
import streamlit as st
from model import get_json_from_prompt

from main import generate_er_diagram
diagram = { "entities": [ { "name": "Employee", "attributes": [ { "name": "SSN", "isPrimaryKey": True }, { "name": "Name", "composite": ["FirstName", "LastName"] }, { "name": "Phone", "isMultiValued": True }, { "name": "Address", "composite": ["Street", "City", "State", "ZIP"] } ] }, { "name": "Department", "attributes": [ { "name": "DeptID", "isPrimaryKey": True }, { "name": "Name" }, { "name": "Location", "isMultiValued": True } ] } ], "relationships": [ { "entity1": "Employee", "entity2": "Department", "name": "Works_In", "cardinality": "N:1" } ] }

st.set_page_config(page_title="ER Diagram Generator", layout="wide")
st.title("ER Diagram Generator")

prompt_tab , json_tab = st.tabs(["Prompt Input", "JSON Input"])

with prompt_tab :
    st.header("Describe your ER diagram")
    user_input = st.text_area("Enter a Description for the ER diagram", height=100)
    if st.button("Generate ER Diagram" , key = "generate_from_prompt"):
        try:
            json_data_user = get_json_from_prompt(user_input)
            st.session_state["er_diagram"] = generate_er_diagram(json_data_user)
        except Exception as e:
            st.error(f"Error generating ER diagram: {e}")
    
with json_tab :
    st.header("Enter your ER diagram data")
    json_data = st.text_area("Paste your JSON data here", height=300, value=json.dumps(diagram, indent=4))
    if st.button("Generate ER Diagram" , key = "generate_from_json"):
        try:
            data = json.loads(json_data)
            st.session_state["er_diagram"] = generate_er_diagram(data)
        except Exception as e:
            st.error(f"Error generating ER diagram: {e}")
            
if "er_diagram" in st.session_state:
    st.divider()
    st.header("Generated ER Diagram")
    dot = st.session_state["er_diagram"]
    png_bytes = dot.pipe(format="png")

    img = Image.open(io.BytesIO(png_bytes))
    fig = px.imshow(img).update_layout( margin=dict(l=0,r=0,b=0,t=0),dragmode="pan")
    fig.update_xaxes(visible=False).update_yaxes(visible=False)
    st.plotly_chart(fig, use_container_width=True, config={'scrollZoom': True})
    st.download_button("Download ER Diagram", png_bytes, file_name="er_diagram.png", mime="image/png")
    