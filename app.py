
import streamlit as st

# Page title
st.title("Interactive Database Normalization Analyzer")

st.write("Analyze your database schema step by step.")

# Section for entering database details
st.header("1. Database Schema Input")

# Get relation name from the user
relation_name = st.text_input("Enter Relation Name")

# Get attributes from the user
attributes_input = st.text_input(
    "Enter Attributes (separate them using commas)",
    placeholder="Student_ID, Student_Name, Course_ID, Course_Name"
)

# Convert comma-separated attributes into a Python list
attributes = [
    attribute.strip()
    for attribute in attributes_input.split(",")
    if attribute.strip()
]

# Display the entered details
if relation_name and attributes:
    st.subheader("Schema Preview")

    st.write("Relation Name:", relation_name)
    st.write("Attributes:", attributes)
    st.write("Number of Attributes:", len(attributes))



# Primary Key Selection
st.header("2. Primary Key Selection")

# Allow users to select one or more attributes
primary_key = st.multiselect(
    "Select Primary Key Attribute(s)",
    options=attributes
)

# Display the selected primary key
if primary_key:
    st.success(
        "Selected Primary Key: " + ", ".join(primary_key)
    )
else:
    st.info("Please select your primary key.")

