# Phân Tích và Thiết Kế Giải Pháp — Điểm Đánh Giá Tài Xế (Xanh SM)

## 1. Phân tích Input / Output

### 1.1. `averages_v1(ratings, drivers)` và `averages_v2(ratings, drivers)`
- **Input:**
  - `ratings: list[tuple[str, object]]` — danh sách các cặp `(mã_tài_xế, số_sao)` theo thời gian.
  - `drivers: list[str]` — danh sách mã tài xế cần xét theo thứ tự trưởng nhóm chọn.
- **Output:** `dict[str, tuple[float | None, int]]` — ánh xạ `mã_tài_xế_chuẩn_hóa -> (điểm_trung_bình, số_đánh_giá_hợp_lệ)`, giữ đúng thứ tự của `drivers`, làm tròn trung bình bằng `round(x, 2)`.
- **Xử lý theo từng bẫy:**
  - *Bẫy 1 (Số sao sai):* Các giá trị `0`, `6`, `4.5`, `"5"`, `True`, `None` không vượt qua `is_valid_stars` nên bị bỏ qua hoàn toàn.
  - *Bẫy 2 (Chưa có đánh giá):* Tài xế không có đánh giá hợp lệ nào trả về `(None, 0)`, không chia cho `0`.
  - *Bẫy 3 (Ít đánh giá):* Vẫn tính và trả về `(trung_bình, 1)` hoặc `(trung_bình, 2)` bình thường.
  - *Bẫy 4 (Viết khác kiểu & ngoài danh sách):* Mọi mã đều chuẩn hóa qua `normalize` (`"tx1001"`, `" TX1001 "` -> `"TX1001"`); đánh giá của tài xế không nằm trong `drivers` bị bỏ qua.
  - *Bẫy 5 (Tuần lớn):* Hai hàm cho cùng kết quả trên mọi đầu vào; `averages_v2` xử lý 200.000 đánh giá / 20.000 tài xế trong `< 2 giây`.

### 1.2. `warning_lines(ratings, drivers, threshold)`
- **Input:** `ratings: list[tuple[str, object]]`, `drivers: list[str]`, `threshold: float`.
- **Output:** `list[str]` — danh sách dòng cảnh báo theo thứ tự của `drivers` cho các tài xế thỏa mãn `count >= 3` và `avg < threshold`:
  - Định dạng: `<MÃ_TX>: <avg:.2f> sao (<count> đánh giá) - cần nhắc nhở`
  - Nếu không có tài xế nào thỏa điều kiện (kể cả khi chỉ có 1–2 đánh giá thấp hoặc chưa có đánh giá): trả về `["Không có tài xế cần nhắc nhở"]`.

---

## 2. Đề xuất hai giải pháp

### Giải pháp 1 (`averages_v1`): Duyệt lồng nhau (Brute Force)
- **Ý tưởng:** Lọc trước các đánh giá hợp lệ và chuẩn hóa mã tài xế. Sau đó, với từng tài xế trong `drivers`, duyệt lại toàn bộ danh sách đánh giá hợp lệ để cộng dồn số sao và đếm số lượt đánh giá khớp mã. Cuối cùng tính trung bình làm tròn 2 chữ số (hoặc `(None, 0)` nếu đếm bằng 0).
- **Minh họa trên ví dụ 12 đánh giá:** Với `drivers = ["TX1001", "tx1002", " TX1003 ", "TX1004"]`, hàm duyệt qua toàn bộ 10 đánh giá hợp lệ 4 lần (mỗi tài xế 1 lượt) để lần lượt thu được `TX1001: (4.67, 3)`, `TX1002: (3.33, 3)`, `TX1003: (3.67, 3)`, `TX1004: (None, 0)`.
- **Mã giả:**
```text
FUNCTION averages_v1(ratings, drivers):
    cleaned = [(normalize(id), stars) for (id, stars) in ratings if is_valid_stars(stars)]
    result = {}
    FOR raw_driver IN drivers:
        driver = normalize(raw_driver)
        IF driver IN result: CONTINUE
        total = 0; count = 0
        FOR (rated_id, stars) IN cleaned:
            IF rated_id == driver:
                total += stars
                count += 1
        result[driver] = (None, 0) IF count == 0 ELSE (round(total / count, 2), count)
    RETURN result
```

