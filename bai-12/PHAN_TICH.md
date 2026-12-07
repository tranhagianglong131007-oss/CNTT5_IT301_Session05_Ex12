# Phân tích và thiết kế: dọn danh sách đơn tại chỗ

## 1. Input / Output

| Hàm | Đầu vào (kiểu dữ liệu) | Trả về khi hợp lệ | Trả về trong các bẫy |
|---|---|---|---|
| remove_cancelled | orders: list các tuple (mã, trạng thái) | int: số đơn hủy đã xóa; orders giữ các đơn hợp lệ theo đúng thứ tự. | Không có đơn hủy: trả 0, list giữ nguyên; Toàn bộ hủy: trả len(orders), list thành []. |
| keep_last | orders: list các tuple (mã, trạng thái), k: int | int: số đơn cũ bị bỏ; orders chỉ giữ lại k đơn cuối cùng. | k >= len(orders): trả 0, list giữ nguyên; k <= 0: trả len(orders), list thành []. |
| cleanup_message | orders: list các tuple (mã, trạng thái), k: int | str: "Đã xóa X đơn hủy, bỏ Y đơn cũ, còn Z đơn." | List rỗng hoặc k <= 0: trả chuỗi thông báo với số đơn còn lại bằng 0. |

## 2. Bản cũ: vì sao bỏ sót, số tham chiếu phải dịch
Chạy tay bản cũ duyệt i từ đầu và gọi orders.remove(orders[i]) trên [("GF1", "DONE"), ("GF2", "CANCELLED"), ("GF3", "CANCELLED"), ("GF4", "DONE")]:
- i = 0: gặp GF1 (DONE), giữ nguyên.
- i = 1: gặp GF2 (CANCELLED), gọi remove -> GF3 dồn lên chỉ số 1, GF4 dồn lên chỉ số 2 (dịch 2 tham chiếu). List còn [GF1, GF3, GF4].
- i = 2: vòng lặp tăng i lên 2, kiểm tra GF4 và bỏ sót hoàn toàn GF3 đang nằm ở chỉ số 1.

Số tham chiếu phải dịch:
- Với n đơn, mỗi lần gọi remove() phải duyệt tìm lại từ đầu (tối đa n bước) và dồn toàn bộ phần tử phía sau sang trái (tối đa n - 1 bước). Khi có nhiều đơn hủy, tổng số lượt duyệt và dịch tham chiếu lên tới ~ n^2 / 2 (với 200.000 đơn tốn hàng chục tỉ thao tác, không thể chạy xong trong 1 giây).

## 3. Cách dọn một lượt; chạy tay ví dụ
Cách làm:
- Dùng hai biến chỉ số: read duyệt từ 0 đến n - 1 và write khởi tạo bằng 0.
- Nếu orders[read] không phải đơn hủy thì ghi đè orders[write] = orders[read] và tăng write += 1.
- Duyệt xong, cắt phần thừa ở đuôi bằng del orders[write:] và trả về n - write.

Chạy tay trên ví dụ 7 đơn: [GF1(DONE), GF2(CANCELLED), GF3(CANCELLED), GF4(DONE), GF5(PENDING), GF6(CANCELLED), GF7(DONE)]:

| Bước | Chỉ số đọc | Chỉ số ghi | List |
|---|---|---|---|
| 1 | 0 (GF1) | 0 -> 1 | [GF1, GF2, GF3, GF4, GF5, GF6, GF7] |
| 2 | 1 (GF2) | 1 | [GF1, GF2, GF3, GF4, GF5, GF6, GF7] |
| 3 | 2 (GF3) | 1 | [GF1, GF2, GF3, GF4, GF5, GF6, GF7] |
| 4 | 3 (GF4) | 1 -> 2 | [GF1, GF4, GF3, GF4, GF5, GF6, GF7] |
| 5 | 4 (GF5) | 2 -> 3 | [GF1, GF4, GF5, GF4, GF5, GF6, GF7] |
| 6 | 5 (GF6) | 3 | [GF1, GF4, GF5, GF4, GF5, GF6, GF7] |
| 7 | 6 (GF7) | 3 -> 4 | [GF1, GF4, GF5, GF7, GF5, GF6, GF7] |
| 8 (cắt đuôi) | - | 4 | [GF1, GF4, GF5, GF7] |

## 4. keep_last có ghi đè không
Không bị ghi đè đơn chưa kịp dời:
- Khi cần dời k đơn cuối lên đầu, phần tử tại start + i (với start = n - k > 0) được chép sang vị trí i. Vì start > 0 nên i < start + i, nghĩa là vị trí ghi luôn nằm trước vị trí đọc.
- Duyệt i từ 0 đến k - 1 đảm bảo các đơn cũ ở đầu đã được đọc qua trước khi bị ghi đè bởi k đơn mới nhất.

Giải thích thêm:
- Đề xuất orders = [o for o in orders if not is_cancelled(o[1])] không đáp ứng yêu cầu sửa tại chỗ vì phép gán = chỉ trỏ biến cục bộ orders sang một list mới trong bộ nhớ, trong khi biến giữ list ban đầu bên ngoài vẫn trỏ tới list cũ (kiểm tra bằng is trả về False).
- Lệnh cắt đuôi del orders[write:] tốn O(n - write) <= O(n) thao tác để giải phóng tham chiếu thừa ở cuối mảng động; vì chỉ thực hiện một lần sau vòng lặp nên không làm thay đổi Big-O của cả hàm.

## 5. Bộ dữ liệu thử

| Dữ liệu | Kết quả mong đợi | Kết quả chạy thật |
|---|---|---|
| [("GF1", "DONE"), ("GF2", "CANCELLED"), ("GF3", "CANCELLED")] (Bẫy 1: hủy liền nhau) | Trả 2, list còn [("GF1", "DONE")] | Đạt (trả 2, list còn [("GF1", "DONE")]) |
| [("GF1", "DONE"), ("GF2", "PENDING")] (Bẫy 2: không có đơn hủy) | Trả 0, list giữ nguyên 2 đơn | Đạt (trả 0, list giữ nguyên 2 đơn) |
| [("GF1", "CANCELLED"), ("GF2", " cancelled ")] (Bẫy 2: hủy toàn bộ) | Trả 2, list thành [] | Đạt (trả 2, list thành []) |
| keep_last([("GF1", "DONE"), ("GF2", "DONE")], 5) (Bẫy 3: k >= n) | Trả 0, list giữ nguyên 2 đơn | Đạt (trả 0, list giữ nguyên 2 đơn) |
| keep_last([("GF1", "DONE"), ("GF2", "DONE")], 0) (Bẫy 3: k <= 0) | Trả 2, list thành [] | Đạt (trả 2, list thành []) |
| before is after sau cleanup_message với 200.000 đơn (Bẫy 4 & 5) | True, thời gian chạy < 1 giây | Đạt (True, chạy < 1 giây) |

## 6. Độ phức tạp

| Cách | Thời gian | Bộ nhớ phụ |
|---|---|---|
| Bản cũ | O(n^2) | O(1) |
| remove_cancelled | O(n) | O(1) |
| keep_last | O(k) | O(1) |