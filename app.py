
import streamlit as st
from itertools import combinations


# --------------------------------------------------
# FUNCTION 1: Calculate Attribute Closure
# --------------------------------------------------

def calculate_closure(attribute_set, functional_dependencies):

    # Start with the given attributes
    closure = set(attribute_set)

    # Continue checking until no new attribute is added
    changed = True

    while changed:
        changed = False

        for determinant, dependent in functional_dependencies:

            # Handle determinants containing multiple attributes
            determinant_attributes = {
                attr.strip()
                for attr in determinant.split(",")
            }

            # Check whether all determinant attributes are available
            if determinant_attributes.issubset(closure):

                if dependent not in closure:
                    closure.add(dependent)
                    changed = True

    return closure


# --------------------------------------------------
# FUNCTION 2: Find All Candidate Keys
# --------------------------------------------------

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

            # Check whether closure contains all relation attributes
            if set(attributes).issubset(closure):

                # Check whether the combination is minimal
                is_minimal = True

                for key in candidate_keys:

                    if set(key).issubset(set(combination)):
                        is_minimal = False
                        break

                if is_minimal:
                    candidate_keys.append(combination)

    return candidate_keys



# --------------------------------------------------
# FUNCTION 3: Find Partial Dependencies
# --------------------------------------------------

def find_partial_dependencies(
    candidate_keys,
    functional_dependencies
):

    partial_dependencies = []

    # Find all prime attributes
    prime_attributes = set()

    for key in candidate_keys:
        prime_attributes.update(key)

    # Check every functional dependency
    for determinant, dependent in functional_dependencies:

        # Convert determinant into a set
        determinant_attributes = {
            attr.strip()
            for attr in determinant.split(",")
        }

        # Check against every candidate key
        for key in candidate_keys:

            candidate_key_set = set(key)

            # Check whether determinant is a proper subset
            if (
                determinant_attributes < candidate_key_set
                and dependent not in prime_attributes
            ):

                partial_dependencies.append(
                    (determinant, dependent)
                )

                break

    return partial_dependencies




# --------------------------------------------------
# FUNCTION 4: Find 3NF Violations
# --------------------------------------------------

def find_3nf_violations(
    attributes,
    candidate_keys,
    functional_dependencies
):

    violations = []

    # Find all prime attributes
    prime_attributes = set()

    for key in candidate_keys:
        prime_attributes.update(key)

    # Check every functional dependency
    for determinant, dependent in functional_dependencies:

        # Convert determinant into a set
        determinant_attributes = {
            attr.strip()
            for attr in determinant.split(",")
        }

        # Calculate determinant closure
        closure = calculate_closure(
            determinant_attributes,
            functional_dependencies
        )

        # Check whether determinant is a superkey
        is_superkey = set(attributes).issubset(closure)

        # Check the 3NF condition
        if not is_superkey and dependent not in prime_attributes:

            violations.append(
                (determinant, dependent)
            )

    return violations




# --------------------------------------------------
# FUNCTION 5: Find BCNF Violations
# --------------------------------------------------

def find_bcnf_violations(
    attributes,
    functional_dependencies
):

    violations = []

    # Check every functional dependency
    for determinant, dependent in functional_dependencies:

        # Convert determinant into a set
        determinant_attributes = {
            attr.strip()
            for attr in determinant.split(",")
        }

        # Calculate determinant closure
        closure = calculate_closure(
            determinant_attributes,
            functional_dependencies
        )

        # Check whether determinant is a superkey
        is_superkey = set(attributes).issubset(closure)

        # In BCNF, every non-trivial determinant must be a superkey
        if not is_superkey:

            violations.append(
                (determinant, dependent)
            )

    return violations




# --------------------------------------------------
# FUNCTION 6: Generate 3NF Decomposition
# --------------------------------------------------

def generate_3nf_decomposition(
    attributes,
    candidate_keys,
    functional_dependencies
):

    relations = {}

    # Group functional dependencies by determinant
    for determinant, dependent in functional_dependencies:

        determinant_attributes = {
            attr.strip()
            for attr in determinant.split(",")
        }

        # Ignore trivial dependencies
        if dependent in determinant_attributes:
            continue

        # Use the determinant as the grouping key
        determinant_key = frozenset(determinant_attributes)

        if determinant_key not in relations:
            relations[determinant_key] = set(
                determinant_attributes
            )

        # Add the dependent attribute
        relations[determinant_key].add(dependent)

    # Convert relation dictionary into a list
    decomposed_relations = list(relations.values())

    # Remove duplicate or redundant subset relations
    final_relations = []

    for relation in decomposed_relations:

        is_subset = any(
            relation < other_relation
            for other_relation in decomposed_relations
        )

        if not is_subset and relation not in final_relations:
            final_relations.append(relation)

    # Make sure at least one relation contains a candidate key
    for key in candidate_keys:

        key_set = set(key)

        key_is_present = any(
            key_set.issubset(relation)
            for relation in final_relations
        )

        if not key_is_present:
            final_relations.append(key_set)

    return final_relations






