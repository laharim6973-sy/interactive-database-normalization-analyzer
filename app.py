
import streamlit as st
from itertools import combinations


# --------------------------------------------------
# FUNCTION 1: Calculate Attribute Closure
# --------------------------------------------------

def calculate_closure(attribute_set, functional_dependencies):

    closure = set(attribute_set)

    changed = True

    while changed:
        changed = False

        for determinant, dependent in functional_dependencies:

            determinant_attributes = {
                attr.strip()
                for attr in determinant.split(",")
            }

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

    for size in range(1, len(attributes) + 1):

        for combination in combinations(attributes, size):

            closure = calculate_closure(
                combination,
                functional_dependencies
            )

            if set(attributes).issubset(closure):

                is_minimal = True

                for key in candidate_keys:

                    if set(key).issubset(set(combination)):
                        is_minimal = False
                        break

                if is_minimal:
                    candidate_keys.append(combination)

    return candidate_keys


# --------------------------------------------------
# FUNCTION 3: Find Prime Attributes
# --------------------------------------------------

def find_prime_attributes(candidate_keys):

    prime_attributes = set()

    for key in candidate_keys:
        prime_attributes.update(key)

    return prime_attributes


# --------------------------------------------------
# FUNCTION 4: Find Partial Dependencies
# --------------------------------------------------

def find_partial_dependencies(
    attributes,
    candidate_keys,
    functional_dependencies
):

    partial_dependencies = []

    prime_attributes = find_prime_attributes(candidate_keys)

    # Check every proper subset of every candidate key
    for key in candidate_keys:

        key_attributes = list(key)

        for size in range(1, len(key_attributes)):

            for subset in combinations(key_attributes, size):

                closure = calculate_closure(
                    subset,
                    functional_dependencies
                )

                # Find non-prime attributes determined by this subset
                for dependent in closure:

                    if (
                        dependent in attributes
                        and dependent not in subset
                        and dependent not in prime_attributes
                    ):

                        dependency = (
                            ", ".join(subset),
                            dependent
                        )

                        if dependency not in partial_dependencies:
                            partial_dependencies.append(dependency)

    return partial_dependencies


# --------------------------------------------------
# FUNCTION 5: Find 3NF Violations
# --------------------------------------------------

def find_3nf_violations(
    attributes,
    candidate_keys,
    functional_dependencies
):

    violations = []

    prime_attributes = find_prime_attributes(candidate_keys)

    # Check all possible determinant combinations
    for size in range(1, len(attributes) + 1):

        for determinant in combinations(attributes, size):

            closure = calculate_closure(
                determinant,
                functional_dependencies
            )

            is_superkey = set(attributes).issubset(closure)

            if is_superkey:
                continue

            for dependent in closure:

                # Ignore trivial dependencies
                if dependent in determinant:
                    continue

                if dependent not in prime_attributes:

                    dependency = (
                        ", ".join(determinant),
                        dependent
                    )

                    if dependency not in violations:
                        violations.append(dependency)

    return violations


# --------------------------------------------------
# FUNCTION 6: Find BCNF Violations
# --------------------------------------------------

def find_bcnf_violations(
    attributes,
    functional_dependencies
):

    violations = []

    # Check all possible determinant combinations
    for size in range(1, len(attributes) + 1):

        for determinant in combinations(attributes, size):

            closure = calculate_closure(
                determinant,
                functional_dependencies
            )

            is_superkey = set(attributes).issubset(closure)

            if not is_superkey:

                for dependent in closure:

                    # Ignore trivial dependencies
                    if dependent in determinant:
                        continue

                    dependency = (
                        ", ".join(determinant),
                        dependent
                    )

                    if dependency not in violations:
                        violations.append(dependency)

    return violations


# --------------------------------------------------
# FUNCTION 7: Generate 3NF Decomposition
# --------------------------------------------------

def generate_3nf_decomposition(
    attributes,
    candidate_keys,
    functional_dependencies
):

    relations = {}

    # Group dependencies by determinant
    for determinant, dependent in functional_dependencies:

        determinant_attributes = {
            attr.strip()
            for attr in determinant.split(",")
        }

        # Ignore trivial dependencies
        if dependent in determinant_attributes:
            continue

        determinant_key = frozenset(determinant_attributes)

        if determinant_key not in relations:

            relations[determinant_key] = set(
                determinant_attributes
            )

        relations[determinant_key].add(dependent)

    decomposed_relations = list(relations.values())

    # Remove relations that are proper subsets of other relations
    final_relations = []

    for relation in decomposed_relations:

        is_subset = any(
            relation < other_relation
            for other_relation in decomposed_relations
        )

        if not is_subset and relation not in final_relations:
            final_relations.append(relation)

    # Make sure at least one relation contains an original candidate key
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
# FUNCTION 8: Find Local Candidate Keys
# --------------------------------------------------

