**Goal**
Build a text-to-SQL app that runs locally. Use a realistic dataset.

**Methodology**
1. Download existing data
2. Parse existing documentation from the website
3. Build Streamlit app with simple prompting interface
4. Send user requests and documentation to an LLM
5. Retrieve and execute the SQL (DuckDB)
6. Present interpretation and raw data to the user

**Model Used**
Gemini 2.5 Flash

**Dataset Notes**
Used Synthea data.

Jason Walonoski, Mark Kramer, Joseph Nichols, Andre Quina, Chris Moesel, Dylan Hall, Carlton Duffett, Kudakwashe Dube, Thomas Gallagher, Scott McLachlan, Synthea: An approach, method, and software mechanism for generating synthetic patients and the synthetic electronic health care record, Journal of the American Medical Informatics Association, Volume 25, Issue 3, March 2018, Pages 230–238, https://doi.org/10.1093/jamia/ocx079

https://synthea.mitre.org/downloads

**Results** In Progress
Model calls operate, as do local database creation / documentation files. UI proves intuitive. Requires further testing beta testing before judging code quality.