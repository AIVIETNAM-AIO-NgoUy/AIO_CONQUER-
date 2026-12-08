# Phân tích lợi suất VNM và VN30

## 1. Mục tiêu

Dự án xử lý dữ liệu lịch sử VNM và VN30 bằng Python/pandas để:

- Sắp xếp và làm sạch dữ liệu theo thời gian.
- Tính lợi suất trung bình và độ lệch chuẩn hàng năm của VN30.
- Tính lợi suất trung bình, độ lệch chuẩn hàng năm và Sharpe ratio của VNM.
- Tính chỉ số M² và M² alpha của danh mục VNM so với benchmark VN30.
- Xuất dữ liệu VNM đã xử lý ra file CSV mới.

## 2. Cấu trúc thư mục

```text
AIO_CONQUER-/
├── index_raw/
│   └── VN30_INDEX_investing_raw.csv
├── VN30_data/
│   ├── VNM.csv
│   └── processed_VNM.csv
├── process_data/
│   ├── process.py
│   └── requirements.txt
└── README.md
```

## 3. Dữ liệu đầu vào

### 3.1 VN30 index

File gốc: `index_raw/VN30_INDEX_investing_raw.csv`

File ban đầu chứa dữ liệu VN30 dạng CSV từ Investing, trong đó thứ tự dòng là gần nhất đến xa nhất và cột `% Thay đổi` lưu lợi suất dưới dạng chuỗi có ký hiệu phần trăm. Ví dụ ban đầu: `-0.95%`, `1.09%`.

Các cột được sử dụng:

| Cột ban đầu | Kiểu ban đầu | Sau tiền xử lý | Mục đích |
|---|---|---|---|
| `Ngày` | Chuỗi | `datetime64` rồi chuỗi `dd/mm/YYYY` | Sắp xếp và chuẩn hóa thứ tự ngày |
| `% Thay đổi` | Chuỗi có ký hiệu `%` | Số thập phân, ví dụ `-0.0095` | Tính average mean và standard deviation |

Quá trình xử lý file VN30 gồm:

1. Đọc toàn bộ CSV bằng `pandas.read_csv()`.
2. Chuyển cột `Ngày` sang kiểu datetime bằng `pd.to_datetime(..., format="mixed", dayfirst=True)`. Việc này cho phép đọc cả định dạng `dd/mm/YYYY` và `YYYY-MM-DD`.
3. Sắp xếp DataFrame theo `Ngày` theo thứ tự tăng dần từ ngày cũ nhất đến ngày mới nhất.
4. Chuyển cột `Ngày` trở lại chuỗi theo định dạng `dd/mm/YYYY` rồi ghi đè file CSV gốc.
5. Làm sạch cột `% Thay đổi`:
   - Ép toàn bộ giá trị sang chuỗi.
   - Loại ký hiệu `%`.
   - Đổi dấu phẩy thập phân sang dấu chấm.
   - Loại khoảng trắng thừa ở hai đầu chuỗi.
   - Chuyển chuỗi sang số bằng `pd.to_numeric(..., errors="coerce")`.
   - Chia giá trị cho `100` để đổi từ phần trăm sang thập phân.
6. Các giá trị không thể chuyển thành số được đặt thành `NaN` và loại khỏi phép tính bằng `dropna()`.
7. Tính `average_mean` bằng `.mean()` và `standard_deviation` bằng `.std(ddof=1)` trên cột lợi suất hợp lệ.

Ví dụ chuyển đổi:

```text
-0.95%  →  -0.0095
1.09%   →   0.0109
-1.30%  →  -0.0130
```

Các cột VN30 khác như `Lần cuối`, `Mở`, `Cao`, `Thấp` và `KL` vẫn được giữ trong file đã sắp xếp. Code trong `process.py` không xóa chúng khi xử lý VN30; chỉ dùng riêng cột `% Thay đổi` để tính thống kê.

### 3.2 VNM

File gốc: `VN30_data/VNM.csv`

File ban đầu là dữ liệu lịch sử VNM dạng bảng, được tải theo thứ tự ngày giảm dần. Cấu trúc cột gồm:

