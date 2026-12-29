# Interactive Database Normalization Analyzer

A Python-based interactive web application that analyzes relational database schemas and helps users understand database normalization.

## Project Overview

The Interactive Database Normalization Analyzer allows users to enter a database schema and its functional dependencies. It automatically analyzes candidate keys, checks normalization forms, proposes decomposed tables, and generates PostgreSQL SQL statements.

## Features

- **Database Schema Input:** Enter relation names and attributes.
- **Functional Dependency Analysis:** Enter and validate functional dependencies.
- **Candidate Key Analysis:** Automatically identify candidate keys and select a primary key.
- **1NF Analysis:** Check whether attribute values are atomic.
- **2NF Analysis:** Identify partial dependencies.
- **3NF Analysis:** Identify violations of Third Normal Form.
- **BCNF Analysis:** Identify non-superkey determinants.
- **Automatic Decomposition:** Generate proposed normalized relations using a 3NF synthesis approach.
- **PostgreSQL SQL Generation:** Generate CREATE TABLE and FOREIGN KEY statements.

## Technologies Used

- Python
- Streamlit
- PostgreSQL (SQL generation)
- Git and GitHub

## Installation

1. Clone the repository:

   ```bash
   git clone https://github.com/laharim6973-sy/interactive-database-normalization-analyzer.git
   ```

2. Navigate to the project directory:

   ```bash
   cd interactive-database-normalization-analyzer
   ```

3. Create a virtual environment:

   ```bash
   python -m venv .venv
   ```

4. Activate the virtual environment:

   **Git Bash:**
   ```bash
   source .venv/Scripts/activate
   ```

5. Install the required packages:

   ```bash
   pip install -r requirements.txt
   ```

## Run the Application

Execute:

```bash
streamlit run app.py
```

The application will open in your browser.

## How to Use

1. Enter the relation name.
2. Enter the attributes separated by commas.
3. Enter functional dependencies using the format `A -> B`.
4. Review the calculated candidate keys and select a primary key.
5. Confirm whether attribute values are atomic.
6. Review the 2NF, 3NF and BCNF analysis.
7. View the proposed decomposed tables.
8. Review the generated PostgreSQL SQL statements.

## Project Limitations

- First Normal Form is confirmed through user input; the application does not inspect actual table records.
- SQL statements are generated for review and are not executed against a live PostgreSQL database.
- Foreign-key relationships are inferred from the generated relations and should be reviewed before use.
- The analysis depends on the correctness and completeness of the functional dependencies supplied by the user.

## Author

Developed as an academic mini project.
