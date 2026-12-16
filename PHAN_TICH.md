# Phân tích và thiết kế: hàng chờ ưu tiên khách TikiNOW

## 1. Input / Output

| Hàm / phương thức | Đầu vào | Trả về khi hợp lệ | Trả về trong các bẫy |
|---|---|---|---|
| `add`|add(code, is_vip=False) |str |True |Bẫy 4 (Mã trùng): Trả về False, giữ nguyên vị trí cũ (kể cả khi đổi từ thường sang VIP hoặc ngược lại).
- Bẫy 5 (Thêm lại sau khi phục vụ): Trả về True vì khách đã rời hàng chờ. |
| `serve`|serve() |không có  |str:mã khách hàng được phục vụ |- Bẫy 1 (Chỉ có 1 loại khách): Trả về mã khách kế tiếp trong hàng đang có khách (không dừng lại sau 3 VIP).
- Bẫy 2 & 3 (Đếm lại / Khách thường đến muộn): Trả về mã khách thường ngay lập tức nếu chuỗi VIP đạt 3 và có khách thường chờ.
- Bẫy 5 (Hàng rỗng): Trả về None. |
| `waiting`|waiting() |không có  |serve_all(desk) |Bẫy 5 (Hàng rỗng): Trả về (0, 0).
- Bẫy 4 (Thêm trùng): Số lượng không tăng. |
| `serve_all`|serve_all(desk) |desk |list[str]: Danh sách mã khách theo thứ tự được phục vụ cho tới khi hết cả hai hàng |Bẫy 1 (Chỉ 1 loại khách): Trả về danh sách theo đúng thứ tự FIFO của hàng đó.
- Bẫy 5 (Hàng rỗng): Trả về danh sách rỗng []. |

## 2. Thông tin lưu thêm; bảng điều kiện chọn hàng

| VIP đang chờ | Thường đang chờ | Số VIP liên tiếp | Phục vụ |
|---|---|---|---|
|không  |Không |Bất kì |None |
|Có | không  |bất kì  |khách vip |
|không |có |bất kỳ |khách thường |
|có |có |< VIP_STREAK  |khách vip |
|có |có |>= VIP_STREAK |khách thường |

## 3. Chạy tay ví dụ và bẫy 3

| Lượt | Hàng VIP | Hàng thường | Số VIP liên tiếp | Phục vụ |
|---|---|---|---|---|
|1 |['V1', 'V2', 'V3', 'V4', 'V5'] |['T1', 'T2'] |0 -> 1 |'v1' |
|2 |['V2', 'V3', 'V4', 'V5'] |['T1', 'T2'] |1 ->2 |"v2" |
|3 |['V3', 'V4', 'V5'] |['T1', 'T2'] |2->3 |"v3" |
|4 |['V4', 'V5'] |['T1', 'T2'] |0->1 |'v4' |
|5 |['V5'] |['T2'] |1->2 |'v5' |
| | | | | |

## 4. Vì sao dùng deque
Hiệu năng lấy phần tử đầu hàng (O(1) vs O(n)): Hàng đợi hoạt động theo nguyên tắc FIFO (vào trước ra trước). Với collections.deque, thao tác thêm cuối (append) và lấy đầu (popleft) đều tốn thời gian hằng số O(1)nhờ cấu trúc danh sách liên kết đôi các khối bộ nhớ.
Tránh chi phí dịch chuyển mảng của list: Nếu dùng list thông thường của Python và gọi pop(0), toàn bộ n - 1 phần tử phía sau phải dịch sang trái một ô nhớ, tốn độ phức tạp O(n). Với kịch bản 8.000 khách ở Bẫy 5, dùng list.pop(0) sẽ tốn hàng chục triệu phép dịch chuyển, gây chậm đáng kể so với deque.popleft().
## 5. Bộ dữ liệu thử

| Dữ liệu | Kết quả mong đợi | Kết quả chạy thật |
|---|---|---|
|Bẫy 1 — Chỉ có VIP |['V0', 'V1', 'V2', 'V3', 'V4'] |['V0', 'V1', 'V2', 'V3', 'V4'] |
|Bẫy 1 — Chỉ có khách thường |['T1', 'T2', 'T3'] |['T1', 'T2', 'T3'] |
|Bẫy 2 — Đếm lại sau khách thường |['V1', 'V2', 'V3', 'T1', 'V4', 'V5', 'V6'] |['V1', 'V2', 'V3', 'T1', 'V4', 'V5', 'V6'] |

## 6. Độ phức tạp
add(code, is_vip=False): O(1)
serve(): O(1)
waiting(): O(1).
serve_all(desk): O(v + t).