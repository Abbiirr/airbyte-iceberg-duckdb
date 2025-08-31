-- Demo tables (match your include list)
CREATE TABLE IF NOT EXISTS public.customer(
  id BIGSERIAL PRIMARY KEY,
  full_name TEXT,
  email TEXT UNIQUE,
  created_at TIMESTAMPTZ DEFAULT now()
);

CREATE TABLE IF NOT EXISTS public.account(
  id BIGSERIAL PRIMARY KEY,
  customer_id BIGINT REFERENCES public.customer(id),
  balance NUMERIC(18,2) DEFAULT 0,
  status TEXT,
  updated_at TIMESTAMPTZ DEFAULT now()
);

CREATE TABLE IF NOT EXISTS public.kyc_submission(
  id BIGSERIAL PRIMARY KEY,
  customer_id BIGINT REFERENCES public.customer(id),
  document_id TEXT,
  submitted_at TIMESTAMPTZ DEFAULT now()
);

CREATE TABLE IF NOT EXISTS public.loan_application(
  id BIGSERIAL PRIMARY KEY,
  customer_id BIGINT REFERENCES public.customer(id),
  amount NUMERIC(18,2),
  state TEXT,
  applied_at TIMESTAMPTZ DEFAULT now()
);

SELECT pg_create_logical_replication_slot('airbyte_slot', 'pgoutput');

ALTER TABLE customer REPLICA IDENTITY DEFAULT;
ALTER TABLE account REPLICA IDENTITY DEFAULT;
ALTER TABLE kyc_submission REPLICA IDENTITY DEFAULT;
ALTER TABLE loan_application REPLICA IDENTITY DEFAULT;

CREATE PUBLICATION airbyte_publication FOR TABLE customer, account, kyc_submission, loan_application;

-- Insert into customer table
INSERT INTO public.customer (full_name, email, created_at) VALUES
  ('Alice Johnson', 'alice.johnson@example.com', DEFAULT),
  ('Bob Smith', 'bob.smith@example.com', DEFAULT)
RETURNING id, full_name;

-- Insert into account table for existing customers (use REAL customer IDs)
INSERT INTO public.account (customer_id, balance, status, updated_at) VALUES
  (1, 1500.00, 'active', DEFAULT),
  (2, 0.00, 'pending', DEFAULT)
RETURNING id, balance, status;

-- Insert multiple KYC submissions
INSERT INTO public.kyc_submission (customer_id, document_id, submitted_at) VALUES
  (1, 'doc_ABC123', DEFAULT),
  (2, 'doc_XYZ789', DEFAULT);

-- Insert multiple loan applications
INSERT INTO public.loan_application (customer_id, amount, state, applied_at) VALUES
  (1, 10000.00, 'submitted', DEFAULT),
  (2, 5000.00, 'approved', DEFAULT);


