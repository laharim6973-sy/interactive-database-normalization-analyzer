
import streamlit as st
from itertools import combinations


# ==================================================
# PAGE CONFIGURATION
# ==================================================

st.set_page_config(
    page_title="Database Normalization Analyzer",
    page_icon="📊",
    layout="wide"
)


# ==================================================
# FUNCTION 1: ATTRIBUTE CLOSURE
# ==================================================

def calculate_closure(attribute_set, functional_dependencies):

    closure = set(attribute_set)

    changed = True

    while changed:
        changed = False

        for determinant, dependent in functional_dependencies:

            determinant_attributes = {
                attr.strip()
                for attr in determinant.split(",")
                if attr.strip()
            }

            if determinant_attributes.issubset(closure):
                if dependent not in closure:
                    closure.add(dependent)
                    changed = True

    return closure


# ==================================================
# FUNCTION 2: FIND CANDIDATE KEYS
# ==================================================

def find_candidate_keys(attributes, functional_dependencies):

    candidate_keys = []

    for size in range(1, len(attributes) + 1):

        for combination in combinations(attributes, size):

            closure = calculate_closure(
                combination,
                functional_dependencies
            )

            if set(attributes).issubset(closure):

                if not any(
                    set(key).issubset(set(combination))
                    for key in candidate_keys
                ):
                    candidate_keys.append(combination)

    return candidate_keys


# ==================================================
# FUNCTION 3: FIND PRIME ATTRIBUTES
# ==================================================

def find_prime_attributes(candidate_keys):

    prime_attributes = set()

    for key in candidate_keys:
        prime_attributes.update(key)

    return prime_attributes


# ==================================================
# FUNCTION 4: MINIMAL COVER
# ==================================================

def find_minimal_cover(functional_dependencies):

    # Step 1: Convert dependencies into sets

    dependencies = []

    for determinant, dependent in functional_dependencies:

        determinant_set = frozenset(
            attr.strip()
            for attr in determinant.split(",")
            if attr.strip()
        )

        dependencies.append(
            (determinant_set, dependent)
        )

    # Step 2: Remove extraneous attributes from determinants

    for index in range(len(dependencies)):

        determinant, dependent = dependencies[index]

        for attribute in list(determinant):

            reduced_determinant = determinant - {attribute}

            temporary_fds = [
                (", ".join(sorted(left)), right)
                for left, right in dependencies
            ]

            closure = calculate_closure(
                reduced_determinant,
                temporary_fds
            )

            if dependent in closure:

                determinant = reduced_determinant

                dependencies[index] = (
                    determinant,
                    dependent
                )

    # Step 3: Remove redundant dependencies

    index = 0

    while index < len(dependencies):

        current = dependencies[index]

        remaining = (
            dependencies[:index] + dependencies[index + 1:]
        )

        temporary_fds = [
            (", ".join(sorted(left)), right)
            for left, right in remaining
        ]

        closure = calculate_closure(
            current[0],
            temporary_fds
        )

        if current[1] in closure:
            dependencies.pop(index)
        else:
            index += 1

    return [
        (", ".join(sorted(determinant)), dependent)
        for determinant, dependent in dependencies
    ]


# ==================================================
# HELPER: STORE MINIMAL VIOLATIONS
# ==================================================

def add_minimal_dependency(violations, determinant, dependent):

    new_set = set(determinant)

    for old_determinant, old_dependent in violations:

        if old_dependent == dependent:

            if set(old_determinant).issubset(new_set):
                return

    violations[:] = [
        (old_determinant, old_dependent)
        for old_determinant, old_dependent in violations
        if not (
            old_dependent == dependent
            and new_set < set(old_determinant)
        )
    ]

    violations.append((tuple(determinant), dependent))


# ==================================================
# FUNCTION 5: FIND PARTIAL DEPENDENCIES
# ==================================================