| Cột gốc | Kiểu dữ liệu | Vai trò trong xử lý |
|---|---|---|
| `Date` | Chuỗi ngày | Chuẩn hóa sang datetime và sắp xếp |
| `Adj Close` | Số thực | Tính lợi suất hàng ngày |
| `Close` | Số thực | Bị xóa khỏi kết quả vì không dùng cho tính return |
| `Dividends` | Số thực | Được giữ trong DataFrame nhưng không tham gia tính chỉ số |
| `High` | Số thực | Được giữ nhưng không tham gia tính chỉ số |
| `Low` | Số thực | Được giữ nhưng không tham gia tính chỉ số |
| `Open` | Số thực | Được giữ nhưng không tham gia tính chỉ số |
| `Stock Splits` | Số thực | Được giữ nhưng không tham gia tính chỉ số |
| `Volume` | Số nguyên | Dùng để lọc phiên không có giao dịch |

Quá trình xử lý file VNM gồm:

1. Đọc file `VN30_data/VNM.csv` bằng `pandas.read_csv()`.
2. Chuyển cột `Date` từ chuỗi sang kiểu datetime.
3. Sắp xếp DataFrame theo `Date` tăng dần.
4. Đánh lại số thứ tự dòng bằng `reset_index(drop=True)`; index cũ bị loại bỏ.
5. Giữ lại các dòng có `Volume != 0`. Các dòng có khối lượng bằng `0` không còn trong DataFrame xử lý.
6. Tạo bản sao riêng để tránh thay đổi gián tiếp dữ liệu gốc trong bộ nhớ.
7. Xóa cột `Close` vì lợi suất được tính trên `Adj Close`.
8. Tính lợi suất hàng ngày từ `Adj Close`:

```text
Return_t = Adj Close_t / Adj Close_(t-1) - 1
```

Được thực hiện bằng:

```python
df["Return"] = df["Adj Close"].pct_change()
```

9. Loại dòng đầu tiên sau bước `pct_change()` vì dòng đó không có giá ngày trước để tính lợi suất.
10. Các giá trị `Return` nằm ngoài khoảng `-7.01% < Return < 7.01%` được đặt thành `NaN`. Code không xóa dòng mà chỉ đánh dấu ô `Return` là `NaN`.
11. Tính:
   - `average_return`: trung bình các giá trị `Return` hợp lệ.
   - `standard_deviation`: độ lệch chuẩn mẫu của `Return` với `ddof=1`.
12. Ghi DataFrame đã xử lý ra `VN30_data/processed_VNM.csv`.

Như vậy, file `processed_VNM.csv` khác file `VNM.csv` ban đầu ở các điểm: dữ liệu được sắp xếp tăng dần, index được đánh lại, phiên không giao dịch bị loại, cột `Close` bị xóa, cột `Return` được thêm vào, dòng đầu tiên của lợi suất bị loại và lợi suất ngoại lai bị đặt thành `NaN`.

## 4. Cài đặt môi trường

Từ thư mục gốc dự án:

```powershell
cd d:\AIO_CONQUER-
py -m pip install -r process_data/requirements.txt
```

Các thư viện chính:

- `pandas`: đọc CSV, biến đổi ngày, thống kê và ghi dữ liệu.
- `numpy`: dependency hỗ trợ tính toán của pandas.
- `python-dateutil`: hỗ trợ phân tích chuỗi ngày.

## 5. Chạy chương trình

Chương trình phải được chạy từ thư mục gốc để các đường dẫn tương đối hoạt động:

```powershell
cd d:\AIO_CONQUER-
py process_data/process.py
```

Sau đó nhập lãi suất phi rủi ro dưới dạng thập phân:

```text
0.05
```

Giá trị `0.05` tương ứng `5%`. Dữ liệu lợi suất trong chương trình hiện đang là **lợi suất theo phiên giao dịch**; do đó `Rf` phải được cung cấp theo cùng chu kỳ trước khi diễn giải Sharpe ratio.

## 6. Luồng xử lý kỹ thuật

