# Mô tả bộ dữ liệu cổ phiếu VN30

## 1. Thông tin chung

Bộ dữ liệu VN30 được thu thập từ Yahoo Finance thông qua thư viện Python `yfinance`, phục vụ cho việc phân tích và khám phá dữ liệu (EDA) của các cổ phiếu thuộc nhóm VN30.

- **Thị trường:** Chứng khoán Việt Nam.
- **Nhóm dữ liệu:** Cổ phiếu thuộc chỉ số VN30.
- **Thời gian yêu cầu:** Từ ngày 04/01/2016 đến ngày 13/11/2016.
- **Tần suất dữ liệu:** Theo ngày giao dịch.
- **Nguồn dữ liệu:** Yahoo Finance.
- **Định dạng lưu trữ:** CSV.
- **Cách tổ chức:** Mỗi mã cổ phiếu được lưu trong một file CSV riêng.

Lưu ý: Ngày 13/11/2016 là Chủ nhật nên không có phiên giao dịch thông thường. Ngày giao dịch thực tế cuối cùng trong khoảng thời gian phụ thuộc vào lịch giao dịch của thị trường và dữ liệu do Yahoo Finance cung cấp.

## 2. Mô tả các thuộc tính

Mỗi file CSV gồm 9 thuộc tính:

| STT | Tên thuộc tính | Mô tả |
|---:|---|---|
| 1 | `Date` | Ngày giao dịch của cổ phiếu. |
| 2 | `Adj Close` | Giá đóng cửa đã điều chỉnh theo các sự kiện doanh nghiệp được nguồn dữ liệu ghi nhận. |
| 3 | `Close` | Giá đóng cửa của cổ phiếu trong phiên giao dịch. |
| 4 | `Dividends` | Giá trị cổ tức được ghi nhận tại ngày tương ứng. |
| 5 | `High` | Mức giá cao nhất của cổ phiếu trong phiên giao dịch. |
| 6 | `Low` | Mức giá thấp nhất của cổ phiếu trong phiên giao dịch. |
| 7 | `Open` | Giá mở cửa của cổ phiếu trong phiên giao dịch. |
| 8 | `Stock Splits` | Thông tin về sự kiện chia hoặc tách cổ phiếu được nguồn dữ liệu ghi nhận. |
| 9 | `Volume` | Khối lượng giao dịch của cổ phiếu trong phiên. |

## 3. Cấu trúc lưu trữ

Dữ liệu được chia thành các file CSV riêng theo mã cổ phiếu. Ví dụ:

```text
VN30/
├── FPT.csv
├── VNM.csv
├── VCB.csv
├── HPG.csv
├── ...
└── <MA_CO_PHIEU>.csv
```

Mỗi dòng trong một file đại diện cho dữ liệu giao dịch của một cổ phiếu tại một ngày giao dịch. Tên file được đặt theo mã cổ phiếu để thuận tiện cho việc nhận biết, quản lý và phân tích dữ liệu.

## 4. Lưu ý về dữ liệu

Các thuộc tính được lưu theo dữ liệu Yahoo Finance trả về. Trường hợp nguồn không cung cấp một thuộc tính, giá trị có thể để trống; không mặc định xem dữ liệu thiếu là giá trị bằng 0. Danh sách mã cổ phiếu cần được đối chiếu với thành phần VN30 tại giai đoạn nghiên cứu, vì thành phần chỉ số có thể thay đổi theo thời gian.