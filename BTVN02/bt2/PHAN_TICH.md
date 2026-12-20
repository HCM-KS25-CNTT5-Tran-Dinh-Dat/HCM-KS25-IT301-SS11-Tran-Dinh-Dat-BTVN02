# Phân tích và thiết kế: điểm đánh giá tài xế

## 1. Phân tích Input / Output

### 1.1. Kiểu dữ liệu

- `ratings`: list các tuple `(mã_tài_xế, số_sao)`. Mã tài xế là chuỗi; số sao được kiểm tra bằng hàm có sẵn `is_valid_stars`.
- `drivers`: list các mã tài xế dạng chuỗi mà trưởng nhóm muốn xét.
- `threshold`: ngưỡng điểm trung bình dạng số (`int` hoặc `float`).
- Mọi mã tài xế được chuẩn hóa bằng `normalize`: bỏ khoảng trắng ở hai đầu và đổi thành chữ in hoa.

### 1.2. Giá trị trả về

| Hàm | Trường hợp bình thường | Trường hợp dữ liệu đặc biệt / bẫy |
|---|---|---|
| `averages_v1(ratings, drivers)` | Trả dict `{mã_đã_chuẩn_hóa: (điểm_trung_bình, số_lượt_hợp_lệ)}`. Điểm trung bình dùng `round(tổng / số_lượt, 2)`. Thứ tự key theo lần đầu mã tài xế xuất hiện trong `drivers`. | Sao `0`, `6`, `4.5`, chuỗi `"5"` bị bỏ qua. Không có sao hợp lệ thì trả `(None, 0)`. Mã viết thường/có khoảng trắng được chuẩn hóa. Đánh giá của tài xế ngoài `drivers` không được đưa vào kết quả. `drivers=[]` trả `{}`; `ratings=[]` trả mỗi tài xế `(None, 0)`. |
| `averages_v2(ratings, drivers)` | Cùng kiểu và cùng kết quả với `averages_v1`; cách tính khác: cộng dồn tổng và số lượt trong dict khi duyệt đánh giá. | Xử lý các bẫy giống `averages_v1`. Không chia cho 0 vì chỉ chia khi số lượt lớn hơn 0. |
| `warning_lines(ratings, drivers, threshold)` | Trả list chuỗi cảnh báo theo đúng thứ tự `drivers`. Chỉ cảnh báo khi có ít nhất 3 đánh giá hợp lệ và điểm trung bình nhỏ hơn `threshold`. | Sao không hợp lệ không được tính. Tài xế không có đánh giá hoặc chỉ có 1–2 đánh giá không bị cảnh báo. So sánh là nhỏ hơn nghiêm ngặt (`<`), không phải nhỏ hơn hoặc bằng. Nếu không có ai cần nhắc nhở, trả `["Không có tài xế cần nhắc nhở"]`. Danh sách `drivers` rỗng cũng trả thông báo này. |

**Quy ước:** `warning_lines` so sánh ngưỡng với điểm trung bình đã làm tròn 2 chữ số, cũng chính là điểm được trả về và hiển thị trong `averages_v2`.

### 1.3. Kết quả minh họa của dữ liệu đề bài

Chỉ cộng các sao hợp lệ:

- `TX1001`: `5 + 4 + 5 = 14`, có `3` lượt, trung bình `round(14 / 3, 2) = 4.67`.
- `TX1002`: `3 + 4 + 3 = 10`, có `3` lượt, trung bình `3.33`.
- `TX1003`: `4 + 3 + 4 = 11`, có `3` lượt, trung bình `3.67`. Lượt `6` sao bị bỏ qua.
- `TX1004`: không có đánh giá hợp lệ nên là `(None, 0)`.
- `TX1009` có đánh giá nhưng không nằm trong `drivers`, nên không xuất hiện trong kết quả.

Vì vậy cả hai giải pháp trả:

```python
{
    'TX1001': (4.67, 3),
    'TX1002': (3.33, 3),
    'TX1003': (3.67, 3),
    'TX1004': (None, 0)
}
```

## 2. Giải pháp 1 – Mỗi tài xế quét danh sách đánh giá

**Ý tưởng:** Đầu tiên duyệt `ratings` một lần để bỏ sao không hợp lệ và chuẩn hóa mã tài xế. Sau đó, lần lượt lấy từng tài xế trong `drivers` và quét toàn bộ danh sách đánh giá hợp lệ để tính tổng sao, số lượt của riêng tài xế đó.

**Minh họa:** Khi xét `TX1001`, quét hết danh sách và lấy được các lượt `5`, `4`, `5`, tổng `14`, số lượt `3`. Tiếp theo quét lại danh sách để tính `TX1002` được tổng `10`, số lượt `3`; làm tương tự cho `TX1003`, `TX1004`.