### Giải pháp 2 (`averages_v2`): Bảng băm một lần duyệt (Hash Table — Single Pass)
- **Ý tưởng:** Khởi tạo một `dict` tên `stats` chứa tất cả mã tài xế đã chuẩn hóa trong `drivers` (giữ nguyên thứ tự) với giá trị ban đầu `[0, 0]` (`[tổng_sao, số_đánh_giá]`). Sau đó duyệt `ratings` **đúng một lần**, bỏ qua sao không hợp lệ, chuẩn hóa mã và cập nhật trực tiếp vào `stats[driver]` trong $O(1)$ trung bình. Cuối cùng chuyển `stats` sang kết quả trung bình.
- **Minh họa trên ví dụ 12 đánh giá:** Khởi tạo `stats` cho 4 tài xế, rồi đi qua 12 đánh giá đúng 1 lượt duy nhất; mỗi đánh giá hợp lệ của tài xế trong `stats` cập nhật thẳng vào ô của tài xế đó, đánh giá lỗi hoặc của `TX9999` bị bỏ qua ngay.
- **Mã giả:**
```text
FUNCTION averages_v2(ratings, drivers):
    stats = {}
    FOR raw_driver IN drivers:
        driver = normalize(raw_driver)
        IF driver NOT IN stats:
            stats[driver] = [0, 0]
    FOR (raw_id, stars) IN ratings:
        IF NOT is_valid_stars(stars): CONTINUE
        driver = normalize(raw_id)
        IF driver IN stats:
            stats[driver][0] += stars
            stats[driver][1] += 1
    result = {}
    FOR driver, (total, count) IN stats:
        result[driver] = (None, 0) IF count == 0 ELSE (round(total / count, 2), count)
    RETURN result
```

---

## 3. Đo thời gian (`timeit`) và đếm số phép so sánh

- **Môi trường đo:** Python `3.10.16` trên `Linux 4.19.0-gvisor (x86_64)`.
- **Dữ liệu đo:** $n \in \{10.000,\ 20.000,\ 40.000\}$ đánh giá (95% hợp lệ, 5% lỗi), $k = n / 10$ tài xế.

| $n$ (đánh giá) | $k$ (tài xế) | `averages_v1` (`timeit`) | `averages_v2` (`timeit`) | Tốc độ nhanh hơn | Số phép so sánh `v1` | Số lần tra băm `v2` |
| :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| 10,000 | 1,000 | 0.7615s | 0.0178s | 42.7x | 9,493,000 | 9,493 |
| 20,000 | 2,000 | 3.1608s | 0.0367s | 86.1x | 38,018,000 | 19,009 |
| 40,000 | 4,000 | 22.7300s | 0.1066s | 213.2x | 151,820,000 | 37,955 |

- **Kiểm chứng Bẫy 5 (200.000 đánh giá, 20.000 tài xế):** `warning_lines` (dùng `averages_v2`) chạy xong trong **`0.4339s`** (đạt yêu cầu `< 2.0s`).

---

## 4. Bảng so sánh 5 tiêu chí

| Tiêu chí | Giải pháp 1 (`averages_v1` — Duyệt lồng nhau) | Giải pháp 2 (`averages_v2` — Bảng băm 1 lượt) |
| :--- | :--- | :--- |
| **1. Thời gian (Big-O)** | $O(k \cdot n)$ — tăng theo tích của số tài xế và số đánh giá. | **$O(n + k)$** trung bình — tuyến tính theo kích thước đầu vào. |
| **2. Bộ nhớ phụ (Big-O)** | $O(n + k)$ (lưu `cleaned_ratings` và `result`). | **$O(k)$** (chỉ lưu `stats` và `result` theo số tài xế $k$). |
| **3. Kết quả đo thực tế** | Tại $n = 40.000, k = 4.000$ mất **22.7300s** (~152 triệu phép so sánh). | Tại $n = 40.000, k = 4.000$ chỉ mất **0.1066s** (~38 nghìn lần tra băm). |
| **4. Độ dễ đọc & bảo trì** | Dễ hiểu trực quan, nhưng dễ bị hiểu nhầm về hiệu năng khi mở rộng. | Rõ ràng, mạch lạc, tách bạch 3 bước (khởi tạo -> cộng dồn -> tính trung bình), rất dễ bảo trì. |
| **5. Mức phù hợp bối cảnh** | Không phù hợp với dữ liệu tuần lớn (200.000 đánh giá × 20.000 tài xế = 4 tỷ phép so sánh -> treo/quá 2 giây). | **Rất phù hợp**: chạy dưới 1 giây cho tuần lớn, bảo toàn thứ tự `drivers` tự nhiên bằng `dict`. |

### Lựa chọn giải pháp cho `warning_lines`
Chọn **Giải pháp 2 (`averages_v2`)** vì:
1. Thời gian tuyến tính $O(n + k)$ giúp xử lý 200.000 đánh giá và 20.000 tài xế chỉ trong `0.4339s` (vượt xa yêu cầu `< 2 giây`), trong khi `averages_v1` ($O(k \cdot n)$) sẽ tốn hàng chục giây.
2. Bộ nhớ phụ chỉ $O(k)$ (chỉ lưu đúng danh sách tài xế đang xét, không cần lưu toàn bộ danh sách đánh giá).
3. Mã nguồn sạch, dễ giải thích cho bộ phận chất lượng và đảm bảo thứ tự ổn định theo `drivers`.

---

## 5. Chạy tay trên 12 đánh giá của kịch bản

