
CREATE TABLE IF NOT EXISTS metadata.pl_data_dictionary (
    original_metric TEXT,
    standard_metric TEXT PRIMARY KEY,
    unit TEXT
);

CREATE TABLE IF NOT EXISTS metadata.bs_data_dictionary (
    metric_original TEXT,
    standard_metric TEXT PRIMARY KEY,
    unit TEXT,
    metric_category TEXT,
    first_year INTEGER,
    last_year INTEGER,
    years_available TEXT,
    mapping_review_status TEXT,
    comparability_status TEXT,
    comparability_note TEXT
);

CREATE TABLE IF NOT EXISTS metadata.cf_data_dictionary (
    metric_original TEXT,
    standard_metric TEXT PRIMARY KEY,
    unit TEXT,
    metric_category TEXT,
    metric_definition TEXT,
    first_year INTEGER,
    last_year INTEGER,
    years_available TEXT,
    comparability_status TEXT,
    comparability_note TEXT
);

CREATE TABLE IF NOT EXISTS audit.bs_financial_validation_results (
    audit_id BIGINT GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    year INTEGER,
    validation_check TEXT,
    difference_eur_million NUMERIC,
    validation_passed BOOLEAN
);

CREATE TABLE IF NOT EXISTS audit.bs_fy2022_adjustment_audit (
    audit_id BIGINT GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    metric TEXT,
    original_value NUMERIC,
    revised_value NUMERIC,
    difference NUMERIC,
    absolute_difference NUMERIC,
    reason TEXT,
    verification_status TEXT,
    evidence_source TEXT,
    evidence_url TEXT
);

CREATE TABLE IF NOT EXISTS audit.bs_source_reconciliation_2020_2025 (
    audit_id BIGINT GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    year INTEGER,
    metric TEXT,
    original_value NUMERIC,
    revised_value NUMERIC,
    difference NUMERIC,
    absolute_difference NUMERIC,
    original_source TEXT,
    revised_source TEXT,
    verification_status TEXT,
    reason TEXT,
    evidence_source TEXT,
    evidence_url TEXT,
    reason_detail TEXT
);

CREATE TABLE IF NOT EXISTS audit.cf_financial_validation_results (
    audit_id BIGINT GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    year INTEGER,
    validation_check TEXT,
    difference_eur_million NUMERIC,
    tolerance_eur_million NUMERIC,
    validation_passed BOOLEAN
);

CREATE TABLE IF NOT EXISTS audit.cf_source_reconciliation_2020_2025 (
    audit_id BIGINT GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    year INTEGER,
    metric TEXT,
    original_value NUMERIC,
    revised_value NUMERIC,
    difference NUMERIC,
    absolute_difference NUMERIC,
    original_source TEXT,
    revised_source TEXT,
    verification_status TEXT,
    reason TEXT,
    reason_detail TEXT,
    evidence_source TEXT,
    evidence_url TEXT
);

CREATE TABLE IF NOT EXISTS audit.cross_statement_validation_2020_2025 (
    audit_id BIGINT GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    year INTEGER,
    check_name TEXT,
    left_statement TEXT,
    left_metric TEXT,
    right_statement TEXT,
    right_metric TEXT,
    left_value NUMERIC,
    right_value NUMERIC,
    adjusted_right_value NUMERIC,
    difference_eur_million NUMERIC,
    tolerance_eur_million NUMERIC,
    comparison_status TEXT,
    validation_passed BOOLEAN,
    reason TEXT,
    reason_detail TEXT,
    left_source TEXT,
    right_source TEXT
);

CREATE TABLE IF NOT EXISTS audit.financial_validation_results (
    audit_id BIGINT GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    year INTEGER,
    "EBIT_RECONCILIATION" NUMERIC,
    "EBT_RECONCILIATION" NUMERIC,
    "NET_PROFIT_RECONCILIATION" NUMERIC
);

CREATE TABLE IF NOT EXISTS audit.pl_metric_naming_audit (
    audit_id BIGINT GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    year INTEGER,
    metric_original TEXT,
    metric_standard TEXT,
    value NUMERIC,
    source_file TEXT,
    reason TEXT
);

CREATE TABLE IF NOT EXISTS audit.pl_source_reconciliation (
    audit_id BIGINT GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    year INTEGER,
    metric TEXT,
    original_value NUMERIC,
    later_value NUMERIC,
    original_source TEXT,
    later_source TEXT,
    difference NUMERIC,
    absolute_difference NUMERIC,
    difference_type TEXT,
    reason TEXT,
    evidence_source TEXT,
    verification_status TEXT
);
