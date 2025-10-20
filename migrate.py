import pandas as pd
import numpy as np
import pathlib as P
import csv
import io
import logging

# Setup paths  
ROOT = P.Path(".")
RAW = ROOT / "data" / "raw"
CLEAN = ROOT / "data" / "clean"
CLEAN.mkdir(parents=True, exist_ok=True)

# Setup logging
logging.basicConfig(level=logging.INFO, format='%(levelname)s: %(message)s')
logger = logging.getLogger(__name__)

def load_csv(file_path):
    """Load CSV with encoding handling"""
    logger.info(f"Loading: {file_path}")
    
    with open(file_path, 'rb') as f:
        content = f.read()
    
    # Handle BOM and decode
    if content.startswith(b'\xff\xfe'):
        content = content[2:]
        text = content.decode('utf-16le', errors='ignore')
    else:
        text = content.decode('latin-1', errors='ignore')
    
    text = text.replace('\x00', '')
    lines = [line.strip() for line in text.split('\n') if line.strip()]
    data = []
    
    for line in lines:
        try:
            reader = csv.reader(io.StringIO(line))
            row = next(reader)
            data.append(row)
        except:
            continue
    
    df = pd.DataFrame(data[1:], columns=data[0]) if len(data) > 1 else pd.DataFrame()
    logger.info(f"Loaded {len(df)} rows, {len(df.columns)} columns")
    return df

def clean_data(df):
    """Clean and transform data"""
    # Clean column names
    df.columns = df.columns.str.strip().str.replace(r'[^\w\s]', '', regex=True)
    
    # Convert currency columns
    for col in df.columns:
        if df[col].dtype == 'object':
            sample = df[col].dropna().astype(str).head(5)
            if any('$' in str(val) for val in sample):
                logger.info(f"Converting currency: {col}")
                df[col] = pd.to_numeric(df[col].str.replace(r'[$,()]', '', regex=True), errors='coerce')
            elif any('%' in str(val) for val in sample):
                logger.info(f"Converting percentage: {col}")
                df[col] = pd.to_numeric(df[col].str.replace('%', ''), errors='coerce') / 100
    
    # Convert dates
    for col in df.columns:
        if 'date' in col.lower() or 'day' in col.lower():
            logger.info(f"Converting dates: {col}")
            df[col] = pd.to_datetime(df[col], errors='coerce')
    
    return df

def migrate(source_file="slot-data.csv", output_file="clean_data.csv"):
    """Main ETL pipeline"""
    logger.info("=== Starting ETL Process ===")
    
    source_path = RAW / source_file
    if not source_path.exists():
        logger.error(f"Source file not found: {source_path}")
        return
    
    # Extract & Transform
    raw_data = load_csv(str(source_path))
    cleaned_data = clean_data(raw_data)
    
    # Load
    output_path = CLEAN / output_file
    cleaned_data.to_csv(output_path, index=False)
    logger.info(f"Saved: {output_path}")
    
    logger.info("=== ETL Complete ===")
    logger.info(f"Input: {len(raw_data)} rows")
    logger.info(f"Output: {len(cleaned_data)} rows")
    
    return cleaned_data

if __name__ == "__main__":
    import sys
    source_file = sys.argv[1] if len(sys.argv) > 1 else "slot-data.csv"
    output_file = sys.argv[2] if len(sys.argv) > 2 else "clean_data.csv" 
    migrate(source_file, output_file)
