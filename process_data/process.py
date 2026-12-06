from pathlib import Path
import pandas as pd


FILE_PATH = Path(r"d:\AIO_CONQUER-\VN30_data\VNM.csv")


def process_file(FILE_PATH):
    
    df = pd.read_csv(FILE_PATH)

    #Chuyển cột "Date" từ dạng chữ sang dạng Ngày tháng 
    df["Date"] = pd.to_datetime(df["Date"])

    # Sắp xếp bảng từ ngày cũ nhất đến ngày mới nhất
    df = df.sort_values("Date")

    #  Đánh lại số thứ tự dòng (0, 1, 2...) cho ngay ngắn và vứt số cũ 
    df = df.reset_index(drop=True)

    #  Tạo điều kiện lọc (chỉ chọn những ngày có khối lượng giao dịch khác 0)
    co_giao_dich = df["Volume"] != 0

    # Áp dụng điều kiện trên để lọc bảng, rồi nhân bản ra bảng mới độc lập
    df = df[co_giao_dich]
    df = df.copy()


    # Xóa cột "Close" 
    df = df.drop(columns=["Close"])

    # Tạo cột "Return" bằng cách tính phần trăm thay đổi của cột "Adj Close"
    df["Return"] = df["Adj Close"].pct_change()

    # Xóa các dòng bị trống ở cột "Return" (dòng đầu tiên do chưa có ngày trước đó)
    df = df.dropna(subset=["Return"])

    # -7.01% < Return < 7.01% 
    dieu_kien = (df["Return"] > -0.0701) & (df["Return"] < 0.0701)

    #ngoài khoảng biến thành NaN (không xóa dòng)
    df["Return"] = df["Return"].where(dieu_kien)

    # Tìm ngưỡng phân vị 1% và 99% 
    # lower = df["Return"].quantile(0.01)
    #upper = df["Return"].quantile(0.99)
    # Winsorize hai đuôi
    #df["Return"] = df["Return"].clip(lower=lower, upper=upper)
    
    return df #xử lý điều kiện -7.01% < Return < 7.01%, việc đổi sàn??

def calculate_return_metrics(df):
    # arithmetic mean và SD 

    # Lấy cột Return và xóa các dòng bị trống (NaN)
    valid_returns = df["Return"].dropna()

    # Đếm số phiên giao dịch hợp lệ
    n = len(valid_returns)

    # Nếu không có dữ liệu thì dừng sớm để tránh lỗi chia cho 0
    if n == 0:
        return {
            "average_return": float("nan"),
            "standard_deviation": float("nan"),
        }

    # arithmetic mean các mức Return
    average_return_day = valid_returns.mean()
    average_return = average_return_day * 252  # annualized return assuming 252 trading days

    # Độ lệch chuẩn mẫu (chia cho n - 1)
    standard_deviation_day = valid_returns.std(ddof=1)
    standard_deviation = standard_deviation_day * (252 ** 0.5)  # annualized standard deviation

    return {
        "average_return": average_return,
        "standard_deviation": standard_deviation,
    }

def calculate_Sharpe_ratio(average_return, standard_deviation, rf):
    # Sharpe ratio = (Average return - Rf) / Standard deviation
    if standard_deviation == 0 or pd.isna(standard_deviation):
        return float("nan")

    return (average_return - rf) / standard_deviation


df = pd.read_csv("index_raw/VN30_INDEX_investing_raw.csv")


df["Ngày"] = pd.to_datetime(df["Ngày"], format="mixed", dayfirst=True)
df = df.sort_values("Ngày", ascending=True)

df["Ngày"] = df["Ngày"].dt.strftime("%d/%m/%Y")
df.to_csv("index_raw/VN30_INDEX_investing_raw.csv", index=False)


def calculate_index_metrics(file_path=r"d:\AIO_CONQUER-\index_raw\VN30_INDEX_investing_raw.csv"):
    index_df = pd.read_csv(file_path)
    # Lấy riêng cột "% Thay đổi" 
    raw_column = index_df["% Thay đổi"]
    # Ép toàn bộ cột sang dạng chữ (string) để dùng được các hàm xử lý văn bản
    text_column = raw_column.astype(str)

    # Làm sạch chuỗi ký tự
    # - Xóa dấu "%" (ví dụ: "1,25%" -> "1,25")
    no_percent = text_column.str.replace("%", "", regex=False)
    # - Đổi dấu phẩy thành dấu chấm  (ví dụ: "1,25" -> "1.25")
    dot_decimal = no_percent.str.replace(",", ".", regex=False)
    # - Xóa khoảng trắng thừa ở đầu/cuối nếu có (ví dụ: " 1.25 " -> "1.25")
    clean_text = dot_decimal.str.strip()

    # Bước 5: Chuyển từ dạng chữ sang dạng số thực (float)
    # errors="coerce": nếu gặp ô bị lỗi/chữ rác (như "N/A", "-") thì ép thành NaN thay vì báo lỗi dừng code
    numeric_percent = pd.to_numeric(clean_text, errors="coerce")

    daily_returns = numeric_percent / 100

    # Xóa bỏ tất cả các dòng bị trống hoặc lỗi (NaN)
    valid_returns = daily_returns.dropna()

    # Tính toán các chỉ số thống kê
    mean_return_day = valid_returns.mean()           # Trung bình cộng lợi suất ngày
    std_return_day = valid_returns.std(ddof=1)       # Độ lệch chuẩn mẫu (chia cho n - 1)
    total_days = len(valid_returns)              # Tổng số phiên giao dịch hợp lệ

    return {
        "average_mean": mean_return_day * 252,  # annualized return assuming 252 trading days
        "standard_deviation": std_return_day * (252 ** 0.5),  # annualized standard deviation
        "count": total_days,
    }

def calculate_M2(Sharpe_ratio, index_standard_deviation, rf):
    # M² = Sharpe ratio của VNM × độ lệch chuẩn của VN30 + Rf
    return (Sharpe_ratio * index_standard_deviation) + rf

def calculate_M2_alpha(calculate_M2, index_average_mean):
    # M² alpha = M2 - Rm
    return (calculate_M2 - index_average_mean) 



if __name__ == "__main__":
    index_metrics = calculate_index_metrics("index_raw/VN30_INDEX_investing_raw.csv")
    print(f"Index average mean: {index_metrics['average_mean']:.2%}")
    print(f"Index standard deviation: {index_metrics['standard_deviation']:.2%}")

    processed_df = process_file(FILE_PATH)

    metrics = calculate_return_metrics(processed_df)
    print(f"Average return: {metrics['average_return']:.2%}")
    print(f"Standard deviation: {metrics['standard_deviation']:.2%}")

    rf = float(input("Nhập Rf (dạng thập phân, ví dụ 0.05 cho 5%): "))
    Sharpe_ratio = calculate_Sharpe_ratio(
        metrics["average_return"],
        metrics["standard_deviation"],
        rf,
    )
    print(f"Sharpe ratio: {Sharpe_ratio:.4f}")

    M2 = calculate_M2(
        Sharpe_ratio,
        index_metrics["standard_deviation"],
        rf,
    )
    print(f"M²: {M2:.2%}")

    M2_alpha = calculate_M2_alpha(
        M2,
        index_metrics["average_mean"],
    )
    print(f"M² alpha: {M2_alpha:.2%}")

    output_path = FILE_PATH.parent / f"processed_{FILE_PATH.name}"
    processed_df.to_csv(output_path, index=False)

    print(f"Đã lưu tại: {output_path}")