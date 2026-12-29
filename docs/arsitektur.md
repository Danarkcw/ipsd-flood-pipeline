# Diagram Arsitektur

```mermaid
flowchart TD
bnpb["Geoportal BNPB"]
ingest["Ingestion di Colab: konversi ke UTC"]
spark["PySpark: quality gate dan enrichment"]
db[("Supabase")]
dash["Dashboard Streamlit"]
secrets["Secrets: kredensial database"]

bnpb -->|HTTPS GeoJSON per hari| ingest
ingest --> spark
spark -->|UPSERT via Session Pooler IPv4| db
db --> dash
secrets -.-> spark
secrets -.-> dash
```