**Mã giả:**

```text
valid_ratings = danh sách rỗng
Duyệt từng (mã, sao) trong ratings:
    Nếu sao hợp lệ:
        thêm (normalize(mã), sao) vào valid_ratings

result = dict rỗng
Với mỗi driver trong drivers:
    chuẩn hóa driver
    total = 0, count = 0
    Duyệt tất cả phần tử trong valid_ratings:
        Nếu mã đánh giá bằng driver đã chuẩn hóa:
            cộng sao vào total
            tăng count
    Nếu count = 0: lưu (None, 0)
    Ngược lại: lưu (round(total / count, 2), count)
Trả result
```

**Độ phức tạp:** Gọi `n` là số đánh giá, `k` là số tài xế cần xét, `v` là số đánh giá hợp lệ (`v <= n`). Lọc và chuẩn hóa tốn `O(n)`; quét `valid_ratings` cho từng tài xế tốn `O(k * v)`. Tổng thời gian `O(n + k*v)`, trường hợp xấu nhất là `O(n*k)`. Danh sách `valid_ratings` cần `O(n)` bộ nhớ phụ; kết quả cần `O(k)`.

## 3. Giải pháp 2 – Dùng dict cộng dồn trong một lần quét

**Ý tưởng:** Tạo hai dict lưu tổng sao và số lượt cho các tài xế cần xét. Duyệt `ratings` đúng một lần; với mỗi sao hợp lệ, chuẩn hóa mã rồi kiểm tra mã đó có trong dict hay không, nếu có thì cộng dồn ngay. Cuối cùng duyệt `drivers` để tạo kết quả theo đúng thứ tự yêu cầu.

**Minh họa:** Khi gặp `("TX1001", 5)`, dict của `TX1001` đổi thành tổng `5`, số lượt `1`; gặp `("TX1002", 3)` thì dict của `TX1002` đổi thành `3`, `1`. Khi gặp `("TX1003", 6)`, bỏ qua vì sao không hợp lệ; khi gặp `("TX1009", 5)`, không cộng vì `TX1009` không có trong dict tài xế cần xét.

**Mã giả:**

```text
Tạo dict totals và counts, khởi tạo 0 cho từng driver đã chuẩn hóa

Duyệt từng (mã, sao) trong ratings:
    Nếu sao không hợp lệ: bỏ qua lượt này
    chuẩn hóa mã
    Nếu mã có trong totals:
        totals[mã] += sao
        counts[mã] += 1

result = dict rỗng
Duyệt drivers theo thứ tự ban đầu:
    chuẩn hóa driver
    Nếu counts[driver] = 0: lưu (None, 0)
    Ngược lại: lưu (round(totals[driver] / counts[driver], 2), counts[driver])
Trả result
```

**Độ phức tạp:** Khởi tạo dict và tạo kết quả tốn `O(k)`. Duyệt `ratings` một lần, mỗi lần tra cứu dict trung bình `O(1)`, nên tổng thời gian trung bình `O(n + k)`. Hai dict tổng/số lượt và dict kết quả cần `O(k)` bộ nhớ phụ. Độ phức tạp tra cứu dict là trung bình; trường hợp va chạm băm bất lợi có thể chậm hơn.

## 4. Đo thời gian và số phép so sánh

### 4.1. Cách đo

Dùng `timeit.repeat` với `number=1`, `repeat=3`; lấy **trung vị** của ba lần chạy cho mỗi ô. Dữ liệu đo gồm `n` đánh giá, `k = n / 10` tài xế; tất cả đánh giá trong bộ đo đều hợp lệ và mã tài xế nằm trong danh sách. Dữ liệu được tạo trước khi bấm giờ; thời gian đo chỉ tính lúc gọi hàm.

| Số đánh giá `n` | Số tài xế `k` | Giải pháp 1 – trung vị (giây) | Giải pháp 2 – trung vị (giây) | So khớp mã GP1 | Tra cứu mã GP2 |
|---:|---:|---:|---:|---:|---:|
| 10.000 | 1.000 | 0.181256 | 0.002783 | 10.000.000 | 10.000 |
| 20.000 | 2.000 | 0.729073 | 0.005852 | 40.000.000 | 20.000 |
| 40.000 | 4.000 | 2.940814 | 0.013084 | 160.000.000 | 40.000 |

**Môi trường đo:** Python `3.13.5`; Linux `6.18.64` x86_64; CPU hiển thị là AMD EPYC 9V74, máy ảo được cấp 3 CPU; RAM hiển thị khoảng 5.8 GiB. Ngày đo: `20/12/2026`. Đây là môi trường chạy của bài đo, không nhất thiết giống máy cá nhân của sinh viên; thời gian có thể thay đổi theo máy và tải hệ thống.

