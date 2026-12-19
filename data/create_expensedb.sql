-- Part D step 1, as one script: CREATE DATABASE expensedb, \c expensedb, \i schema.sql.
-- Run it with create_database.ps1 (it asks for the postgres password). Safe to run more than once.
\set ON_ERROR_STOP on

-- The database belongs to fde_user (the app's login), so the app owns the table.
SELECT 'CREATE DATABASE expensedb OWNER fde_user'
WHERE NOT EXISTS (SELECT 1 FROM pg_database WHERE datname = 'expensedb') \gexec

\connect expensedb
SET ROLE fde_user;

-- Run schema.sql only if the table is not there yet.
SELECT to_regclass('public.expenses') IS NULL AS needs_table \gset
\if :needs_table
    \ir schema.sql
\endif

RESET ROLE;
SELECT current_database() AS database, to_regclass('public.expenses') AS table_created;