# --------------------------------------------------
# STREAMLIT APPLICATION
# --------------------------------------------------

# Page title
st.title("Interactive Database Normalization Analyzer")

st.write("Analyze your database schema step by step.")


# --------------------------------------------------
# 1. DATABASE SCHEMA INPUT
# --------------------------------------------------

st.header("1. Database Schema Input")

# Get relation name
relation_name = st.text_input("Enter Relation Name")

# Get attributes
attributes_input = st.text_input(
    "Enter Attributes (separate them using commas)",
    placeholder="Student_ID, Student_Name, Course_ID, Course_Name"
)

# Convert comma-separated input into a list
attributes = [
    attribute.strip()
    for attribute in attributes_input.split(",")
    if attribute.strip()
]

# Remove duplicate attribute names while preserving order
attributes = list(dict.fromkeys(attributes))

# Display schema details
if relation_name and attributes:

    st.subheader("Schema Preview")

    st.write("Relation Name:", relation_name)
    st.write("Attributes:", attributes)
    st.write("Number of Attributes:", len(attributes))


# --------------------------------------------------
# 2. PRIMARY KEY SELECTION
# --------------------------------------------------

st.header("2. Primary Key Selection")

# Allow users to select one or more attributes
primary_key = st.multiselect(
    "Select Primary Key Attribute(s)",
    options=attributes
)

# Display selected primary key
if primary_key:

    st.success(
        "Selected Primary Key: " + ", ".join(primary_key)
    )

else:

    st.info("Please select your primary key.")


# --------------------------------------------------
# 3. FUNCTIONAL DEPENDENCY INPUT
# --------------------------------------------------

st.header("3. Functional Dependency Input")

st.write("Enter one functional dependency per line.")
st.write("Use the format: Determinant -> Dependent")

# Get functional dependencies
fd_input = st.text_area(
    "Enter Functional Dependencies",
    placeholder=(
        "Student_ID -> Student_Name\n"
        "Course_ID -> Course_Name, Instructor_ID\n"
        "Instructor_ID -> Instructor_Name"
    )
)

# Store functional dependencies
functional_dependencies = []

# Store invalid dependency lines
invalid_dependencies = []

# Process the entered dependencies
if fd_input.strip():

    for fd in fd_input.splitlines():

        fd = fd.strip()

        if "->" in fd:

            determinant, dependent = fd.split("->", 1)

            determinant = determinant.strip()

            # Separate multiple dependent attributes
            dependent_attributes = [
                attribute.strip()
                for attribute in dependent.split(",")
                if attribute.strip()
            ]

            # Separate multiple determinant attributes
            determinant_attributes = [
                attribute.strip()
                for attribute in determinant.split(",")
                if attribute.strip()
            ]

            # Validate attributes against the schema
            if (
                determinant_attributes
                and dependent_attributes
                and all(attr in attributes for attr in determinant_attributes)
                and all(attr in attributes for attr in dependent_attributes)
            ):

                for dependent_attribute in dependent_attributes:

                    functional_dependencies.append(
                        (determinant, dependent_attribute)
                    )

            else:

                invalid_dependencies.append(fd)

        else:

            invalid_dependencies.append(fd)


# Display functional dependency preview
if functional_dependencies:

    st.subheader("Functional Dependency Preview")

    for determinant, dependent in functional_dependencies:

        st.write(f"{determinant} → {dependent}")


if invalid_dependencies:

    st.warning(
        "Some dependencies are invalid or contain attributes "
        "not present in your schema: "
        + "; ".join(invalid_dependencies)
    )


# --------------------------------------------------
# 4. CANDIDATE KEY ANALYSIS
# --------------------------------------------------

st.header("4. Candidate Key Analysis")

# Check whether the required inputs are available
if attributes and functional_dependencies:

    # Calculate candidate keys
    candidate_keys = find_candidate_keys(
        attributes,
        functional_dependencies
    )

    # Display candidate keys
    if candidate_keys:

        st.subheader("Candidate Keys Found")

        for index, key in enumerate(candidate_keys, start=1):

            st.success(
                f"Candidate Key {index}: {', '.join(key)}"
            )

        st.write(
            "Total Number of Candidate Keys:",
            len(candidate_keys)
        )

    else:

        st.warning("No candidate keys found.")

else:

    st.info(
        "Please enter valid attributes and functional dependencies "
        "to calculate candidate keys."
    )




# --------------------------------------------------
# 5. FIRST NORMAL FORM (1NF) ANALYSIS
# --------------------------------------------------

st.header("5. First Normal Form (1NF) Analysis")

st.write(
    "Check whether every cell contains only one atomic value."
)

# Ask the user about atomicity
atomic_values = st.radio(
    "Are all attribute values atomic (single-valued)?",
    options=["Yes", "No", "Not Sure"],
    index=2
)

# Display the 1NF result
if atomic_values == "Yes":

    st.success(
        "1NF Check Passed: All values are confirmed to be atomic."
    )

elif atomic_values == "No":

    st.error(
        "1NF Check Failed: Some attributes contain multiple values."
    )

