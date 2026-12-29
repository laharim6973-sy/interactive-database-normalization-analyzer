
import streamlit as st

from itertools import combinations


# Function to calculate attribute closure
def calculate_closure(attribute_set, functional_dependencies):

    # Start with the given attributes
    closure = set(attribute_set)

    # Keep checking dependencies until no new attribute is added
    changed = True

    while changed:
        changed = False

        for determinant, dependent in functional_dependencies:

            # Handle determinants containing multiple attributes
            determinant_attributes = {
                attr.strip()
                for attr in determinant.split(",")
            }

            # Check whether all determinant attributes are in closure
            if determinant_attributes.issubset(closure):

                if dependent not in closure:
                    closure.add(dependent)
                    changed = True

    return closure


# Page title
st.title("Interactive Database Normalization Analyzer")

st.write("Analyze your database schema step by step.")


# 1. Database Schema Input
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


# 2. Primary Key Selection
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


# 3. Functional Dependency Input
st.header("3. Functional Dependency Input")

st.write("Enter one functional dependency per line.")
st.write("Use the format: Determinant -> Dependent")

# Get functional dependencies from the user
fd_input = st.text_area(
    "Enter Functional Dependencies",
    placeholder=(
        "Student_ID -> Student_Name\n"
        "Course_ID -> Course_Name, Instructor_ID\n"
        "Instructor_ID -> Instructor_Name"
    )
)

# Store the functional dependencies
functional_dependencies = []

# Process the entered dependencies
if fd_input.strip():

    for fd in fd_input.splitlines():

        if "->" in fd:

            determinant, dependent = fd.split("->", 1)

            determinant = determinant.strip()

            # Separate multiple dependent attributes
            dependent_attributes = [
                attribute.strip()
                for attribute in dependent.split(",")
                if attribute.strip()
            ]

            if determinant and dependent_attributes:

                for dependent_attribute in dependent_attributes:

                    functional_dependencies.append(
                        (determinant, dependent_attribute)
                    )

    # Display the entered dependencies
    if functional_dependencies:

        st.subheader("Functional Dependency Preview")

        for determinant, dependent in functional_dependencies:
            st.write(f"{determinant} → {dependent}")

    else:
        st.warning("Please enter valid functional dependencies.")



# Function to find all candidate keys
def find_candidate_keys(attributes, functional_dependencies):

    candidate_keys = []

    # Check combinations of different sizes
    for size in range(1, len(attributes) + 1):

        for combination in combinations(attributes, size):

            # Calculate closure of the combination
            closure = calculate_closure(
                combination,
                functional_dependencies
            )

            # Check whether closure contains all attributes
            if set(attributes).issubset(closure):

                # Check minimality
                is_minimal = True

                for key in candidate_keys:
                    if set(key).issubset(set(combination)):
                        is_minimal = False
                        break

                if is_minimal:
                    candidate_keys.append(combination)

    return candidate_keys