```text
Đọc VN30 CSV
      ↓
Đọc/làm sạch cột % Thay đổi
      ↓
Chia 100 → lợi suất thập phân
      ↓
Loại NaN
      ↓
Tính mean và sample standard deviation

Đọc VNM CSV
      ↓
Sắp xếp theo Date
      ↓
Đánh lại index
      ↓
Lọc Volume != 0
      ↓
Loại cột Close
      ↓
Return_t = Adj Close_t / Adj Close_(t-1) - 1
      ↓
Loại dòng Return đầu tiên
      ↓
Đặt NaN nếu Return ngoài (-7.01%, 7.01%)
      ↓
Tính mean, standard deviation và Sharpe ratio
      ↓
Tính M²
      ↓
Ghi processed_VNM.csv
```

## 7. Tiền xử lý dữ liệu VN30

Cột ngày được chuyển sang kiểu datetime:

```python
df["Ngày"] = pd.to_datetime(df["Ngày"], format="mixed", dayfirst=True)
```

Sau đó dữ liệu được sắp xếp tăng dần:

```python
df = df.sort_values("Ngày", ascending=True)
```

Ngày được lưu lại theo định dạng `dd/mm/YYYY`:

```python
df["Ngày"] = df["Ngày"].dt.strftime("%d/%m/%Y")
```

## 8. Tiền xử lý dữ liệu VNM

Các bước áp dụng trong `process_file()`:

1. Chuyển `Date` sang kiểu datetime.
2. Sắp xếp từ ngày cũ đến ngày mới.
3. Đặt lại index bằng `reset_index(drop=True)`.
4. Giữ các dòng có `Volume != 0`.
5. Tạo bản sao độc lập của DataFrame đã lọc.
6. Xóa cột `Close`.
7. Tính lợi suất đơn giản từ `Adj Close`:

```text
Return_t = Adj Close_t / Adj Close_(t-1) - 1
```

Tương đương trong pandas:

```python
df["Return"] = df["Adj Close"].pct_change()
```

8. Loại dòng đầu tiên vì không có giá ngày trước đó.
9. Các giá trị ngoài khoảng `-7.01% < Return < 7.01%` được đặt thành `NaN`, không xóa khỏi DataFrame:

```python
dieu_kien = (df["Return"] > -0.0701) & (df["Return"] < 0.0701)
df["Return"] = df["Return"].where(dieu_kien)
```

## 9. Công thức thống kê

### 9.1 Trung bình lợi suất hàng năm VN30

Code tính lợi suất trung bình hàng ngày trước, sau đó annualize bằng 252 phiên giao dịch:

```text
μdaily = (1 / n) × Σ rᵢ
μannual = μdaily × 252
```

Trong đó:

- `rᵢ`: lợi suất theo phiên của VN30.
- `n`: số phiên VN30 hợp lệ.
- `252`: số phiên giao dịch thường được dùng để quy đổi sang năm.

Cài đặt pandas:

```python
mean_return_day = valid_returns.mean()
average_mean = mean_return_day * 252
```

### 9.2 Độ lệch chuẩn hàng năm VN30

Code tính độ lệch chuẩn mẫu theo phiên trước, sau đó annualize bằng căn bậc hai của 252:

```text
σdaily = √[Σ(rᵢ - μdaily)² / (n - 1)]
σannual = σdaily × √252
```

Cài đặt pandas:

```python
std_return_day = valid_returns.std(ddof=1)
standard_deviation = std_return_day * (252 ** 0.5)
```

Sử dụng `ddof=1` để tính độ lệch chuẩn mẫu. Phép nhân với `√252` quy đổi độ lệch chuẩn theo phiên sang độ lệch chuẩn hàng năm.

### 9.3 Trung bình lợi suất và độ lệch chuẩn hàng năm VNM

VNM tính arithmetic mean và độ lệch chuẩn mẫu theo lợi suất phiên rồi áp dụng cùng quy tắc annualize:

```text
Average return annual = Average return daily × 252
Standard deviation annual = Standard deviation daily × √252
```

Cài đặt:

```python
valid_returns = df["Return"].dropna()
average_return_day = valid_returns.mean()
average_return = average_return_day * 252

standard_deviation_day = valid_returns.std(ddof=1)
standard_deviation = standard_deviation_day * (252 ** 0.5)
```

Nếu không có dòng hợp lệ, cả hai chỉ số đều trả về `NaN`.

### 9.4 Sharpe ratio của VNM

Sharpe ratio được tính sau khi cả lợi suất trung bình VNM và độ lệch chuẩn VNM đã ở thang đo hàng năm:

```text
Sharpe ratio = (Average return annual VNM - Rf annual) / Standard deviation annual VNM
```

Cài đặt:

```python
def calculate_Sharpe_ratio(average_return, standard_deviation, rf):
    if standard_deviation == 0 or pd.isna(standard_deviation):
        return float("nan")

    return (average_return - rf) / standard_deviation
```

Vì `rf` hiện được nhập trực tiếp trong chương trình, người dùng cần nhập lãi suất phi rủi ro ở thang đo hàng năm để kết quả nhất quán. Hàm trả về `NaN` khi độ lệch chuẩn bằng `0` hoặc không xác định.

### 9.5 M² và M² alpha

M² của VNM sử dụng độ lệch chuẩn hàng năm của VN30:

```text
M² = Sharpe ratio annual VNM × σannual index + Rf annual
M² alpha = M² - Rannual index
```

Trong đó:

- `Sharpe ratio annual VNM`: Sharpe ratio tính trên thang đo hàng năm.
- `σannual index`: độ lệch chuẩn hàng năm của VN30.
- `Rf annual`: lợi suất phi rủi ro hàng năm.
- `Rannual index`: lợi suất trung bình hàng năm của VN30.

Cài đặt:

```python
def calculate_M2(Sharpe_ratio, index_standard_deviation, rf):
    return (Sharpe_ratio * index_standard_deviation) + rf

def calculate_M2_alpha(calculate_M2, index_average_mean):
    return calculate_M2 - index_average_mean
```

M² được quy về thang đo phần trăm hàng năm. M² alpha cho biết phần chênh lệch giữa M² của VNM và lợi suất benchmark VN30.

## 10. Đơn vị và tính nhất quán

Chương trình hiện đã annualize đồng thời các chỉ số sau:

```text
Mean annual VN30 = Mean daily VN30 × 252
Vol annual VN30 = Vol daily VN30 × √252

Mean annual VNM = Mean daily VNM × 252
Vol annual VNM = Vol daily VNM × √252
```

Quy ước hiện tại:

- VN30 và VNM đều dùng số phiên giao dịch `252` để quy đổi mean sang năm.
- Độ lệch chuẩn được quy đổi bằng `√252`, không nhân trực tiếp với `252`.
- `Rf` cần được nhập dưới dạng thập phân hàng năm, ví dụ `0.05` tương ứng `5%`/năm.
- Sharpe ratio và M² chỉ có ý nghĩa nhất quán khi lợi suất trung bình VNM, độ lệch chuẩn VNM, độ lệch chuẩn VN30 và `Rf` đều dùng cùng thang đo hàng năm.

```text
Sharpe annual = (Mean annual VNM - Rf annual) / Vol annual VNM
M² annual = Sharpe annual × Vol annual VN30 + Rf annual
```

## 11. Đầu ra

Chương trình in ra các chỉ số đã annualize:

```text
Index average mean (hàng năm)
Index standard deviation (hàng năm)
Average return (hàng năm)
Standard deviation (hàng năm)
Sharpe ratio (hàng năm)
M² (hàng năm)
M² alpha (hàng năm)
```

Kết quả VNM sau tiền xử lý được lưu tại:

```text
VN30_data/processed_VNM.csv
```

File này gồm các cột dữ liệu gốc còn lại, cột `Return`, và loại bỏ:

- Cột `Close`.
- Các dòng không có giao dịch.
- Dữ liệu return nằm ngoài ngưỡng `-7.01%` đến `7.01%` được đặt thành `NaN`.
- Dòng đầu tiên không thể tính return bằng `pct_change()`.