else:

    st.warning(
        "1NF cannot be confirmed. Please inspect your table data."
    )




# --------------------------------------------------
# 6. SECOND NORMAL FORM (2NF) ANALYSIS
# --------------------------------------------------

st.header("6. Second Normal Form (2NF) Analysis")

if attributes and functional_dependencies:

    # Calculate candidate keys
    candidate_keys = find_candidate_keys(
        attributes,
        functional_dependencies
    )

    if not candidate_keys:

        st.warning(
            "Cannot perform 2NF analysis because no candidate key was found."
        )

    elif atomic_values != "Yes":

        st.warning(
            "Please confirm that the relation satisfies 1NF "
            "before checking 2NF."
        )

    else:

        # Find partial dependencies
        partial_dependencies = find_partial_dependencies(
            candidate_keys,
            functional_dependencies
        )

        if partial_dependencies:

            st.error(
                "2NF Check Failed: Partial dependencies were found."
            )

            st.subheader("Partial Dependencies")

            for determinant, dependent in partial_dependencies:

                st.write(
                    f"{determinant} → {dependent}"
                )

            st.info(
                "These non-prime attributes depend on only "
                "part of a candidate key."
            )

        else:

            st.success(
                "2NF Check Passed: No partial dependencies found."
            )

else:

    st.info(
        "Enter attributes and functional dependencies "
        "to perform 2NF analysis."
    )




# --------------------------------------------------
# 7. THIRD NORMAL FORM (3NF) ANALYSIS
# --------------------------------------------------

st.header("7. Third Normal Form (3NF) Analysis")

if attributes and functional_dependencies:

    # Calculate candidate keys
    candidate_keys = find_candidate_keys(
        attributes,
        functional_dependencies
    )

    if not candidate_keys:

        st.warning(
            "Cannot perform 3NF analysis because no candidate key was found."
        )

    elif atomic_values != "Yes":

        st.warning(
            "Please confirm that the relation satisfies 1NF first."
        )

    else:

        # Find 3NF violations
        violations = find_3nf_violations(
            attributes,
            candidate_keys,
            functional_dependencies
        )

        if violations:

            st.error(
                "3NF Check Failed: Functional dependency violations found."
            )

            st.subheader("3NF Violations")

            for determinant, dependent in violations:

                st.write(
                    f"{determinant} → {dependent}"
                )

            st.info(
                "The determinant is not a superkey and the dependent "
                "attribute is not prime."
            )

        else:

            st.success(
                "3NF Check Passed: All functional dependencies "
                "satisfy the 3NF condition."
            )

else:

    st.info(
        "Enter attributes and functional dependencies "
        "to perform 3NF analysis."
    )



# --------------------------------------------------
# 8. BOYCE-CODD NORMAL FORM (BCNF) ANALYSIS
# --------------------------------------------------

st.header("8. Boyce-Codd Normal Form (BCNF) Analysis")

if attributes and functional_dependencies:

    if not find_candidate_keys(attributes, functional_dependencies):

        st.warning(
            "Cannot perform BCNF analysis because no candidate key was found."
        )

    elif atomic_values != "Yes":

        st.warning(
            "Please confirm that the relation satisfies 1NF first."
        )

    else:

        # Find BCNF violations
        bcnf_violations = find_bcnf_violations(
            attributes,
            functional_dependencies
        )

        if bcnf_violations:

            st.error(
                "BCNF Check Failed: Non-superkey determinants found."
            )

            st.subheader("BCNF Violations")

            for determinant, dependent in bcnf_violations:

                st.write(
                    f"{determinant} → {dependent}"
                )

            st.info(
                "Every determinant in BCNF must be a superkey."
            )

        else:

            st.success(
                "BCNF Check Passed: Every determinant is a superkey."
            )

else:

    st.info(
        "Enter attributes and functional dependencies "
        "to perform BCNF analysis."
    )






# --------------------------------------------------
# 9. AUTOMATIC DATABASE DECOMPOSITION
# --------------------------------------------------

st.header("9. Automatic Database Decomposition")

if attributes and functional_dependencies:

    candidate_keys = find_candidate_keys(
        attributes,
        functional_dependencies
    )

    if candidate_keys:

        # Generate decomposed relations
        decomposed_relations = generate_3nf_decomposition(
            attributes,
            candidate_keys,
            functional_dependencies
        )

        st.subheader("Proposed Normalized Tables")

        for index, relation in enumerate(
            decomposed_relations,
            start=1
        ):

            st.write(f"### Table {index}")

            st.write(
                "Attributes:",
                ", ".join(sorted(relation))
            )

            # Show candidate key attributes in this table
            for key in candidate_keys:

                if set(key).issubset(relation):

                    st.success(
                        "Contains candidate key: "
                        + ", ".join(key)
                    )

        st.info(
            "These tables are generated using a basic "
            "3NF synthesis approach based on the supplied "
            "functional dependencies."
        )

    else:

        st.warning(
            "Cannot decompose the relation because no candidate key was found."
        )

else:

    st.info(
        "Enter attributes and functional dependencies "
        "to generate decomposed tables."
    )