Dữ liệu kịch bản:
- `drivers = ["TX1001", "tx1002", " TX1003 ", "TX1004"]` (sau chuẩn hóa: `TX1001`, `TX1002`, `TX1003`, `TX1004`)
- `ratings` (12 đánh giá):
  1. `("TX1001", 5)`
  2. `("tx1002", 3)`
  3. `("TX1003", 4)`
  4. `("TX1001", 0)` *(lỗi — bỏ qua)*
  5. `(" TX1001 ", 5)`
  6. `("TX1002", 4)`
  7. `("TX1003", 3)`
  8. `("TX9999", 1)` *(ngoài danh sách)*
  9. `("TX1001", 4)`
  10. `("TX1002", 3)`
  11. `("tx1003", 4)`
  12. `("TX1004", "5")` *(lỗi — bỏ qua)*

### 5.1. Chạy tay Giải pháp 1 (`averages_v1` — ghi sau mỗi tài xế)
- Trước vòng lặp chính: lọc 12 đánh giá còn **10 đánh giá hợp lệ** (bỏ lượt #4 và #12).
- **Số lần duyệt danh sách đánh giá:** 1 lần lọc + 4 lần duyệt cho 4 tài xế = **5 lần** (4 lần duyệt chính trên danh sách hợp lệ).

| Tài xế đang xét | Các đánh giá khớp | Tổng sao (`total_stars`) | Số đánh giá (`valid_count`) | Kết quả lưu vào `result` |
| :--- | :--- | :---: | :---: | :--- |
| `TX1001` | lượt 1 (5), lượt 5 (5), lượt 9 (4) | 14 | 3 | `(4.67, 3)` |
| `TX1002` | lượt 2 (3), lượt 6 (4), lượt 10 (3) | 10 | 3 | `(3.33, 3)` |
| `TX1003` | lượt 3 (4), lượt 7 (3), lượt 11 (4) | 11 | 3 | `(3.67, 3)` |
| `TX1004` | *(không có)* | 0 | 0 | `(None, 0)` |

### 5.2. Chạy tay Giải pháp 2 (`averages_v2` — ghi sau mỗi đánh giá)
- Khởi tạo `stats = {'TX1001': [0, 0], 'TX1002': [0, 0], 'TX1003': [0, 0], 'TX1004': [0, 0]}`.
- **Số lần duyệt danh sách đánh giá:** đúng **1 lần duy nhất**.

| Bước | Đánh giá đầu vào | Xử lý | `TX1001` `[tổng, đếm]` | `TX1002` `[tổng, đếm]` | `TX1003` `[tổng, đếm]` | `TX1004` `[tổng, đếm]` |
| :---: | :--- | :--- | :---: | :---: | :---: | :---: |
| 1 | `("TX1001", 5)` | Hợp lệ -> cộng `TX1001` | `[5, 1]` | `[0, 0]` | `[0, 0]` | `[0, 0]` |
| 2 | `("tx1002", 3)` | Chuẩn hóa `TX1002` -> cộng | `[5, 1]` | `[3, 1]` | `[0, 0]` | `[0, 0]` |
| 3 | `("TX1003", 4)` | Hợp lệ -> cộng `TX1003` | `[5, 1]` | `[3, 1]` | `[4, 1]` | `[0, 0]` |
| 4 | `("TX1001", 0)` | Sao `0` không hợp lệ -> bỏ qua | `[5, 1]` | `[3, 1]` | `[4, 1]` | `[0, 0]` |
| 5 | `(" TX1001 ", 5)` | Chuẩn hóa `TX1001` -> cộng | `[10, 2]` | `[3, 1]` | `[4, 1]` | `[0, 0]` |
| 6 | `("TX1002", 4)` | Hợp lệ -> cộng `TX1002` | `[10, 2]` | `[7, 2]` | `[4, 1]` | `[0, 0]` |
| 7 | `("TX1003", 3)` | Hợp lệ -> cộng `TX1003` | `[10, 2]` | `[7, 2]` | `[7, 2]` | `[0, 0]` |
| 8 | `("TX9999", 1)` | Không có trong `stats` -> bỏ qua | `[10, 2]` | `[7, 2]` | `[7, 2]` | `[0, 0]` |
| 9 | `("TX1001", 4)` | Hợp lệ -> cộng `TX1001` | `[14, 3]` | `[7, 2]` | `[7, 2]` | `[0, 0]` |
| 10 | `("TX1002", 3)` | Hợp lệ -> cộng `TX1002` | `[14, 3]` | `[10, 3]` | `[7, 2]` | `[0, 0]` |
| 11 | `("tx1003", 4)` | Chuẩn hóa `TX1003` -> cộng | `[14, 3]` | `[10, 3]` | `[11, 3]` | `[0, 0]` |
| 12 | `("TX1004", "5")` | Sao `"5"` (chuỗi) -> bỏ qua | `[14, 3]` | `[10, 3]` | `[11, 3]` | `[0, 0]` |

**Kết quả cuối cùng sau bước tính trung bình:**
```python
{'TX1001': (4.67, 3), 'TX1002': (3.33, 3), 'TX1003': (3.67, 3), 'TX1004': (None, 0)}
```