## 12. Giá trị bị `NaN`

Luật xử lý hiện tại loại `NaN` khi tính mean và standard deviation bằng `.dropna()`.

Cần kiểm tra nguyên nhân `NaN` khi:

- Cột `% Thay đổi` chứa ký tự không phải số.
- `Adj Close` bị thiếu.
- Volume bằng `0`.
- Return nằm ngoài khoảng `-7.01%` đến `7.01%`.

## 13. Giới hạn kỹ thuật

- Cấu hình đường dẫn VNM dùng đường dẫn Windows tuyệt đối, nên khó chạy trên máy hoặc hệ điều hành khác.
- `M²` chỉ có ý nghĩa khi Sharpe ratio, độ lệch chuẩn benchmark và `Rf` dùng cùng chu kỳ thời gian.
- Độ lệch chuẩn VN30 lấy từ dữ liệu `% Thay đổi` sẵn có, không tính lại từ giá đóng cửa hoặc giá điều chỉnh.
- Điều kiện loại giá trị vượt `±7.01%` là quy tắc cụ thể của dự án, không phải quy tắc sinh ra bởi pandas.
- Chương trình chưa kiểm tra trùng ngày, missing trading sessions, timezone hoặc đồng bộ ngày VNM với VN30.

## 14. Tính Drawdown cho VNM và VN30

File `src/cal_drawdown.py` tính Maximum Drawdown cho hai tài sản:

- VNM: sử dụng giá điều chỉnh `Adj Close` từ file `data/processed/processed_VNM.csv`.
- VN30: sử dụng chỉ số `Lần cuối` từ file `data/raw/VN30.csv`.


### 14.1 Drawdown là gì

Drawdown đo mức giảm của giá hoặc chỉ số so với đỉnh cao nhất đã đạt trước đó:

```text
Drawdownₜ = (Giá trị đỉnhₜ - Giá trị hiện tạiₜ) / Giá trị đỉnhₜ
```

Trong đó `Giá trị đỉnhₜ` là đỉnh cao nhất tích lũy từ đầu chuỗi đến thời điểm `t`.

Drawdown được biểu diễn bằng số dương:

- `0%`: tài sản đang ở đỉnh tích lũy.
- `20%`: tài sản đang thấp hơn đỉnh trước đó `20%`.
- Maximum Drawdown: mức giảm lớn nhất đã xuất hiện trong chuỗi dữ liệu.

### 14.2 Quy trình tính Drawdown VNM

File đọc bảng VNM đã xử lý từ `process.py`:

```python
vnm_df = pd.read_csv(VNM_PROCESSED_PATH)
```

Sau đó:

1. Chuyển cột `Date` sang kiểu datetime.
2. Sắp xếp bảng theo `Date` tăng dần.
3. Tìm giá `Adj Close` cao nhất và thấp nhất.
4. Tạo cột `Peak` bằng đỉnh cao nhất tích lũy:

```python
df["Peak"] = df["Adj Close"].cummax()
```

5. Tính mức Drawdown hàng ngày:

```python
df["Drawdown"] = (df["Peak"] - df["Adj Close"]) / df["Peak"]
```

6. Maximum Drawdown là giá trị lớn nhất:

```python
maximum_drawdown = df["Drawdown"].max()
```

### 14.3 Quy trình tính Drawdown VN30

File đọc dữ liệu VN30 thô:

```python
vn30_df = pd.read_csv(VN30_RAW_PATH)
```

Sau đó thực hiện:

1. Chuyển cột `Ngày` sang kiểu datetime theo định dạng `dd/mm/YYYY`.
2. Sắp xếp bảng theo `Ngày` từ ngày cũ nhất đến ngày mới nhất.
3. Chuyển cột `Lần cuối` từ chuỗi sang số.
4. Loại dấu phẩy ngăn cách hàng nghìn:
5. Tìm chỉ số VN30 cao nhất và thấp nhất ở cột `Lần cuối`.
6. Tạo cột đỉnh tích lũy:
7. Tìm Maximum Drawdown:

```python
maximum_drawdown = df["Drawdown"].max()
```






