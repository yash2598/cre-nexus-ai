-- Enable pgvector (semantic RAG), pg_trgm (fuzzy entity matching), and UUID support
CREATE EXTENSION IF NOT EXISTS vector;
CREATE EXTENSION IF NOT EXISTS pg_trgm;
CREATE EXTENSION IF NOT EXISTS "uuid-ossp";

-- Create strictly read-only role for LLM-generated SQL execution
DO $$
BEGIN
    IF NOT EXISTS (SELECT FROM pg_catalog.pg_roles WHERE rolname = 'cre_ro_user') THEN
        CREATE ROLE cre_ro_user WITH LOGIN PASSWORD 'cre_ro_dev_pass';
    END IF;
END
$$;

-- Hard engine-level guardrails against mutations and runaway queries
ALTER ROLE cre_ro_user SET default_transaction_read_only = on;
ALTER ROLE cre_ro_user SET statement_timeout = '5000ms';
ALTER ROLE cre_ro_user SET lock_timeout = '2000ms';

-- Least privilege: revoke public defaults; explicit table grants happen in seed script
REVOKE ALL ON SCHEMA public FROM PUBLIC;
GRANT USAGE ON SCHEMA public TO cre_ro_user;