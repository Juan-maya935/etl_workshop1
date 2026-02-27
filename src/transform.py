from __future__ import annotations
import pandas as pd

def _make_dim(df: pd.DataFrame, col: str, id_name: str, value_name: str) -> pd.DataFrame:
    dim = (
        df[[col]]
        .drop_duplicates()
        .dropna()
        .sort_values(col)
        .reset_index(drop=True)
        .rename(columns={col: value_name})
    )
    dim[id_name] = range(1, len(dim) + 1)
    return dim[[id_name, value_name]]

def transform(df: pd.DataFrame) -> dict[str, pd.DataFrame]:
    """
    Transform:
    - Validate/convert types
    - Apply HIRED rule
    - Create dimensions + surrogate keys
    - Build fact table (grain: 1 row per candidate application)
    """
    df = df.copy()

    # --- Type validation / conversions ---
    # Date
    df["Application Date"] = pd.to_datetime(df["Application Date"], errors="coerce").dt.date
    if df["Application Date"].isna().any():
        bad = df[df["Application Date"].isna()].head(5)
        raise ValueError(f"Invalid Application Date values detected. Sample:\n{bad}")

    # Numeric fields
    for col in ["YOE", "Code Challenge Score", "Technical Interview Score"]:
        df[col] = pd.to_numeric(df[col], errors="coerce")
        if df[col].isna().any():
            bad = df[df[col].isna()].head(5)
            raise ValueError(f"Invalid numeric values in '{col}'. Sample:\n{bad}")
        df[col] = df[col].astype(int)

    # --- Business rule: HIRED ---
    df["hired"] = (df["Code Challenge Score"] >= 7) & (df["Technical Interview Score"] >= 7)

    # --- Dimensions (surrogate keys) ---
    dim_candidate = (
        df[["Email", "First Name", "Last Name"]]
        .drop_duplicates(subset=["Email"])
        .sort_values("Email")
        .reset_index(drop=True)
    )
    dim_candidate["candidate_id"] = range(1, len(dim_candidate) + 1)
    dim_candidate = dim_candidate[["candidate_id", "Email", "First Name", "Last Name"]].rename(
        columns={"Email": "email", "First Name": "first_name", "Last Name": "last_name"}
    )

    dim_date = (
        df[["Application Date"]]
        .drop_duplicates()
        .sort_values("Application Date")
        .reset_index(drop=True)
        .rename(columns={"Application Date": "full_date"})
    )
    dim_date["date_id"] = range(1, len(dim_date) + 1)
    dim_date["year"] = pd.to_datetime(dim_date["full_date"]).dt.year
    dim_date["month"] = pd.to_datetime(dim_date["full_date"]).dt.month
    dim_date["day"] = pd.to_datetime(dim_date["full_date"]).dt.day
    dim_date = dim_date[["date_id", "full_date", "year", "month", "day"]]

    dim_country = _make_dim(df, "Country", "country_id", "country")
    dim_seniority = _make_dim(df, "Seniority", "seniority_id", "seniority")
    dim_technology = _make_dim(df, "Technology", "technology_id", "technology")

    # --- Fact table ---
    fact = df.merge(dim_candidate, left_on="Email", right_on="email", how="left")
    fact = fact.merge(dim_date, left_on="Application Date", right_on="full_date", how="left")
    fact = fact.merge(dim_country, left_on="Country", right_on="country", how="left")
    fact = fact.merge(dim_seniority, left_on="Seniority", right_on="seniority", how="left")
    fact = fact.merge(dim_technology, left_on="Technology", right_on="technology", how="left")

    # Referential integrity checks (no null ids)
    id_cols = ["candidate_id", "date_id", "country_id", "seniority_id", "technology_id"]
    if fact[id_cols].isna().any().any():
        bad = fact[fact[id_cols].isna().any(axis=1)].head(10)
        raise ValueError(f"Referential integrity failed. Sample rows:\n{bad}")

    fact = fact.reset_index(drop=True)
    fact["application_id"] = range(1, len(fact) + 1)

    fact_applications = fact[
        [
            "application_id",
            "candidate_id",
            "date_id",
            "country_id",
            "seniority_id",
            "technology_id",
            "YOE",
            "Code Challenge Score",
            "Technical Interview Score",
            "hired",
        ]
    ].rename(
        columns={
            "YOE": "yoe",
            "Code Challenge Score": "code_challenge_score",
            "Technical Interview Score": "technical_interview_score",
        }
    )

    return {
        "dim_candidate": dim_candidate,
        "dim_date": dim_date,
        "dim_country": dim_country,
        "dim_seniority": dim_seniority,
        "dim_technology": dim_technology,
        "fact_applications": fact_applications,
    }