def find_local_candidate_keys(
    relation,
    functional_dependencies
):

    local_attributes = sorted(relation)

    # Generate the projected FDs for this decomposed relation.
    # This also considers dependencies implied by the original FDs.
    local_fds = []

    for size in range(1, len(local_attributes) + 1):

        for subset in combinations(local_attributes, size):

            closure = calculate_closure(
                subset,
                functional_dependencies
            )

            for dependent in closure:

                if (
                    dependent in relation
                    and dependent not in subset
                ):

                    local_fds.append(
                        (", ".join(subset), dependent)
                    )

    return find_candidate_keys(
        local_attributes,
        local_fds
    )




# --------------------------------------------------
# FUNCTION 9: Generate PostgreSQL CREATE TABLE SQL
# --------------------------------------------------

def generate_postgresql_sql(
    decomposed_relations,
    functional_dependencies
):

    sql_statements = []

    table_names = []

    # Generate names for the decomposed tables
    for index in range(len(decomposed_relations)):

        table_names.append(f"Table_{index + 1}")

    # Generate SQL for each table
    for index, relation in enumerate(decomposed_relations):

        table_name = table_names[index]

        # Find candidate keys of the current table
        local_keys = find_local_candidate_keys(
            relation,
            functional_dependencies
        )

        columns = []

        # Add each attribute as a column
        for attribute in sorted(relation):

            column_definition = (
                f"    {attribute} VARCHAR(255)"
            )

            columns.append(column_definition)

        # Use the first local candidate key as the primary key
        if local_keys:

            primary_key = list(local_keys[0])

            columns.append(
                "    PRIMARY KEY (" + ", ".join(primary_key) + ")"
            )

        # Combine all column definitions
        sql = (
            f"CREATE TABLE {table_name} (\n"
            + ",\n".join(columns)
            + "\n);"
        )

        sql_statements.append(sql)

    return sql_statements



# --------------------------------------------------
# 10. POSTGRESQL SQL GENERATION
# --------------------------------------------------

st.header("10. PostgreSQL SQL Generation")

if attributes and functional_dependencies:

    candidate_keys = find_candidate_keys(
        attributes,
        functional_dependencies
    )

    if candidate_keys:

        decomposed_relations = generate_3nf_decomposition(
            attributes,
            candidate_keys,
            functional_dependencies
        )

        sql_statements = generate_postgresql_sql(
            decomposed_relations,
            functional_dependencies
        )

        st.subheader("Generated PostgreSQL SQL")

        for index, sql in enumerate(sql_statements, start=1):

            st.write(f"### Table {index}")

            st.code(sql, language="sql")

    else:

        st.warning(
            "Candidate keys are required to generate SQL."
        )

else:

    st.info(
        "Enter your schema and functional dependencies first."
    )



# --------------------------------------------------
# STREAMLIT APPLICATION
# --------------------------------------------------

st.set_page_config(
    page_title="Database Normalization Analyzer",
    page_icon="📊",
    layout="wide"
)

st.title("Interactive Database Normalization Analyzer")

st.write(
    "Analyze your database schema step by step."
)


# --------------------------------------------------
# 1. DATABASE SCHEMA INPUT
# --------------------------------------------------

st.header("1. Database Schema Input")

relation_name = st.text_input(
    "Enter Relation Name"
)

attributes_input = st.text_input(
    "Enter Attributes (separate them using commas)",
    placeholder="Student_ID, Student_Name, Course_ID, Course_Name"
)

attributes = [
    attribute.strip()
    for attribute in attributes_input.split(",")
    if attribute.strip()
]

# Remove duplicate attributes
attributes = list(dict.fromkeys(attributes))

if relation_name and attributes:

    st.subheader("Schema Preview")

    st.write("Relation Name:", relation_name)
    st.write("Attributes:", attributes)
    st.write("Number of Attributes:", len(attributes))


# --------------------------------------------------
# 2. PRIMARY KEY SELECTION
# --------------------------------------------------

st.header("2. Primary Key Selection")

primary_key = st.multiselect(
    "Select Primary Key Attribute(s)",
    options=attributes
)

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

