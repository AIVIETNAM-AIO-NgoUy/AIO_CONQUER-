# Phân tích lợi suất VNM và VN30

## 1. Mục tiêu

Dự án xử lý dữ liệu lịch sử VNM và VN30 bằng Python/pandas để:

- Sắp xếp và làm sạch dữ liệu theo thời gian.
- Tính lợi suất trung bình và độ lệch chuẩn của VN30.
- Tính lợi suất trung bình, độ lệch chuẩn và Sharpe ratio của VNM.
- Tính chỉ số M² của danh mục VNM so với benchmark VN30.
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

### 9.1 Trung bình cộng VN30

```text
μindex = (1 / n) × Σ rᵢ
```

Trong đó:

- `rᵢ`: lợi suất theo phần trăm của phiên thứ `i`.
- `n`: số phiên VN30 hợp lệ.

Cài đặt pandas:

```python
valid_returns.mean()
```

### 9.2 Độ lệch chuẩn mẫu VN30

```text
σindex = √[Σ(rᵢ - μ)² / (n - 1)]
```

Cài đặt pandas:

```python
valid_returns.std(ddof=1)
```

Sử dụng `ddof=1` để tính độ lệch chuẩn mẫu, không phải độ lệch chuẩn toàn bộ mẫu.

### 9.3 Trung bình và độ lệch chuẩn VNM

VNM sử dụng cùng quy tắc:

```python
average_return = valid_returns.mean()
standard_deviation = valid_returns.std(ddof=1)
```

Nếu không có dòng hợp lệ, hàm trả về `NaN` để tránh chia cho rỗng hoặc tính sai thống kê.

### 9.4 Sharpe ratio của VNM

```text
Sharpe ratio = (Average returnVNM - Rf) / Standard deviationVNM
```

Cài đặt:

```python
def calculate_Sharpe_ratio(average_return, standard_deviation, rf):
    if standard_deviation == 0 or pd.isna(standard_deviation):
        return float("nan")

    return (average_return - rf) / standard_deviation
```

Hàm trả về `NaN` khi độ lệch chuẩn bằng `0` hoặc không xác định.

### 9.5 M²

```text
M² = Sharpe ratioVNM × σindex + Rf
```

Trong đó:

- `Sharpe ratioVNM`: hiệu quả rủi ro điều chỉnh của VNM.
- `σindex`: độ lệch chuẩn mẫu của VN30.
- `Rf`: lợi suất phi rủi ro.

Cài đặt:

```python
def calculate_M2(Sharpe_ratio, index_standard_deviation, rf):
    return (Sharpe_ratio * index_standard_deviation) + rf
```

M² được quy về cùng thang đo `%` với `Rf` và độ lệch chuẩn index.

## 10. Đơn vị và tính nhất quán

VNM và VN30 trong triển khai hiện tại đang được tính theo dữ liệu hàng ngày. Vì vậy:

- `Rf` được nhập ở dạng thập phân theo ngày nếu lợi suất VNM và VN30 cũng là lợi suất theo ngày.
- Khi cần so sánh theo năm, lợi suất trung bình và độ lệch chuẩn có thể được annualize trước, ví dụ:

```text
Mean annual = Mean daily × 252
Vol annual = Vol daily × √252
Sharpe annual = (Mean annual - Rf annual) / Vol annual
```

Hiện tại code không tự annualize. Nếu nhập `Rf = 0.05` tức `5%` hàng năm nhưng dùng lợi suất hàng ngày để tính Sharpe ratio, kết quả Sharpe và M² có thể không nhất quán về mặt chu kỳ.

## 11. Đầu ra

Chương trình in ra:

```text
Index average mean
Index standard deviation
Average return
Standard deviation
Sharpe ratio
M²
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

## 12. Xử lý lỗi thường gặp

### 12.1 `FileNotFoundError`

Nguyên nhân thường gặp:

- Chạy script không đứng tại thư mục gốc dự án.
- Đường dẫn tới file VNM hoặc VN30 không tồn tại.

Khuyến nghị:

```powershell
cd d:\AIO_CONQUER-
py process_data/process.py
```

### 12.2 `PermissionError`

Nguyên nhân: file CSV đang mở trong Excel hoặc bị ứng dụng khác khóa.

Cách xử lý:

- Đóng file CSV trước khi chạy.
- Không ghi đè file khi file đang mở.
- Chạy terminal với quyền phù hợp.

### 12.3 Ngày không đọc được

Nếu `Ngày` hoặc `Date` chứa nhiều định dạng, dùng parser hỗn hợp:

```python
pd.to_datetime(..., format="mixed", dayfirst=True)
```

Nếu dữ liệu chỉ dùng một định dạng nhất quán, truyền `format` cụ thể sẽ tăng độ chắc chắn:

```python
pd.to_datetime(..., format="%d/%m/%Y")
```

### 12.4 Giá trị bị `NaN`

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
