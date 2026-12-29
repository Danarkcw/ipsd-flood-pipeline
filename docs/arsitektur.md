\# Diagram Arsitektur



```mermaid

flowchart LR

&#x20; A\[Geoportal BNPB] -->|HTTPS GeoJSON per hari| B\[Ingestion di Colab<br>konversi ke UTC]

&#x20; B --> C\[PySpark<br>quality gate dan enrichment]

&#x20; C -->|Session Pooler IPv4<br>UPSERT| D\[(Supabase)]

&#x20; D --> E\[Dashboard Streamlit]

&#x20; S\[Secrets: kredensial database] -.-> C

&#x20; S -.-> E

```

