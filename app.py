import streamlit as st
import json

from lineage import extract_columns_with_tables

st.set_page_config(
    page_title="SQL Lineage Extractor",
    layout="wide"
)

st.title("SQL Column Lineage Extractor")
st.write(
    "Enter SQL below to extract column-to-table lineage."
)

# Example SQL
default_sql = """SELECT sub.*
FROM (
    SELECT a FROM table1
    UNION
    SELECT b FROM table2
) sub
"""

sql = st.text_area(
    "SQL Query",
    value=default_sql,
    height=300,
    placeholder="Paste your SQL query here..."
)

if st.button("Extract Lineage", type="primary"):

    if not sql.strip():
        st.warning("Please enter a SQL query.")
    else:
        try:
            with st.spinner("Extracting lineage..."):
                results = extract_columns_with_tables(sql)

            st.success("Lineage extraction completed!")

            st.subheader("Results")

            if isinstance(results, (dict, list)):
                st.json(results)
            else:
                st.code(str(results), language="text")

        except Exception as e:
            st.error("Failed to extract lineage.")
            st.exception(e)
