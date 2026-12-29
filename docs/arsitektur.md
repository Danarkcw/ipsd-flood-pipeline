# Diagram Arsitektur

```mermaid
flowchart TD
bnpb["Geoportal BNPB"]
ingest["Ingestion di Colab: jendela UTC, request per hari"]
csv["banjir_raw_utc.csv"]
spark["PySpark: quality gate, enrichment, agregasi"]
secrets["Secrets: kredensial database"]

subgraph db["Supabase (PostgreSQL)"]
  events[("flood_events")]
  summary[("flood_summary_province<br/>flood_summary_impact")]
  quarantine[("flood_quarantine")]
  audit[("flood_pipeline_audit")]
end

dash["Dashboard Streamlit Cloud"]

bnpb -->|HTTPS, startDate dan endDate| ingest
ingest --> csv
csv --> spark
spark -->|UPSERT via Session Pooler IPv4| events
spark --> summary
spark --> quarantine
spark --> audit
events -->|SELECT via Session Pooler, cache 10 menit| dash
secrets -.-> spark
secrets -.-> dash
```