def find_partial_dependencies(
    attributes,
    candidate_keys,
    functional_dependencies
):

    violations = []
    prime_attributes = find_prime_attributes(candidate_keys)

    for key in candidate_keys:

        for size in range(1, len(key)):

            for subset in combinations(key, size):

                closure = calculate_closure(
                    subset,
                    functional_dependencies
                )

                for dependent in sorted(closure):

                    if (
                        dependent in attributes
                        and dependent not in subset
                        and dependent not in prime_attributes
                    ):

                        add_minimal_dependency(
                            violations,
                            subset,
                            dependent
                        )

    return [
        (", ".join(determinant), dependent)
        for determinant, dependent in violations
    ]


# ==================================================
# FUNCTION 6: FIND 3NF VIOLATIONS
# ==================================================

def find_3nf_violations(
    attributes,
    candidate_keys,
    functional_dependencies
):

    violations = []
    prime_attributes = find_prime_attributes(candidate_keys)

    for size in range(1, len(attributes) + 1):

        for determinant in combinations(attributes, size):

            closure = calculate_closure(
                determinant,
                functional_dependencies
            )

            is_superkey = set(attributes).issubset(closure)

            if is_superkey:
                continue

            for dependent in sorted(closure):

                if (
                    dependent not in determinant
                    and dependent not in prime_attributes
                ):

                    add_minimal_dependency(
                        violations,
                        determinant,
                        dependent
                    )

    return [
        (", ".join(determinant), dependent)
        for determinant, dependent in violations
    ]


# ==================================================
# FUNCTION 7: FIND BCNF VIOLATIONS
# ==================================================

def find_bcnf_violations(
    attributes,
    functional_dependencies
):

    violations = []

    for size in range(1, len(attributes) + 1):

        for determinant in combinations(attributes, size):

            closure = calculate_closure(
                determinant,
                functional_dependencies
            )

            is_superkey = set(attributes).issubset(closure)

            if not is_superkey:

                for dependent in sorted(closure):

                    if dependent not in determinant:

                        add_minimal_dependency(
                            violations,
                            determinant,
                            dependent
                        )

    return [
        (", ".join(determinant), dependent)
        for determinant, dependent in violations
    ]


# ==================================================
# FUNCTION 8: GENERATE 3NF DECOMPOSITION
# ==================================================

def generate_3nf_decomposition(
    attributes,
    candidate_keys,
    functional_dependencies
):

    minimal_cover = find_minimal_cover(
        functional_dependencies
    )

    relations = []

    # Create a relation for every dependency

    for determinant, dependent in minimal_cover:

        relation = {
            attr.strip()
            for attr in determinant.split(",")
            if attr.strip()
        }

        relation.add(dependent)

        if relation not in relations:
            relations.append(relation)

    # Remove relations contained in another relation

    final_relations = []

    for relation in relations:

        is_subset = any(
            relation < other
            for other in relations
        )

        if not is_subset and relation not in final_relations:
            final_relations.append(relation)

    # Add a candidate-key relation if one is not already present

    for key in candidate_keys:

        key_set = set(key)

        key_present = any(
            key_set.issubset(relation)
            for relation in final_relations
        )

        if not key_present:
            final_relations.append(key_set)

    return final_relations


# ==================================================
# FUNCTION 9: FIND LOCAL CANDIDATE KEYS
# ==================================================

def find_local_candidate_keys(
    relation,
    functional_dependencies
):

    local_attributes = sorted(relation)

    local_fds = []

    # Find dependencies implied within the relation

    for size in range(1, len(local_attributes) + 1):

        for subset in combinations(local_attributes, size):

            closure = calculate_closure(
                subset,
                functional_dependencies
            )

            for dependent in sorted(closure):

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


# ==================================================
# HELPER: QUOTE SQL IDENTIFIERS
# ==================================================

def quote_identifier(identifier):

    return '"' + identifier.replace('"', '""') + '"'


# ==================================================
# FUNCTION 10: GENERATE POSTGRESQL SQL
# ==================================================