### 4.2. Biến đếm phép so sánh

Để đếm thống nhất, chỉ đếm **số lần thuật toán kiểm tra mã đánh giá có thuộc tài xế đang xét hay không**; không tính các phép kiểm tra kiểu/số sao. Với bộ đo phía trên, mọi đánh giá đều hợp lệ:

Có thể đặt biến đếm ngay tại điều kiện so khớp mã như sau (đây là đoạn đo số thao tác, không phải phần code chính):

```python
# Giải pháp 1: nằm bên trong vòng lặp qua từng tài xế và từng đánh giá
comparison_count = 0
for driver in drivers:
    normalized_driver = normalize(driver)
    for rated_driver, stars in valid_ratings:
        comparison_count += 1
        if rated_driver == normalized_driver:
            pass  # cập nhật tổng và số lượt

# Giải pháp 2: nằm bên trong vòng lặp ratings
comparison_count = 0
for driver_code, stars in ratings:
    if is_valid_stars(stars):
        comparison_count += 1
        if normalize(driver_code) in totals:
            pass  # cập nhật tổng và số lượt
```

- Giải pháp 1 tăng biến đếm trước `if rated_driver == ...`. Mỗi đánh giá hợp lệ được so với từng tài xế, nên bộ đếm là `v * k` (bộ dữ liệu đo có mọi đánh giá hợp lệ nên bằng `n * k`).
- Giải pháp 2 tăng biến đếm trước `if normalize(driver_code) in totals`. Mỗi đánh giá hợp lệ chỉ thực hiện một lần tra cứu dict, nên bộ đếm bằng `v` (trong bộ dữ liệu đo là `n`). Đây là số lần kiểm tra thành viên ở mức thuật toán, không phải số phép so sánh nội bộ của bảng băm.

Ví dụ, với `n = 40.000`, `k = 4.000`, giải pháp 1 kiểm tra `160.000.000` cặp mã; giải pháp 2 kiểm tra thành viên dict `40.000` lần.

## 5. So sánh và lựa chọn

| Tiêu chí | Giải pháp 1: quét theo từng tài xế | Giải pháp 2: dict cộng dồn |
|---|---|---|
| Thời gian (Big-O) | `O(n*k)` ở trường hợp xấu nhất. | Trung bình `O(n+k)`. |
| Bộ nhớ phụ (Big-O) | `O(n+k)` do giữ danh sách đánh giá hợp lệ đã chuẩn hóa và dict kết quả. | `O(k)` cho dict tổng, dict số lượt và kết quả. |
| Kết quả đo | Tăng từ `0.181256s` lên `2.940814s` khi dữ liệu tăng từ 10.000 lên 40.000 đánh giá. | Tăng từ `0.002783s` lên `0.013084s` ở cùng kích thước; nhanh hơn rõ rệt trong bộ đo. |
| Dễ đọc, dễ bảo trì | Ý tưởng đơn giản: mỗi tài xế tự quét toàn bộ danh sách; dễ giải thích khi mới học. | Cần hiểu dict và thao tác cộng dồn; vẫn dễ đọc, nhưng cần bảo đảm khởi tạo đủ tài xế trước khi cộng. |
| Phù hợp với bối cảnh | Không phù hợp để chạy hàng trăm nghìn đánh giá cho hàng chục nghìn tài xế vì phải quét lặp lại. Hữu ích để minh họa cách làm trực tiếp hoặc đối chiếu kết quả ở dữ liệu nhỏ. | Phù hợp: chỉ duyệt dữ liệu đánh giá một lần và tra cứu dict trung bình `O(1)`, đáp ứng tốt quy mô lớn. |

**Lựa chọn:** Dùng **giải pháp 2 (`averages_v2`)** cho `warning_lines`. Với 200.000 đánh giá và 20.000 tài xế, giải pháp 1 có thể phải so khớp đến khoảng 4 tỷ cặp mã trong trường hợp mọi đánh giá hợp lệ; giải pháp 2 chỉ cần một lần duyệt đánh giá và các lần tra cứu dict. Kết quả đo cũng cho thấy giải pháp 2 nhanh hơn rõ rệt, đồng thời dùng bộ nhớ phụ theo số tài xế thay vì phải lưu thêm toàn bộ danh sách đánh giá hợp lệ. Điều này quan trọng vì cảnh báo ảnh hưởng đến thu nhập tài xế, nên cần vừa đúng vừa xử lý được dữ liệu lớn.
Kiểm tra thêm riêng `warning_lines` với 200.000 đánh giá và 20.000 tài xế trên cùng môi trường, một lần chạy `timeit` ghi nhận `0.076023 giây` (12.000 dòng cảnh báo). Kết quả này thấp hơn giới hạn 2 giây của đề; thời gian thực tế trên máy cá nhân có thể khác.

