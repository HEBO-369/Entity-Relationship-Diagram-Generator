import json 
from PIL import Image
import plotly.express as px
import io
import streamlit as st
from model import get_json_from_prompt
from main import generate_er_diagram, generate_relational_model
from diagram import Diagram, Tables
from Table import Table, Engine , Parser

diagram = {"entities": [{"name": "Employee", "attributes": [{"name": "FullName", "composite": ["FirstName", "LastName"], "isPrimaryKey": True}, {"name": "Address", "composite": ["Street", "City", "State", "ZIP"]}, {"name": "Phone", "isMultiValued": True}, {"name": "BirthDate"}, {"name": "Age", "isDerived": True}, {"name": "Email"}, {"name": "Salary"}]}, {"name": "Department", "attributes": [{"name": "DeptID", "isPrimaryKey": True}, {"name": "DeptName"}, {"name": "Location", "isMultiValued": True}]}, {"name": "Dependent", "isWeak": True, "attributes": [{"name": "DependentName", "isPartialKey": True}, {"name": "BirthDate"}, {"name": "Age", "isDerived": True}, {"name": "Relationship"}]}, {"name": "Project", "attributes": [{"name": "ProjectID", "isPrimaryKey": True}, {"name": "ProjectName"}, {"name": "Budget"}, {"name": "Duration"}]}, {"name": "Manager", "attributes": [{"name": "ManagerID", "isPrimaryKey": True}, {"name": "Name"}, {"name": "Experience"}]}], "relationships": [{"name": "Works_In", "entities": ["Employee", "Department"], "cardinalities": ["N", "1"], "attributes": [{"name": "StartDate"}, {"name": "JobTitle"}]}, {"name": "Has_Dependent", "entities": ["Employee", "Dependent"], "cardinalities": ["1", "N"], "isIdentifying": True, "attributes": [{"name": "SupportAmount"}, {"name": "DependentAddress", "composite": ["Street", "City"]}]}, {"name": "Works_On", "entities": ["Employee", "Project"], "cardinalities": ["N", "N"], "attributes": [{"name": "Hours"}, {"name": "AssignmentDate"}]}, {"name": "Controls", "entities": ["Department", "Project", "Manager"], "cardinalities": ["1", "N", "1"], "attributes": [{"name": "ControlDate"}]}, {"name": "Supervises", "entities": ["Employee", "Employee"], "cardinalities": ["1", "N"], "attributes": [{"name": "SupervisionDate"}]}]}

st.set_page_config(page_title="ER Diagram Generator", layout="wide")
st.title("ER Diagram Generator")

prompt_tab , json_tab , relational_tab , query_tab = st.tabs(["Prompt Input", "JSON Input" , "Relational Model" , "Query Engine"])

with prompt_tab :
    st.header("Describe your ER diagram")
    user_input = st.text_area("Enter a Description for the ER diagram", height=100)
    if st.button("Generate ER Diagram" , key = "generate_from_prompt"):
        try:
            json_data_user = get_json_from_prompt(user_input)
            st.session_state["current_json_data"] = json_data_user
            st.session_state["er_diagram"] = generate_er_diagram(json_data_user)
        except Exception as e:
            st.error(f"Error generating ER diagram: {e}")
    
with json_tab :
    st.header("Enter your ER diagram data")
    json_data = st.text_area("Paste your JSON data here", height=300, value=json.dumps(diagram, indent=4))
    if st.button("Generate ER Diagram" , key = "generate_from_json"):
        try:
            data = json.loads(json_data)
            st.session_state["current_json_data"] = data
            st.session_state["er_diagram"] = generate_er_diagram(data)
        except Exception as e:
            st.error(f"Error generating ER diagram: {e}")
            
with relational_tab:
    st.header("Relational Model Visualizer")
    json_input = st.text_area("Enter ERD JSON Data", height=200, value=json.dumps(diagram, indent=4))
    if st.button("Generate Relational Schema", key="generate_relational_schema"):
        try:
            data = json.loads(json_input)
            st.session_state["current_json_data"] = data
            st.session_state["relational_diagram"] = generate_relational_model(Tables(Diagram(data)).tables)
        except Exception as e:
            st.error(f"Error: {e}")
                        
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
    
if "relational_diagram" in st.session_state:
        st.divider()
        st.header("Generated Relational Schema")
        rel_bytes = st.session_state["relational_diagram"].pipe(format="png")
        img = Image.open(io.BytesIO(rel_bytes))
        img_width, img_height = img.size
        dynamic_height = int(1000 * (img_height / img_width))
        
        fig = px.imshow(img).update_layout(
            margin=dict(l=0, r=0, b=0, t=0), 
            dragmode="pan",
            height=dynamic_height,
            autosize=True
        )
        fig.update_xaxes(visible=False).update_yaxes(visible=False)
        st.plotly_chart(fig, use_container_width=True, config={'scrollZoom': True})
        st.download_button("Download Schema", rel_bytes, "relational_schema.png", "image/png")
        
def add_q(text):
    st.session_state["q_box"] = st.session_state.get("q_box", "") + text
with query_tab:
    db_json = st.text_area("DB JSON", value='{"Emp":[{"Id":1,"Name":"Ali","Sal":5000}],"Dept":[{"Id":10,"Name":"IT"}]}')
    try:
        tables = {k: Table(k, v) for k, v in json.loads(db_json).items()}
        btns = [("SELECT", "SELECT(table, col, ==, val)"), ("PROJECT", "PROJECT(table, col1, col2)"), 
                ("JOIN", "JOIN(t1, t2, c1, c2)"), ("UNION", "UNION(t1, t2)"), 
                ("INTERSECT", "INTERSECTION(t1, t2)"), ("DIFFERENCE", "DIFFERENCE(t1, t2)"), 
                ("AGGREGATE", "AGGREGATE(t, g_col, a_col, sum)")]
        cols = st.columns(7)
        for i, (btn, tmpl) in enumerate(btns):
            cols[i].button(btn, on_click=add_q, args=(tmpl,))
        
        q = st.text_area("Query", key="q_box")
        if st.button("Run") and q.strip():
            res = Parser.parse_query(q, tables)
            if res.rows:
                st.dataframe(res.rows, use_container_width=True)
            else:
                st.warning("Empty Table")
    except Exception as e:
        st.error(e)