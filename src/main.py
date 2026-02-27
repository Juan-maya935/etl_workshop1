from extract import extract_csv
from transform import transform
from load import load_to_bigquery

PROJECT_ID = "clear-variety-444420-e7"
DATASET_ID = "ETL_workshop_1"
CSV_PATH = "data/raw/candidates.csv"  # ruta relativa desde la raíz del proyecto

def main():
    df = extract_csv(CSV_PATH)
    tables = transform(df)
    load_to_bigquery(tables, project_id=PROJECT_ID, dataset_id=DATASET_ID)
    print("ETL completed successfully.")

if __name__ == "__main__":
    main()