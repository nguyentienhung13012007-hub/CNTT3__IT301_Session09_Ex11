"""Hàng chờ chăm sóc khách hàng Tiki có ưu tiên khách TikiNOW (VIP) nhưng không bỏ quên khách thường."""

from collections import deque

VIP_STREAK = 3


class PriorityDesk:
    """Hai hàng chờ: khách VIP (TikiNOW) và khách thường; VIP được phục vụ trước, nhưng sau 3 khách VIP liên tiếp mà có khách thường đang chờ thì phục vụ một khách thường."""

    def __init__(self):
        self.vip = deque()
        self.normal = deque()
        # Đếm số khách VIP đã được phục vụ liên tiếp kể từ lần phục vụ khách thường gần nhất.
        self._vip_streak = 0
        # Lưu tập hợp mã khách hiện đang chờ để kiểm tra trùng lặp trong O(1) thay vì quét O(n) trên deque.
        self._waiting_codes = set()

    def add(self, code, is_vip=False):
        """Thêm khách vào cuối hàng tương ứng; mã đã có trong một trong hai hàng thì trả False."""
        # Kiểm tra trùng trong O(1) trên set; nếu khách đang chờ (kể cả đổi loại) thì giữ nguyên vị trí cũ.
        if code in self._waiting_codes:
            return False

        self._waiting_codes.add(code)
        if is_vip:
            self.vip.append(code)
        else:
            self.normal.append(code)
        return True

    def serve(self):
        """Mã khách được phục vụ tiếp theo theo quy tắc ưu tiên; cả hai hàng rỗng trả None."""
        has_vip = len(self.vip) > 0
        has_normal = len(self.normal) > 0

        if not has_vip and not has_normal:
            return None

        # Phục vụ khách thường khi hết VIP, hoặc khi đã đủ VIP_STREAK khách VIP liên tiếp và có khách thường chờ.
        should_serve_normal = has_normal and (not has_vip or self._vip_streak >= VIP_STREAK)

        if should_serve_normal:
            code = self.normal.popleft()
            self._waiting_codes.remove(code)
            # Reset chuỗi VIP liên tiếp sau khi phục vụ một khách thường (Bẫy 2 & Bẫy 3).
            self._vip_streak = 0
            return code

        # Ngược lại phục vụ khách VIP theo FIFO.
        code = self.vip.popleft()
        self._waiting_codes.remove(code)
        self._vip_streak += 1
        return code

    def waiting(self):
        """Bộ (số khách VIP đang chờ, số khách thường đang chờ)."""
        # len() trên deque truy xuất trực tiếp kích thước trong O(1).
        return (len(self.vip), len(self.normal))


def serve_all(desk):
    """List mã khách theo thứ tự được phục vụ cho tới khi hết hàng."""
    result = []
    # Lặp gọi serve() cho tới khi cả hai hàng rỗng; mỗi lượt mất O(1) nên tổng thời gian là O(v + t).
    while True:
        customer = desk.serve()
        if customer is None:
            break
        result.append(customer)
    return result


if __name__ == "__main__":
    desk = PriorityDesk()
    for code in ("T1", "T2"):
        desk.add(code)
    for code in ("V1", "V2", "V3", "V4", "V5"):
        desk.add(code, is_vip=True)
    print("Thêm trùng V2:", desk.add("V2", is_vip=True), "| đang chờ (VIP, thường):", desk.waiting())
    print("Thứ tự phục vụ:", serve_all(desk))
    only_vip = PriorityDesk()
    for k in range(5):
        only_vip.add(f"V{k}", is_vip=True)
    print("Chỉ có VIP:", serve_all(only_vip))