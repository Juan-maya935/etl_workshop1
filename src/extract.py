import pandas as pd

REQUIRED_COLUMNS = [
    "First Name",
    "Last Name",
    "Email",
    "Application Date",
    "Country",
    "YOE",
    "Seniority",
    "Technology",
    "Code Challenge Score",
    "Technical Interview Score",
]

def extract_csv(csv_path: str) -> pd.DataFrame:
    """
    Extract: Load CSV and validate basic structure.
    The file is ';' separated.
    """
    df = pd.read_csv(csv_path, sep=";")

    # Validate required columns exist
    missing = [c for c in REQUIRED_COLUMNS if c not in df.columns]
    if missing:
        raise ValueError(f"Missing required columns in CSV: {missing}")

    # Basic cleanup
    df = df.copy()
    df["Email"] = df["Email"].astype(str).str.strip().str.lower()

    return df