fd_input = st.text_area(
    "Enter Functional Dependencies",
    placeholder=(
        "Student_ID -> Student_Name\n"
        "Course_ID -> Course_Name, Instructor_ID\n"
        "Instructor_ID -> Instructor_Name"
    )
)

functional_dependencies = []
invalid_dependencies = []

if fd_input.strip():

    for fd in fd_input.splitlines():

        fd = fd.strip()

        if "->" in fd:

            determinant, dependent = fd.split("->", 1)

            determinant = determinant.strip()

            determinant_attributes = [
                attr.strip()
                for attr in determinant.split(",")
                if attr.strip()
            ]

            dependent_attributes = [
                attr.strip()
                for attr in dependent.split(",")
                if attr.strip()
            ]

            if (
                determinant_attributes
                and dependent_attributes
                and all(
                    attr in attributes
                    for attr in determinant_attributes
                )
                and all(
                    attr in attributes
                    for attr in dependent_attributes
                )
            ):

                for dependent_attribute in dependent_attributes:

                    functional_dependencies.append(
                        (determinant, dependent_attribute)
                    )

            else:

                invalid_dependencies.append(fd)

        else:

            invalid_dependencies.append(fd)


if functional_dependencies:

    st.subheader("Functional Dependency Preview")

    for determinant, dependent in functional_dependencies:

        st.write(f"{determinant} → {dependent}")


if invalid_dependencies:

    st.warning(
        "Invalid dependencies or attributes not present in schema: "
        + "; ".join(invalid_dependencies)
    )


# --------------------------------------------------
# 4. CANDIDATE KEY ANALYSIS
# --------------------------------------------------

st.header("4. Candidate Key Analysis")

if attributes and functional_dependencies:

    candidate_keys = find_candidate_keys(
        attributes,
        functional_dependencies
    )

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
        "Enter valid attributes and functional dependencies "
        "to calculate candidate keys."
    )


# --------------------------------------------------
# 5. FIRST NORMAL FORM (1NF) ANALYSIS
# --------------------------------------------------

st.header("5. First Normal Form (1NF) Analysis")

st.write(
    "Check whether every cell contains only one atomic value."
)

atomic_values = st.radio(
    "Are all attribute values atomic (single-valued)?",
    options=["Yes", "No", "Not Sure"],
    index=2
)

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

    candidate_keys = find_candidate_keys(
        attributes,
        functional_dependencies
    )

    if atomic_values != "Yes":

        st.warning(
            "Please confirm that the relation satisfies 1NF "
            "before checking 2NF."
        )

    else:

        partial_dependencies = find_partial_dependencies(
            attributes,
            candidate_keys,
            functional_dependencies
        )

        if partial_dependencies:

            st.error(
                "2NF Check Failed: Partial dependencies were found."
            )

            st.subheader("Partial Dependencies")

            for determinant, dependent in partial_dependencies:

                st.write(f"{determinant} → {dependent}")

            st.info(
                "These non-prime attributes are determined by "
                "a proper subset of a candidate key."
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

    candidate_keys = find_candidate_keys(
        attributes,
        functional_dependencies
    )

    if atomic_values != "Yes":

        st.warning(
            "Please confirm that the relation satisfies 1NF first."
        )

    else:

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

                st.write(f"{determinant} → {dependent}")

            st.info(
                "The determinant is not a superkey and the "
                "dependent attribute is not prime."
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

    candidate_keys = find_candidate_keys(
        attributes,
        functional_dependencies
    )

    if atomic_values != "Yes":

        st.warning(
            "Please confirm that the relation satisfies 1NF first."
        )

    else:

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

                st.write(f"{determinant} → {dependent}")

            st.info(
                "Every determinant in BCNF must be a superkey."
            )

        else:

            st.success(
                "BCNF Check Passed: Every non-trivial determinant "
                "is a superkey."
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

            # Calculate candidate keys of this table
            local_keys = find_local_candidate_keys(
                relation,
                functional_dependencies
            )

            st.write("Local Candidate Keys:")

            if local_keys:

                for key in local_keys:

                    st.success(", ".join(key))

            else:

                st.warning(
                    "Could not identify a local candidate key."
                )

        st.info(
            "These are proposed decomposed relations generated "
            "using a basic 3NF synthesis approach. Formal "
            "lossless-join and dependency-preservation guarantees "
            "have not yet been verified."
        )

    else:

        st.warning(
            "Cannot decompose the relation because no candidate key "
            "was found."
        )

else:

    st.info(
        "Enter attributes and functional dependencies "
        "to generate decomposed tables."
    )