## 6. Chạy tay với 12 đánh giá

Dữ liệu theo thứ tự đề bài:

```text
1.  (TX1001, 5)       7.  (TX1003, 6)       
2.  (TX1002, 3)       8.  (TX1003, 3)
3.  (tx1001 , 4)      9.  (TX1002, 0)
4.  (TX1003, 4)      10.  (TX1009, 5)
5.  (TX1002, 4)      11.  (TX1003, 4)
6.  (TX1002, 3)      12.  (TX1001, 5)
```

### 6.1. Giải pháp 1 – Sau mỗi tài xế

Mỗi dòng dưới đây là kết quả sau khi đã quét hết danh sách đánh giá hợp lệ cho tài xế ở cột đầu. `Tổng/lượt` là tổng sao và số đánh giá hợp lệ đã tìm được; dấu `—` nghĩa là chưa xét tài xế đó.

| Bước | Tài xế vừa xét | TX1001 (tổng/lượt) | TX1002 (tổng/lượt) | TX1003 (tổng/lượt) | TX1004 (tổng/lượt) |
|---:|---|---:|---:|---:|---:|
| 1 | TX1001 | 14/3 | — | — | — |
| 2 | TX1002 | 14/3 | 10/3 | — | — |
| 3 | TX1003 | 14/3 | 10/3 | 11/3 | — |
| 4 | TX1004 | 14/3 | 10/3 | 11/3 | 0/0 |

- Đánh giá `TX1003` có `6` sao và `TX1002` có `0` sao bị bỏ qua.
- `TX1009` có `5` sao nhưng không nằm trong danh sách cần xét nên không được tính cho tài xế nào.
- Số lần duyệt: 1 lần duyệt `ratings` ban đầu để lọc và chuẩn hóa; sau đó 4 lần quét danh sách đánh giá hợp lệ, tương ứng 4 tài xế. Tổng cộng 5 lượt quét danh sách ở hai giai đoạn (trong đó danh sách đã lọc được quét 4 lần).

### 6.2. Giải pháp 2 – Sau mỗi đánh giá

Khởi tạo ban đầu: cả bốn tài xế có `tổng/lượt = 0/0`. Mỗi dòng thể hiện trạng thái ngay sau khi xử lý đánh giá tương ứng. Với đánh giá bị bỏ qua hoặc tài xế ngoài danh sách, trạng thái giữ nguyên.

| Bước | Đánh giá vừa xử lý | TX1001 (tổng/lượt) | TX1002 (tổng/lượt) | TX1003 (tổng/lượt) | TX1004 (tổng/lượt) |
|---:|---|---:|---:|---:|---:|
| 1 | TX1001, 5 | 5/1 | 0/0 | 0/0 | 0/0 |
| 2 | TX1002, 3 | 5/1 | 3/1 | 0/0 | 0/0 |
| 3 | tx1001, 4 | 9/2 | 3/1 | 0/0 | 0/0 |
| 4 | TX1003, 4 | 9/2 | 3/1 | 4/1 | 0/0 |
| 5 | TX1002, 4 | 9/2 | 7/2 | 4/1 | 0/0 |
| 6 | TX1002, 3 | 9/2 | 10/3 | 4/1 | 0/0 |
| 7 | TX1003, 6 – bỏ qua | 9/2 | 10/3 | 4/1 | 0/0 |
| 8 | TX1003, 3 | 9/2 | 10/3 | 7/2 | 0/0 |
| 9 | TX1002, 0 – bỏ qua | 9/2 | 10/3 | 7/2 | 0/0 |
| 10 | TX1009, 5 – ngoài danh sách | 9/2 | 10/3 | 7/2 | 0/0 |
| 11 | TX1003, 4 | 9/2 | 10/3 | 11/3 | 0/0 |
| 12 | TX1001, 5 | 14/3 | 10/3 | 11/3 | 0/0 |

- Số lần duyệt qua danh sách `ratings`: **1 lần**. Mỗi đánh giá được xử lý ngay khi gặp; không quay lại quét danh sách.
- Kết quả cuối cùng giống giải pháp 1: `TX1001 = 14/3`, `TX1002 = 10/3`, `TX1003 = 11/3`, `TX1004 = 0/0`.

## 7. Kết luận

Hai cách làm cho cùng kết quả và đều bỏ qua đúng dữ liệu không hợp lệ. Giải pháp 1 dễ hình dung nhưng lặp lại việc quét danh sách theo từng tài xế. Giải pháp 2 dùng dict để cộng dồn trong một lần duyệt, có thời gian trung bình `O(n+k)`, do đó được chọn cho hàm hiển thị cảnh báo trong bối cảnh Xanh SM có số lượng đánh giá và tài xế lớn.
