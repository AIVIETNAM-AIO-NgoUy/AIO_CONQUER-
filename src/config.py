from pathlib import Path


# Thư mục gốc của dự án: thư mục cha của src
PROJECT_FOLDER = Path(__file__).resolve().parents[1]

# Thư mục chứa dữ liệu
DATA_FOLDER = PROJECT_FOLDER / "data"
PROCESSED_DATA_FOLDER = DATA_FOLDER / "processed"
RAW_DATA_FOLDER = DATA_FOLDER / "raw"

# Đường dẫn các file dữ liệu
VNM_RAW_PATH = RAW_DATA_FOLDER / "VNM.csv"
VNM_PROCESSED_PATH = PROCESSED_DATA_FOLDER / "processed_VNM.csv"
VN30_RAW_PATH = RAW_DATA_FOLDER / "VN30.csv"
VN30_PROCESSED_PATH = PROCESSED_DATA_FOLDER / "processed_VN30.csv"
