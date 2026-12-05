from pathlib import Path
import pandas as pd


FILE_PATH = Path(r"d:\AIO_CONQUER-\VNM.csv")


def process_file(file_path):
    
    df = pd.read_csv(file_path)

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
    average_return = valid_returns.mean()

    # Độ lệch chuẩn mẫu (chia cho n - 1)
    standard_deviation = valid_returns.std(ddof=1)

    return {
        "average_return": average_return,
        "standard_deviation": standard_deviation,
    }

def calculate_Sharpe_ratio(average_return, standard_deviation, rf):
    # Sharpe ratio = (Average return - Rf) / Standard deviation
    if standard_deviation == 0 or pd.isna(standard_deviation):
        return float("nan")

    return (average_return - rf) / standard_deviation



if __name__ == "__main__":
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

    output_path = FILE_PATH.parent / f"processed_{FILE_PATH.name}"
    processed_df.to_csv(output_path, index=False)

    print(f"Đã lưu tại: {output_path}")