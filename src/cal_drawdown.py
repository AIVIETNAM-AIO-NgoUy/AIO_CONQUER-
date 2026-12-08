import pandas as pd

from config import VNM_PROCESSED_PATH, VN30_RAW_PATH


# BƯỚC 1: Lấy bảng số liệu VNM_processed đã tính toán từ process.py
vnm_df = pd.read_csv(VNM_PROCESSED_PATH)
vnm_df["Date"] = pd.to_datetime(vnm_df["Date"])
vnm_df = vnm_df.sort_values("Date")

# Chỉ lấy các giá trị Adj Close hợp lệ
#vnm_df["Adj Close"] = pd.to_numeric(vnm_df["Adj Close"], errors="coerce")
prices = vnm_df["Adj Close"]


# BƯỚC 2: Lấy giá cao nhất và giá thấp nhất
highest_price = prices.max()
lowest_price = prices.min()

highest_row = vnm_df.loc[vnm_df["Adj Close"].idxmax()]
lowest_row = vnm_df.loc[vnm_df["Adj Close"].idxmin()]

highest_price_date = highest_row["Date"]
lowest_price_date = lowest_row["Date"]


#  hàm tính Drawdown
def calculate_drawdown(vnm_df):
    """
    Tính Drawdown theo công thức:
    Drawdown = (Giá trị lớn nhất - Giá trị nhỏ nhất) / Giá trị đỉnh
    """
    df = vnm_df.copy()

    peak = df["Adj Close"].max()
    lowest = df["Adj Close"].min()

    df["Peak"] = peak
    df["Drawdown"] = (peak - lowest) / peak

    maximum_drawdown = df["Drawdown"].iloc[0]

    return df, maximum_drawdown


# VN30
vn30_df = pd.read_csv(VN30_RAW_PATH)

# Chuyển Ngày sang kiểu datetime
vn30_df["Ngày"] = pd.to_datetime(vn30_df["Ngày"], format="%d/%m/%Y")

# Sắp xếp từ ngày cũ nhất đến ngày mới nhất
vn30_df = vn30_df.sort_values("Ngày", ascending=True).reset_index(drop=True)

# Chuyển riêng cột "Lần cuối" sang số để tính toán
# Ví dụ: "1,844.91" -> "1844.91"
vn30_df["Lần cuối"] = (
    vn30_df["Lần cuối"]
    .astype(str)
    .str.replace(",", "", regex=False)
)
vn30_df["Lần cuối"] = pd.to_numeric(vn30_df["Lần cuối"], errors="coerce")


# VN30: Lấy chỉ số cao nhất và thấp nhất
highest_vn30_index = vn30_df["Lần cuối"].max()
lowest_vn30_index = vn30_df["Lần cuối"].min()


# VN30: hàm tính Drawdown
def calculate_vn30_drawdown(vn30_df):
    """
    Tính Drawdown VN30 theo công thức:
    Drawdown = (Chỉ số lớn nhất - Chỉ số nhỏ nhất) / Chỉ số đỉnh
    """
    df = vn30_df.copy()

    peak = df["Lần cuối"].max()
    lowest = df["Lần cuối"].min()

    df["Peak"] = peak
    df["Drawdown"] = (peak - lowest) / peak

    maximum_drawdown = df["Drawdown"].iloc[0]

    return df, maximum_drawdown




if __name__ == "__main__":
    drawdown_table, maximum_drawdown = calculate_drawdown(vnm_df)


    print("Giá VNM cao nhất:")
    print(f"  Ngày: {highest_price_date.strftime('%Y-%m-%d')}")
    print(f"  Giá: {highest_price:,.2f}")

    print("\nGiá VNM thấp nhất:")
    print(f"  Ngày: {lowest_price_date.strftime('%Y-%m-%d')}")
    print(f"  Giá: {lowest_price:,.2f}")

    print(f"\nMaximum Drawdown VNM: {maximum_drawdown:.2%}")

    vn30_drawdown_table, vn30_maximum_drawdown = calculate_vn30_drawdown(vn30_df)

    print("\nChỉ số VN30 cao nhất:")
    print(f"  Chỉ số: {highest_vn30_index:,.2f}")

    print("\nChỉ số VN30 thấp nhất:")
    print(f"  Chỉ số: {lowest_vn30_index:,.2f}")

    print(f"\nMaximum Drawdown VN30: {vn30_maximum_drawdown:.2%}")
