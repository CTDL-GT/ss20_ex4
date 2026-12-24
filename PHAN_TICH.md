# Phân tích — Viettel Post Manifest CLI

## Biểu diễn dữ liệu

`make_offices()` trả về danh sách bưu cục theo thứ tự ưu tiên. Mỗi phần tử là một dictionary gồm `name` và `parcels`; `parcels` là danh sách tăng dần các cặp `(giờ nhận, mã)`. Mã được chuẩn hóa thành chữ hoa khi nhận. Giờ cố định dạng `HH:MM`, vì vậy so sánh chuỗi cho kết quả theo thứ tự thời gian.

## Input / Output theo chức năng

| Chức năng | Input | Output thường | Trường hợp biên / lỗi |
|---|---|---|---|
| 1. Xem bưu cục | Không | Tên từng bưu cục và số bưu phẩm | Bưu cục rỗng vẫn hiện với số 0 |
| 2. Nhận bưu phẩm | Số bưu cục, mã, giờ | Xác nhận đã nhận và tên bưu cục | Kiểm tra tuần tự: bưu cục, dạng mã, mã trùng toàn hệ thống, giờ hợp lệ, giờ không sớm hơn phần tử cuối. In `Lỗi: ...`; dữ liệu chỉ thêm khi mọi kiểm tra qua |
| 3. Bảng kê chung | Không | Các cặp giờ/mã tăng dần và tổng số bưu phẩm, phép so sánh | Không bưu cục hoặc danh sách rỗng: danh sách rỗng, 0 phép so sánh; một bưu cục: có list kết quả mới |
| 4. Lọc khung giờ | Giờ bắt đầu, giờ kết thúc | Bưu phẩm trong khoảng đóng `[bắt đầu, kết thúc]` | Hai đầu sai định dạng/ngoài phạm vi báo lỗi; không có kết quả in `Không có bưu phẩm trong khung giờ này`; khoảng ngược báo `Giờ bắt đầu không được muộn hơn giờ kết thúc` |
| 5. Thoát | Lựa chọn 5 | Kết thúc vòng lặp | Lựa chọn menu ngoài 1–5 in lỗi và menu tiếp tục |

## Xử lý các bẫy dữ liệu

1. **Cùng giờ:** Cầu Giấy có `07:10 VP1001`, Hà Đông có `07:10 VP1002`; sau khi trộn, `VP1001` đứng trước vì bưu cục Cầu Giấy được xử lý trước.
2. **Rỗng / một bưu cục:** không có bưu cục hoặc chỉ có các list rỗng cho `([], 0)`. Với một bưu cục, hàm trả list mới và đếm 0 so sánh; phần tử tham chiếu không bị sửa.
3. **Không sửa dữ liệu:** việc xem bảng kê và lọc khung giờ chỉ tạo các list kết quả. Danh sách nguồn của từng bưu cục vẫn cùng nội dung và thứ tự.
4. **Thứ tự lỗi:** nếu số bưu cục sai cùng lúc mã và giờ cũng sai, chỉ báo lỗi số bưu cục; các bước sau chỉ chạy khi bước trước hợp lệ.
5. **Trung tâm lớn:** thuật toán trộn tuần tự, không gọi `sort()`/`sorted()`. Với 20 bưu cục và tổng 40.000 bưu phẩm, dữ liệu được duyệt tuyến tính theo số phần tử chép ở từng lượt; bộ đếm được cộng ngay trong quá trình trộn.

## Luồng chương trình

```text
Khởi tạo make_offices
        ↓
In menu → đọc lựa chọn
        ↓
 ┌──────┼──────────┬────────────┬──────────┐
 1      2          3            4          5
liệt kê nhận + kiểm merge + in   merge + lọc thoát
        tra + thêm kê chung      theo giờ
 └──────┴──────────┴────────────┴──────────┘
        ↓ (trừ lựa chọn 5)
     In lại menu
```

Khi nhận bưu phẩm, quy tắc kiểm tra lỗi được áp dụng đúng thứ tự đề bài nêu. Hàm nghiệp vụ trả về lỗi hoặc cập nhật dữ liệu và không đọc/ghi terminal.

## `merge_two` và `merge_all`

`merge_two(left, right)` dùng hai chỉ số. Khi cả hai danh sách còn phần tử, tăng bộ đếm đúng một lần cho phép so sánh giờ; chép phần tử nhỏ hơn sang list kết quả mới. Sau đó chép phần đuôi còn lại. Không dùng `sort()` hoặc `sorted()`.

`merge_all(offices)` bắt đầu với list rỗng, rồi trộn lần lượt kết quả hiện tại với danh sách của từng bưu cục theo thứ tự đầu vào. Mỗi lượt trả list mới và số phép so sánh; cộng số đếm vào tổng. Không danh sách bưu cục nào bị thay đổi.

### Chạy tay trên dữ liệu mẫu

1. Cầu Giấy: `07:10 VP1001`, `08:00 VP1003`, `10:00 VP1004`. Trộn với list rỗng: 0 so sánh.
2. Hà Đông: `07:10 VP1002`, `09:00 VP1005`. So sánh lần lượt `07:10 <= 07:10`, `08:00 <= 07:10`, `08:00 <= 09:00`, `10:00 <= 09:00`: 4 so sánh. Kết quả: `VP1001, VP1002, VP1003, VP1005, VP1004`.
3. Long Biên: `06:30 VP1006`, `08:30 VP1007`, `11:30 VP1008`. So sánh với kết quả hiện tại lần lượt: `07:10` với `06:30` (1), `07:10` với `08:30` (2), `07:10` với `08:30` (3), `08:00` với `08:30` (4), `09:00` với `08:30` (5), `09:00` với `11:30` (6), `10:00` với `11:30` (7). Cộng dồn thành 11.

Kết quả cuối theo giờ: `06:30 VP1006`, `07:10 VP1001`, `07:10 VP1002`, `08:00 VP1003`, `08:30 VP1007`, `09:00 VP1005`, `10:00 VP1004`, `11:30 VP1008`.

### Vì sao ổn định khi trùng giờ

Trong `merge_two`, điều kiện `left[i][0] <= right[j][0]` lấy phần tử từ danh sách trái trước nếu giờ bằng nhau. `merge_all` luôn đặt kết quả các bưu cục trước ở bên trái và thêm từng bưu cục sau ở bên phải. Bởi vậy bưu cục xuất hiện trước giữ ưu tiên khi trùng giờ; thứ tự bên trong mỗi danh sách cũng được giữ nguyên.

## Chi phí và cách trộn khác

Với `k` bưu cục, mỗi bưu cục có `m` bưu phẩm, ở lượt `r` (từ 1 đến `k`) list trái có tối đa `(r-1)m` phần tử và list phải có `m`; tối đa `rm` phần tử được chép vào list kết quả. Tổng qua `k` lượt là `m(1 + 2 + ... + k) = mk(k+1)/2`, thuộc cỡ `k²·m/2`. Số phép so sánh tối đa cũng cùng cỡ. Một hướng khác là trộn nhiều đường bằng heap: giữ phần tử đầu hiện tại của mỗi bưu cục, mỗi lần lấy nhỏ nhất và đẩy phần tử kế tiếp của bưu cục đó; chi phí khoảng `O(N log k)` thay vì chép lại toàn bộ kết quả qua nhiều lượt.
