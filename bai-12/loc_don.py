"""Dọn danh sách đơn GrabFood của nhà hàng tại chỗ."""


def is_cancelled(status):
    """Có sẵn. True nếu trạng thái là đã hủy (không phân biệt hoa thường, bỏ khoảng trắng hai đầu)."""
    return status.strip().upper() == "CANCELLED"


def remove_cancelled(orders):
    """Xóa tại chỗ mọi đơn đã hủy khỏi orders (list các bộ (mã, trạng thái)), giữ thứ tự đơn còn lại; trả về số đơn đã xóa."""
    write = 0
    # Duyệt một lượt O(n) với hai con trỏ read và write để tránh dồn mảng nhiều lần
    for read in range(len(orders)):
        if not is_cancelled(orders[read][1]):
            orders[write] = orders[read]
            write += 1
    removed = len(orders) - write
    # Cắt bỏ phần tử thừa ở đuôi tại chỗ, giữ nguyên tham chiếu list ban đầu
    del orders[write:]
    return removed


def keep_last(orders, k):
    """Chỉ giữ k đơn mới nhất (cuối list) tại chỗ, theo đúng thứ tự; trả về số đơn đã bỏ."""
    n = len(orders)
    if k >= n:
        return 0
    if k <= 0:
        del orders[:]
        return n
    start = n - k
    # Dời k đơn cuối lên đầu list từ trái sang phải O(k), vị trí ghi luôn nhỏ hơn vị trí đọc nên không ghi đè
    for i in range(k):
        orders[i] = orders[start + i]
    del orders[k:]
    return start


def cleanup_message(orders, k):
    """Dọn đơn đã hủy rồi giữ k đơn mới nhất; trả về dòng thông báo."""
    cancelled_count = remove_cancelled(orders)
    old_count = keep_last(orders, k)
    return f"Đã xóa {cancelled_count} đơn hủy, bỏ {old_count} đơn cũ, còn {len(orders)} đơn."


if __name__ == "__main__":
    orders = [("GF1", "DONE"), ("GF2", "CANCELLED"), ("GF3", " cancelled "), ("GF4", "DONE"),
              ("GF5", "PENDING"), ("GF6", "Cancelled"), ("GF7", "DONE")]
    same = orders
    print("Xóa đơn hủy:", remove_cancelled(orders), "|", orders)
    print("Giữ 3 đơn mới nhất:", keep_last(orders, 3), "|", orders)
    print("Vẫn là cùng một list:", same is orders)
    big = [(f"GF{k}", "CANCELLED" if k % 3 == 0 else "DONE") for k in range(200000)]
    print(cleanup_message(big, 1000), "| đơn đầu:", big[0][0])