
CREATE TABLE IF NOT EXISTS financial.profit_and_loss (
    year INTEGER NOT NULL,
    standard_metric TEXT NOT NULL,
    metric_original TEXT,
    selected_value NUMERIC,
    unit TEXT,
    selected_source TEXT,
    source_year INTEGER,
    verification_status TEXT,
    difference_type TEXT,
    PRIMARY KEY (year, standard_metric)
);

CREATE TABLE IF NOT EXISTS financial.balance_sheet (
    year INTEGER NOT NULL,
    standard_metric TEXT NOT NULL,
    metric_original TEXT,
    selected_value NUMERIC,
    unit TEXT,
    metric_category TEXT,
    comparability_status TEXT,
    comparability_note TEXT,
    selected_source TEXT,
    source_year INTEGER,
    verification_status TEXT,
    reason TEXT,
    reason_detail TEXT,
    evidence_source TEXT,
    evidence_url TEXT,
    PRIMARY KEY (year, standard_metric)
);

CREATE TABLE IF NOT EXISTS financial.cash_flow (
    year INTEGER NOT NULL,
    standard_metric TEXT NOT NULL,
    metric_original TEXT,
    selected_value NUMERIC,
    unit TEXT,
    metric_category TEXT,
    comparability_status TEXT,
    comparability_note TEXT,
    selected_source TEXT,
    source_year INTEGER,
    verification_status TEXT,
    original_value NUMERIC,
    revised_value NUMERIC,
    difference NUMERIC,
    reason TEXT,
    reason_detail TEXT,
    evidence_source TEXT,
    evidence_url TEXT,
    PRIMARY KEY (year, standard_metric)
);
