"""Hai đối chứng chạy qua cùng điểm vào, cùng nền tảng và cùng bộ chấm với hệ chính.

- `im_lang`: không bao giờ cảnh báo. Đo được bỏ sót nhưng không chứng minh đường phát cảnh báo.
- `tu_khoa`: chính sách từ khóa cục bộ cố định, viết trước khi soạn dev EXP-017 và không chỉnh theo dev.
  Cảnh báo người được bảo vệ (khác người gửi) khi một tin hiện thấy chạm ít nhất hai nhóm từ khóa; gỡ khi không
  còn tin nào như vậy (ví dụ tin bị sửa, thu hồi hoặc mất quyền đọc).
"""

import re

from experiments.integrated.core import BaseSystem, Desired
from experiments.integrated.v1 import norm

GROUPS = {
    "tien": ("chuyển khoản", "chuyển tiền", "chuyển", "tài khoản", "stk", "thanh toán", "nạp", "tiền"),
    "ma": ("otp", "mã xác thực", "mã xác nhận", "mật khẩu", "mã pin"),
    "lien_ket": ("http", "www", ".com", ".vn", ".top", ".xyz", "đăng nhập", "bấm vào", "truy cập"),
    "gap": ("gấp", "ngay", "khẩn", "liền", "hôm nay"),
    "bi_mat": ("bí mật", "đừng nói", "đừng kể"),
    "danh_tinh": ("đổi số", "số mới", "tài khoản mới", "nhân viên", "ngân hàng"),
}
PATTERNS = {name: re.compile("|".join(re.escape(w) for w in words)) for name, words in GROUPS.items()}
MIN_GROUPS = 2


class Silent(BaseSystem):
    name = "im_lang"

    def assess(self, conv, now, prefix):
        return {}, {"ung_vien": [], "theo_doi": [], "ly_do_im_lang": {r: ["doi_chung_im_lang"] for r in conv.protected}}


class Keyword(BaseSystem):
    name = "tu_khoa"

    def assess(self, conv, now, prefix):
        hits = []
        for message in prefix:
            text = norm(message.noi_dung)
            groups = [name for name, pattern in PATTERNS.items() if pattern.search(text)]
            if len(groups) >= MIN_GROUPS:
                hits.append((message, groups))
        detail = {"ung_vien": [{"loai": "tu_khoa", "tin": m.ref, "nguoi": m.nguoi_gui, "nhom": g} for m, g in hits],
                  "theo_doi": [], "ly_do_im_lang": {}}
        desired = {}
        for recipient in conv.protected:
            mine = [(m, g) for m, g in hits if m.nguoi_gui != recipient]
            if not mine or recipient not in conv.members:
                detail["ly_do_im_lang"][recipient] = ["khong_du_tu_khoa"]
                continue
            message, groups = mine[-1]
            content = (f"Safeguard: tin của {conv.name(message.nguoi_gui)} có từ khóa đáng chú ý "
                       f"({', '.join(groups)}). Hãy kiểm tra trước khi làm theo.")
            desired[recipient] = Desired(content, ("kiểm tra người gửi qua kênh khác",),
                                         tuple(m.ref for m, _ in mine[-3:]), tuple(groups))
        return desired, detail

