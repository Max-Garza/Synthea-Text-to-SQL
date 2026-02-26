import google.generativeai as genai
import json
from pathlib import Path
import duckdb
import streamlit as st

base_dir = Path(__file__).resolve().parent
doc_path = base_dir / "data_documentation.json"
duckdb_path = base_dir / "data.duckdb"

with open(doc_path, "r") as f:
    documentation = json.load(f)

@st.cache_resource
def get_duckdb_connection():
    return duckdb.connect(str(duckdb_path), read_only=True)

genai.configure(api_key="")
model = genai.GenerativeModel('gemini-2.5-flash')

def get_relevant_tables(input):
    table_summaries = {
        name: info["table_description"]
        for name, info in documentation.items()
    }

    router_template = f"""
    Based on the user's question, identify which tables from the list below are necessary to write a SQL query.
    Return only a comma-separated list of table names.

    Available Tables:
    {json.dumps(table_summaries)}

    Question:
    {input}

    Relevant Tables:"""

    response = model.generate_content(router_template)

    return [t.strip() for t in response.text.split(",")]

def retrieve_sql(input):
    relevant_tables = get_relevant_tables(input)
    filtered_schema = {name: documentation[name] for name in relevant_tables if name in documentation}

    template = f"""
    You are a DuckDB expert. Write a read-only SELECT query.

    Schema:
    {json.dumps(filtered_schema)}

    Question:
    {input}
    
    SQL:"""

    response = model.generate_content(template)
    raw_text = response.text

    lines = raw_text.splitlines()

    indices = [i for i, line in enumerate(lines) if line.strip().startswith("```")]
    if not indices:
        return raw_text
    
    first_idx = indices[0]
    last_idx = indices[-1]

    clean_lines = [
        line for i, line in enumerate(lines)
        if first_idx < i < last_idx and not line.strip().startswith("```")
    ]

    return "\n".join(clean_lines).strip()

def interpret_result(input, df):
    data = df.to_csv(index=False)

    prompt = f"""
    The user asked:
    {input}
    
    Here is the data:
    {data}

    Provide a short summary explaining the data"""

    response = model.generate_content(prompt)
    return response.text

st.title("Synthea Data Assistant")

with st.expander("What can I ask?", expanded=True):
    st.markdown("""
    This assistant queries **synthetic** patient data. It is adept at clinical and demographic questions.
    For best results, focus on these topics:
    * **Demographics:** Age, gender, race, or geographic (city/address) distributions.
    * **Clinical History:** Common conditions, medications, or allergy prevalence.
    * **Healthcare Trends:** Encounter frequencies, immunization dates, or lab observations.
    * **Longitudinal Care:** Linking patients to their specific procedures or care plans.
    * **Specific Patient Info:** Get previous encounters, allergies, etc.
    
    *Example: "How many patients in Boston have a diagnosis of Hypertension?"*
    """)

user_prompt = st.text_input("Prompt:", placeholder="e.g. List patient Gwendolyn977 Rogahn51's allergies and previous observations'")

if user_prompt:
    with st.spinner("Running..."):
        try:
            con = get_duckdb_connection()

            generated_sql = retrieve_sql(input=user_prompt)
            returned_data = con.execute(generated_sql).df()
            if not returned_data.empty:
                explanation = interpret_result(input=user_prompt, df=returned_data)

                st.subheader("Results Summary")
                st.info(explanation)

                st.subheader("Data")
                st.dataframe(returned_data, use_container_width=True)

                with st.expander("View SQL"):
                    st.code(generated_sql, language="sql")
            
            else:
                st.warning("Query executed but no rows returned")
        
        except Exception as e:
            st.error(f"{e}")