-- Dimension tables for insurance claims analytics warehouse.

CREATE TABLE IF NOT EXISTS dim_date (
    date_id INT NOT NULL,
    full_date DATE NOT NULL,
    year INT NOT NULL,
    quarter INT NOT NULL,
    month INT NOT NULL,
    day_of_month INT NOT NULL,
    day_name VARCHAR(20) NOT NULL,
    PRIMARY KEY (date_id)
);

CREATE TABLE IF NOT EXISTS dim_policyholder (
    policyholder_id VARCHAR(100) NOT NULL,
    policyholder_name VARCHAR(255),
    policyholder_segment VARCHAR(100),
    state_code VARCHAR(10),
    effective_start_date DATE,
    effective_end_date DATE,
    is_current BOOLEAN,
    PRIMARY KEY (policyholder_id)
);

CREATE TABLE IF NOT EXISTS dim_provider (
    provider_id VARCHAR(100) NOT NULL,
    provider_name VARCHAR(255),
    provider_type VARCHAR(100),
    specialty VARCHAR(100),
    state_code VARCHAR(10),
    PRIMARY KEY (provider_id)
);

CREATE TABLE IF NOT EXISTS dim_policy (
    policy_id VARCHAR(100) NOT NULL,
    policy_type VARCHAR(100),
    policy_status VARCHAR(50),
    coverage_start_date DATE,
    coverage_end_date DATE,
    PRIMARY KEY (policy_id)
);
