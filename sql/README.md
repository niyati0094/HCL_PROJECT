# Oracle SQL Scripts

Run scripts in this order:

1. `01_ddl.sql` — star schema tables and constraints
2. Load the clean CSVs into staging tables using SQL*Loader or an Oracle import tool
3. `02_load.sql` — dimensions, fact deliveries, and batting innings
4. `04_views.sql` — Power BI reporting views
5. `03_queries.sql` — ad hoc KPI, ranking, and edge-case validation queries

See `05_load_staging_sqlldr_README.md` for loading instructions.
