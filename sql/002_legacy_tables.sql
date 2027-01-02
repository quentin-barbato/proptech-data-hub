CREATE TABLE IF NOT EXISTS legacy_rental.owners (
    owner_id text PRIMARY KEY CHECK (owner_id <> ''),
    first_name text NOT NULL,
    last_name text NOT NULL,
    email text,
    phone text,
    address text,
    billing_city text,
    postal_code text,
    email_verified_at timestamptz,
    phone_verified_at timestamptz,
    updated_at timestamptz NOT NULL
);

CREATE TABLE IF NOT EXISTS legacy_transaction.owners (
    contact_id text PRIMARY KEY CHECK (contact_id <> ''),
    full_name text NOT NULL,
    email_address text,
    mobile_number text,
    address text,
    city text,
    zip_code text,
    contact_preference text,
    email_verified_at timestamptz,
    phone_verified_at timestamptz,
    modified_at timestamptz NOT NULL
);