def generate_postgresql_sql(
    decomposed_relations,
    functional_dependencies
):

    sql_statements = []

    table_names = [
        f"Table_{index}"
        for index in range(1, len(decomposed_relations) + 1)
    ]

    primary_keys = []

    # Find local primary keys

    for relation in decomposed_relations:

        local_keys = find_local_candidate_keys(
            relation,
            functional_dependencies
        )

        if local_keys:
            primary_keys.append(tuple(local_keys[0]))
        else:
            primary_keys.append(tuple())

    # Generate CREATE TABLE statements

    for index, relation in enumerate(decomposed_relations):

        columns = []

        for attribute in sorted(relation):

            columns.append(
                f"    {quote_identifier(attribute)} VARCHAR(255)"
            )

        if primary_keys[index]:

            pk_columns = ", ".join(
                quote_identifier(attr)
                for attr in primary_keys[index]
            )

            columns.append(
                f"    PRIMARY KEY ({pk_columns})"
            )

        sql = (
            f"CREATE TABLE {quote_identifier(table_names[index])} (\n"
            + ",\n".join(columns)
            + "\n);"
        )

        sql_statements.append(
            (f"Create Table {table_names[index]}", sql)
        )

    # Generate foreign keys based on included primary-key attributes

    created_constraints = set()

    for source_index, source_relation in enumerate(
        decomposed_relations
    ):

        for target_index, target_relation in enumerate(
            decomposed_relations
        ):

            if source_index == target_index:
                continue

            referenced_key = primary_keys[target_index]

            if (
                referenced_key
                and set(referenced_key).issubset(source_relation)
            ):

                source_table = table_names[source_index]
                target_table = table_names[target_index]

                constraint_name = (
                    f"fk_{source_table.lower()}_"
                    f"{target_table.lower()}"
                )

                if constraint_name in created_constraints:
                    continue

                created_constraints.add(constraint_name)

                fk_columns = ", ".join(
                    quote_identifier(attr)
                    for attr in referenced_key
                )

                sql = (
                    f"ALTER TABLE {quote_identifier(source_table)}\n"
                    f"ADD CONSTRAINT {quote_identifier(constraint_name)}\n"
                    f"FOREIGN KEY ({fk_columns})\n"
                    f"REFERENCES {quote_identifier(target_table)} "
                    f"({fk_columns});"
                )

                sql_statements.append(
                    (
                        f"Foreign Key: {source_table} → {target_table}",
                        sql
                    )
                )

    return sql_statements


# ==================================================
# STREAMLIT APPLICATION
# ==================================================

st.title("Interactive Database Normalization Analyzer")

st.write(
    "Analyze your database schema step by step."
)


# ==================================================
# 1. DATABASE SCHEMA INPUT
# ==================================================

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

attributes = list(dict.fromkeys(attributes))

if relation_name and attributes:

    st.subheader("Schema Preview")

    st.write("Relation Name:", relation_name)
    st.write("Attributes:", attributes)
    st.write("Number of Attributes:", len(attributes))


# ==================================================
# 2. FUNCTIONAL DEPENDENCY INPUT
# ==================================================

st.header("2. Functional Dependency Input")

st.write("Enter one functional dependency per line.")
st.write("Format: Determinant -> Dependent")

fd_input = st.text_area(
    "Enter Functional Dependencies",
    placeholder=(
        "Student_ID -> Student_Name\n"
        "Course_ID -> Course_Name\n"
        "Instructor_ID -> Instructor_Name"
    )
)

functional_dependencies = []
invalid_dependencies = []

if fd_input.strip():

    for fd in fd_input.splitlines():

        fd = fd.strip()

        if "->" not in fd:
            invalid_dependencies.append(fd)
            continue

        determinant, dependent = fd.split("->", 1)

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

        valid = (
            determinant_attributes
            and dependent_attributes
            and all(attr in attributes for attr in determinant_attributes)
            and all(attr in attributes for attr in dependent_attributes)
        )

        if valid:

            for dependent_attribute in dependent_attributes:

                dependency = (
                    ", ".join(determinant_attributes),
                    dependent_attribute
                )

                if dependency not in functional_dependencies:
                    functional_dependencies.append(dependency)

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


# ==================================================
# 3. CANDIDATE KEY AND PRIMARY KEY ANALYSIS
# ==================================================

st.header("3. Candidate Key and Primary Key Analysis")

candidate_keys = []

if attributes and not invalid_dependencies:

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
            "Total Candidate Keys:",
            len(candidate_keys)
        )

        key_options = [
            ", ".join(key)
            for key in candidate_keys
        ]

        selected_key = st.selectbox(
            "Choose one candidate key as the primary key",
            options=key_options
        )

        primary_key = tuple(selected_key.split(", "))

        st.success(
            "Selected Primary Key: " + ", ".join(primary_key)
        )

    else:

        st.warning("No candidate key found.")

else:

    st.info(
        "Enter valid attributes and functional dependencies "
        "to calculate candidate keys."
    )


# ==================================================
# 4. FIRST NORMAL FORM
# ==================================================

st.header("4. First Normal Form (1NF) Analysis")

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


# ==================================================
# 5. SECOND NORMAL FORM
# ==================================================

st.header("5. Second Normal Form (2NF) Analysis")

if attributes and candidate_keys:

    if atomic_values != "Yes":

        st.warning(
            "Please confirm 1NF before checking 2NF."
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

            for determinant, dependent in partial_dependencies:
                st.write(f"{determinant} → {dependent}")

        else:

            st.success(
                "2NF Check Passed: No partial dependencies found."
            )

else:

    st.info("Enter a valid schema to perform 2NF analysis.")


# ==================================================
# 6. THIRD NORMAL FORM
# ==================================================

st.header("6. Third Normal Form (3NF) Analysis")

if attributes and candidate_keys:

    if atomic_values != "Yes":

        st.warning(
            "Please confirm 1NF before checking 3NF."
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

            for determinant, dependent in violations:
                st.write(f"{determinant} → {dependent}")

            st.info(
                "The determinant is not a superkey and "
                "the dependent attribute is not prime."
            )

        else:

            st.success(
                "3NF Check Passed: All dependencies satisfy 3NF."
            )

else:

    st.info("Enter a valid schema to perform 3NF analysis.")


# ==================================================
# 7. BCNF
# ==================================================

st.header("7. Boyce-Codd Normal Form (BCNF) Analysis")

if attributes and candidate_keys:

    if atomic_values != "Yes":

        st.warning(
            "Please confirm 1NF before checking BCNF."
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

    st.info("Enter a valid schema to perform BCNF analysis.")


# ==================================================
# 8. AUTOMATIC DATABASE DECOMPOSITION
# ==================================================

st.header("8. Automatic Database Decomposition")

decomposed_relations = []

if attributes and candidate_keys:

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
        "The decomposition uses the standard 3NF synthesis "
        "approach based on a minimal cover. Formal guarantees "
        "depend on the correctness of the supplied dependencies."
    )

else:

    st.info(
        "Enter a valid schema to generate decomposed tables."
    )


# ==================================================
# 9. POSTGRESQL SQL GENERATION
# ==================================================

st.header("9. PostgreSQL SQL Generation")

if decomposed_relations:

    sql_statements = generate_postgresql_sql(
        decomposed_relations,
        functional_dependencies
    )

    st.subheader("Generated PostgreSQL SQL")

    for label, sql in sql_statements:

        st.write(f"### {label}")
        st.code(sql, language="sql")

    st.caption(
        "SQL is generated for review. It is not executed "
        "against a live PostgreSQL database. Foreign keys "
        "are inferred from included primary-key attributes."
    )

else:

    st.info(
        "Valid decomposed tables are required to generate SQL."
    )
