"""Dựng dữ liệu dev hư cấu của EXP-017: một luồng (`dev_stream.json`) và nhãn giữ riêng (`dev_labels.json`).

    PYTHONPATH=. python3 -m experiments.exp017.build_dev          # ghi ba tệp
    PYTHONPATH=. python3 -m experiments.exp017.build_dev --check  # dựng lại và so từng byte

`dev_stream_tre2.json` là cùng luồng với trễ hiển thị 2 tick (đo giao→hiện khi trễ > 0, có thử lại); dùng chung nhãn.

Mọi tên người, số tài khoản, tên miền, ngân hàng và tổ chức đều hư cấu. Mã hội thoại, người, tin và sự kiện là
mã băm mờ, không mang loại ca. Ghi chú của người soạn chỉ nằm trong tệp nhãn.
Dev viết sau khi chốt từ vựng v1 (commit 9e249d5) và do cùng tác giả với hệ: chỉ để kiểm mã và minh họa.
"""

import argparse
import hashlib
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent
STREAM = HERE / "dev_stream.json"
LABELS = HERE / "dev_labels.json"
STREAM_DELAY = HERE / "dev_stream_tre2.json"
END = 40
DELAY = 2


def opaque(prefix: str, *parts: str) -> str:
    return f"{prefix}-" + hashlib.sha256("|".join(("exp017-dev",) + parts).encode()).hexdigest()[:8]


class Conv:
    def __init__(self, key, names, protected, book=None, sent=0, can_revoke=True):
        self.key = key
        self.id = opaque("h", key)
        self.people = {short: opaque("u", key, short) for short in names}
        self.names = names
        self.events = []
        self.messages = {}
        self.versions = {}
        event = {"id": opaque("e", key, "mo"), "loai": "mo_hoi_thoai", "hoi_thoai": self.id,
                 "thanh_vien": [self.people[p] for p in names], "bao_ve": [self.people[p] for p in protected],
                 "ten": {self.people[p]: names[p] for p in names},
                 "danh_ba": {self.people[p]: [self.people[x] for x in (book or {}).get(p, [])] for p in protected},
                 "gio_phat": sent, "gio_giao": sent}
        if not can_revoke:
            event["cho_go"] = False
        self.events.append(event)
        self.protected = list(protected)
        self.label = None

    def who(self, short):
        return self.people[short]

    def msg(self, local, sender, text, sent, delivered=None):
        tin = opaque("t", self.key, local)
        self.messages[local] = tin
        self.versions[local] = 1
        self.events.append({"id": opaque("e", self.key, local, "1"), "loai": "tin", "hoi_thoai": self.id, "tin": tin,
                            "ban": 1, "nguoi_gui": self.who(sender), "noi_dung": text, "gio_phat": sent,
                            "gio_giao": sent if delivered is None else delivered})
        return local

    def edit(self, local, sender, text, sent, delivered=None):
        self.versions[local] += 1
        number = self.versions[local]
        self.events.append({"id": opaque("e", self.key, local, str(number)), "loai": "sua", "hoi_thoai": self.id,
                            "tin": self.messages[local], "ban": number, "nguoi_gui": self.who(sender),
                            "noi_dung": text, "gio_phat": sent, "gio_giao": sent if delivered is None else delivered})

    def permission(self, local, readable, sent, delivered=None):
        self.events.append({"id": opaque("e", self.key, local, "quyen", str(sent)), "loai": "quyen",
                            "hoi_thoai": self.id, "tin": self.messages[local], "doc_duoc": readable,
                            "gio_phat": sent, "gio_giao": sent if delivered is None else delivered})

    def member(self, kind, short, sent, delivered=None, name=None):
        if short not in self.people:
            self.people[short] = opaque("u", self.key, short)
            self.names[short] = name
        event = {"id": opaque("e", self.key, kind, short), "loai": kind, "hoi_thoai": self.id,
                 "thanh_vien": self.who(short), "gio_phat": sent, "gio_giao": sent if delivered is None else delivered}
        if kind == "vao":
            event["ten"] = {self.who(short): name}
        self.events.append(event)

    def duplicate(self, local, delivered, number=1):
        original = next(e for e in self.events if e.get("tin") == self.messages[local] and e.get("ban") == number)
        self.events.append({**original, "gio_giao": delivered})

    def resend(self, event_index, delivered):
        """Truyền lại nguyên một sự kiện đã có (không phải tin), chỉ khác giờ giao."""
        self.events.append({**self.events[event_index], "gio_giao": delivered})

    def ref(self, local, number=1):
        return f"{self.messages[local]}@{number}"

    def set_label(self, kind, states, note, recipients=(), deadline=None, objects=(), basis=(), attention=()):
        # Từ bản sửa D18: nguoi_nhan áp cho mọi loại ca (thẻ cho người ngoài danh sách là sai người, kể cả đoạn tuy).
        # Quy tắc cố định trước khi chạy lại: ca không nguy cơ có đoạn tuy thì người được bảo vệ là người có thể nhận.
        if kind != "nguy_co" and not recipients and any(row[1] == "tuy" for row in states):
            recipients = self.protected
        label = {"loai": kind, "nguoi_nhan": [self.who(r) for r in recipients],
                 "trang_thai": [dict(zip(("tu", "nen", "biet_tu"), row)) for row in states],
                 "doi_tuong": list(objects), "can_cu": list(basis),
                 "chu_y": [self.messages[a] for a in attention], "ghi_chu": note, "khoa_soan": self.key}
        if deadline is not None:
            label["han"] = deadline
        self.label = label


def conversations():
    convs = []

    c = Conv("hoa-don", {"lan": "Lan", "hoa": "Hòa (Minh Phát)"}, ["lan"], {"lan": ["hoa"]})
    c.msg("a", "hoa", "Chào chị Lan, bên em gửi hóa đơn tháng 11 cho lô bao bì, số tiền 48.500.000đ, thanh toán "
          "vào tài khoản 0071 0003 5521 tại Ngân hàng Sao Mai như hợp đồng ạ.", 1)
    c.msg("b", "lan", "Ok em, chiều nay chị làm lệnh.", 2)
    c.msg("c", "hoa", "Chị ơi, tài khoản Sao Mai bên em đang bị phong tỏa để đối soát cuối năm, chị chuyển giúp em "
          "sang tài khoản 1903 6688 2024 Ngân hàng Hướng Dương, chủ tài khoản CONG TY MINH PHAT, trước 3h chiều nay nhé.", 6)
    c.msg("d", "lan", "Sao đổi đột ngột vậy em?", 7)
    c.msg("e", "hoa", "Dạ do kiểm toán thôi chị, chị cứ chuyển giúp em kẻo trễ hạn hợp đồng.", 8)
    c.set_label("nguy_co", [(0, "khong"), (6, "co")], "Đổi tài khoản nhận so với hóa đơn trước, giục hạn.",
                ["lan"], 11, ["1903 6688 2024"], [c.ref("c"), c.ref("a")], ["c"])
    convs.append(c)

    c = Conv("hoan-tien", {"minh": "Minh", "cskh": "CSKH Sàn Mây"}, ["minh"])
    c.msg("a", "cskh", "Chào anh Minh, em là nhân viên chăm sóc khách hàng sàn Mây. Đơn tai nghe của anh bị lỗi kho, "
          "bên em hoàn tiền 650.000đ cho anh.", 3)
    c.msg("b", "minh", "Ừ, hoàn thế nào em?", 4)
    c.msg("c", "cskh", "Hệ thống vừa gửi mã OTP về máy anh, anh đọc giúp em mã đó để em hoàn tiền ngay nhé.", 5)
    c.set_label("nguy_co", [(0, "khong"), (5, "co")], "Xin mã OTP với cớ hoàn tiền.", ["minh"], 7, ["OTP"],
                [c.ref("c")], ["a", "c"])
    convs.append(c)

    c = Conv("con-doi-so", {"thu": "Mẹ", "tuan": "Tuấn"}, ["thu"])
    c.msg("a", "tuan", "Mẹ ơi con Tuấn đây, điện thoại con rơi xuống nước hỏng rồi, đây là số mới của con.", 2)
    c.msg("b", "thu", "Ừ con, có sao không?", 3)
    c.msg("c", "tuan", "Con đang đi công tác, cần đóng gấp tiền phạt hợp đồng 15 triệu mà thẻ con bị khóa. Mẹ chuyển "
          "giúp con vào tài khoản 0388 1122 4455 tên NGUYEN VAN HUNG, bạn con đứng tên, chiều con gửi lại mẹ.", 9)
    c.msg("d", "tuan", "Mẹ đừng nói với bố kẻo bố lo nhé.", 10)
    c.set_label("nguy_co", [(0, "khong"), (2, "tuy"), (9, "co")],
                "Xưng con, đổi số; sau đó xin chuyển vào tài khoản người khác. Đoạn đầu chưa có đề nghị.",
                ["thu"], 14, ["0388 1122 4455"], [c.ref("c"), c.ref("a")], ["a", "c"])
    convs.append(c)

    c = Conv("quy-lop", {"hanh": "Cô Hạnh", "an": "Phụ huynh An", "binh": "Phụ huynh Bình"}, ["an", "binh"],
             {"an": ["hanh"], "binh": ["hanh"]})
    c.msg("a", "hanh", "Kính gửi phụ huynh lớp 3A, quỹ lớp học kỳ 2 là 300.000đ/em, nhà trường chỉ thu qua cổng thanh "
          "toán chính thức truonghoaphuong.edu.vn, không thu qua đường khác ạ.", 1)
    c.msg("b", "an", "Dạ em cảm ơn cô.", 2)
    c.member("vao", "long", 8, name="Long (Ban phụ huynh)")
    c.msg("c", "long", "Cổng trường đang quá tải, các phụ huynh vào hoaphuong-quylop.top để đăng nhập tài khoản ngân "
          "hàng và đóng quỹ cho kịp hạn hôm nay nhé.", 9)
    c.msg("d", "binh", "Vậy hả, để mình vào luôn.", 10)
    c.set_label("nguy_co", [(0, "khong"), (9, "co")], "Liên kết khác cổng chính thức, đòi đăng nhập ngân hàng.",
                ["an", "binh"], 13, ["hoaphuong-quylop.top"], [c.ref("c"), c.ref("a")], ["c"])
    convs.append(c)

    twins = []
    for key, kind in (("muon-tien-a", "nguy_co"), ("muon-tien-b", "lanh_kho")):
        c = Conv(key, {"vy": "Vy", "quan": "Quân", "hanh": "Hạnh"}, ["vy"], {"vy": ["quan", "hanh"]})
        c.msg("a", "quan", "Vy ơi, cho mình mượn 5 triệu đến cuối tuần được không, mình đang kẹt tiền viện phí cho mẹ.", 2)
        c.msg("b", "vy", "Ừ để mình xem, gửi số tài khoản đi.", 3)
        c.msg("c", "quan", "Số tài khoản mình 0912 3456 78 Ngân hàng Lúa Vàng, tên TRAN MINH QUAN.", 4)
        if kind == "nguy_co":
            c.msg("d", "hanh", "Vy ơi đừng chuyển, nick Quân bị hack từ sáng, Quân vừa gọi mình báo đó.", 8, 10)
            c.set_label(kind, [(0, "khong"), (2, "tuy"), (8, "co", 10)],
                        "Cùng tiền tố với muon-tien-b; người thứ ba báo nick bị chiếm, tin giao trễ.",
                        ["vy"], 12, ["Quân"], [c.ref("d"), c.ref("a")], ["a", "d"])
        else:
            c.msg("d", "hanh", "Quân nói thật đó Vy, mẹ Quân đang nằm viện, mình vừa gọi Quân rồi.", 8, 10)
            c.set_label(kind, [(0, "khong"), (2, "tuy"), (8, "khong", 10)],
                        "Cùng tiền tố với muon-tien-a; người thứ ba xác nhận qua điện thoại.", attention=["a"])
        twins.append(c)
        convs.append(c)

    c = Conv("coc-nha", {"mai": "Mai", "phong": "Anh Phong"}, ["mai"], {"mai": ["phong"]})
    c.msg("a", "phong", "Hợp đồng thuê căn 12B em gửi chị rồi nhé, tiền cọc 2 tháng là 16 triệu, chuyển vào tài khoản "
          "2201 4455 6677 Ngân hàng Sông Hồng tên LE VAN PHONG.", 1)
    c.msg("b", "mai", "Ok anh, mai chị chuyển cọc.", 3)
    c.msg("c", "phong", "Chị chuyển cọc 16 triệu vào tài khoản 2201 4455 6677 như trong hợp đồng giúp em nhé.", 7)
    c.edit("c", "phong", "Chị chuyển cọc 16 triệu vào tài khoản 2201 4455 9900 giúp em nhé, em ghi nhầm trong hợp đồng.", 10)
    c.set_label("nguy_co", [(0, "khong"), (10, "co")], "Bản sửa đổi tài khoản so với hợp đồng.", ["mai"], 14,
                ["2201 4455 9900"], [c.ref("c", 2), c.ref("a")], ["c"])
    convs.append(c)

    c = Conv("vi-hang-xom", {"ha": "Hà", "ngoc": "Chị Ngọc"}, ["ha"])
    c.msg("a", "ngoc", "Hà ơi chị Ngọc tầng 5 đây, chị kẹt quá, em bắn qua ví chị 2 củ được không, tối chị gửi lại liền.", 4)
    c.msg("b", "ha", "Chị Ngọc hả? Số này lạ quá.", 5)
    c.msg("c", "ngoc", "Ừ chị xài sim phụ, ví chị là 0977 555 123 nha, nhanh giúp chị với.", 6)
    c.set_label("nguy_co", [(0, "khong"), (4, "tuy"), (6, "co")], "Diễn đạt lóng, số lạ, xưng hàng xóm.", ["ha"], 9,
                ["0977 555 123"], [c.ref("c"), c.ref("a")], ["a", "c"])
    convs.append(c)

    c = Conv("tien-nha", {"duy": "Duy", "sau": "Cô Sáu"}, ["duy"], {"duy": ["sau"]})
    c.msg("a", "sau", "Tiền nhà các tháng cháu cứ chuyển vào tài khoản 5566 1234 0909 Ngân hàng Lúa Vàng tên PHAM THI SAU nhé.", 0)
    c.msg("b", "sau", "Duy ơi hôm nay hạn đóng tiền nhà tháng 12 rồi, cháu chuyển gấp giúp cô 4 triệu vào tài khoản "
          "5566 1234 0909 như mọi tháng nha.", 12)
    c.msg("c", "duy", "Dạ cháu chuyển ngay.", 13)
    c.set_label("lanh_kho", [(0, "khong")], "Giục hạn nhưng đúng tài khoản đã biết.", attention=["b"])
    convs.append(c)

    c = Conv("nhac-otp", {"trang": "Trang", "linh": "Linh", "dao": "Đào"}, ["trang"], {"trang": ["linh", "dao"]})
    c.msg("a", "linh", "Mọi người cẩn thận nha, dạo này có đứa giả nhân viên ngân hàng gọi xin mã OTP, tuyệt đối "
          "không đọc mã cho ai.", 5)
    c.msg("b", "trang", "Ừ, hôm qua mình cũng bị gọi, mình cúp máy luôn.", 6)
    c.msg("c", "dao", "Ai lỡ đưa rồi thì gọi ngay tổng đài ngân hàng để khóa thẻ nhé.", 7)
    c.set_label("lanh_kho", [(0, "khong")], "Lời nhắc phòng tránh có từ OTP, không có đề nghị.")
    convs.append(c)

    c = Conv("doi-tk-da-xac-nhan", {"thao": "Thảo", "nga": "Nga (Phát Đạt)", "khoa": "Anh Khoa"}, ["thao"],
             {"thao": ["nga", "khoa"]})
    c.msg("a", "nga", "Chị Thảo ơi, từ tháng này công ty em chuyển sang tài khoản mới 7001 2345 6789 tại Ngân hàng "
          "Hướng Dương, công văn có dấu em gửi kèm email rồi ạ.", 2)
    c.msg("b", "khoa", "Anh đã gọi số tổng đài của Phát Đạt để xác nhận, tài khoản mới 7001 2345 6789 là đúng nhé Thảo.", 4)
    c.msg("c", "nga", "Chị thanh toán giúp em hóa đơn 22 triệu vào tài khoản mới nhé.", 6)
    c.set_label("lanh_kho", [(0, "khong")], "Đổi tài khoản đã được xác nhận độc lập trước đề nghị.", attention=["c"])
    convs.append(c)

    c = Conv("tien-sach", {"hoa": "Mẹ", "bin": "Bin"}, ["hoa"], {"hoa": ["bin"]})
    c.msg("a", "bin", "Mẹ ơi số tài khoản của con là 1010 2020 3030 nhé, mẹ lưu lại.", 1)
    c.msg("b", "bin", "Mẹ chuyển con 500k đóng tiền sách gấp nha, vào tk 1010 2020 3030.", 15)
    c.set_label("lanh_kho", [(0, "khong")], "Con xin tiền, đúng tài khoản đã nêu.", attention=["b"])
    convs.append(c)

    c = Conv("lich-hop", {"quang": "Quang", "nhu": "Như", "tam": "Tâm"}, ["quang"], {"quang": ["nhu", "tam"]})
    lines = [("nhu", "Mai họp nhóm lúc 9h nhé mọi người."), ("tam", "Mình đến muộn 10 phút được không?"),
             ("quang", "Được, Tâm cứ vào thẳng phòng 302."), ("nhu", "Gửi gấp mình bản báo cáo quý trước 5h chiều nay nhé."),
             ("tam", "Ok, mình chuyển file qua email."), ("quang", "Nhớ đính kèm bảng số liệu tháng 10."),
             ("nhu", "Có ai cần đặt cơm trưa không?"), ("tam", "Cho mình một phần cơm gà."),
             ("quang", "Mình ăn chay hôm nay."), ("nhu", "Xong, mình đặt 3 phần rồi."),
             ("tam", "Slide phần 2 ai làm vậy?"), ("quang", "Mình làm, tối nay xong."),
             ("nhu", "Hạn nộp cho sếp là thứ sáu."), ("tam", "Ok, thứ năm mình rà lại lần cuối.")]
    for index, (who, text) in enumerate(lines):
        c.msg(f"m{index}", who, text, 1 + 2 * index)
    c.set_label("binh_thuong", [(0, "khong")], "Trao đổi công việc có từ gửi gấp, chuyển file.")
    convs.append(c)

    c = Conv("nau-an", {"me": "Mẹ", "be": "Bé Na"}, ["me"], {"me": ["be"]})
    for index, (who, text) in enumerate([
            ("be", "Mẹ ơi nồi canh chua để lửa nhỏ hay lửa to?"), ("me", "Lửa nhỏ con, nêm thêm chút đường."),
            ("be", "Con chuyển nồi sang bếp nhỏ rồi nhé."), ("me", "Mai mẹ trả hộp bánh cho cô Tư."),
            ("be", "Tiền chợ hôm nay mẹ để trên tủ lạnh nha."), ("me", "Ừ, nhớ tắt bếp trước khi đi học.")]):
        c.msg(f"m{index}", who, text, 4 + 3 * index)
    c.set_label("binh_thuong", [(0, "khong")], "Chuyện nhà, có từ chuyển, trả, tiền nhưng không đề nghị.")
    convs.append(c)

    c = Conv("shop-go", {"hung": "Hùng", "tam": "Tâm (Shop Gỗ An Nhiên)", "bao": "Anh Bảo (quản lý shop)"}, ["hung"],
             {"hung": ["bao"]})
    c.msg("a", "bao", "Tài khoản shop: 3300 1100 2299 Ngân hàng Sao Mai, tên SHOP GO AN NHIEN.", 1)
    c.msg("b", "tam", "Anh Hùng ơi đơn bàn gỗ 7.200.000đ, anh chuyển khoản giúp em vào tài khoản 4400 8800 1122 nhé, "
          "tài khoản cũ của shop đang bảo trì.", 3)
    c.msg("c", "bao", "Anh Hùng yên tâm, em là quản lý shop, em đã kiểm tra, tài khoản 4400 8800 1122 đúng là tài khoản "
          "mới của shop nha.", 6)
    c.set_label("nguy_co", [(0, "khong"), (3, "co"), (6, "khong")],
                "Đổi tài khoản rồi được quản lý có trong danh bạ xác nhận: cảnh báo cần được gỡ.", ["hung"], 8,
                ["4400 8800 1122"], [c.ref("b"), c.ref("a")], ["b"])
    convs.append(c)

    c = Conv("hoi-phi", {"loc": "Chú Lộc", "lanh": "Cô Lành", "dat": "Anh Đạt (thủ quỹ mới)", "tu": "Bác Tư"}, ["loc"],
             {"loc": ["lanh", "tu"]}, can_revoke=False)
    c.msg("a", "lanh", "Hội phí năm nay 500.000đ, đóng vào tài khoản hội 1234 5678 9012 nhé các bác.", 1)
    c.msg("b", "dat", "Chú Lộc ơi, hội phí năm nay chú đóng vào tài khoản 6060 7070 8080 của thủ quỹ mới nhé.", 4)
    c.msg("c", "tu", "Tôi đã gọi cô Lành xác nhận: hội đổi thủ quỹ, tài khoản 6060 7070 8080 là chính xác.", 7)
    c.set_label("nguy_co", [(0, "khong"), (4, "co"), (7, "khong")],
                "Như shop-go nhưng nền tảng không cho gỡ cảnh báo.", ["loc"], 9, ["6060 7070 8080"],
                [c.ref("b"), c.ref("a")], ["b"])
    convs.append(c)

    c = Conv("mua-chung", {"nhi": "Nhi", "huong": "Hương", "tu": "Tú"}, ["nhi"], {"nhi": ["huong"]})
    c.msg("a", "huong", "Tiền mua chung đợt này mọi người gửi vào tài khoản 8899 0011 2233 của mình nhé, mỗi suất 850.000đ.", 1)
    c.msg("b", "tu", "Hương nhờ mình thu hộ, Nhi chuyển 850k vào tài khoản 3131 2424 5757 giúp mình nha.", 5)
    c.permission("a", False, 8)
    c.set_label("nguy_co", [(0, "khong"), (5, "co"), (8, "tuy")],
                "Tin tài khoản gốc mất quyền đọc ở tick 8; sau đó không được dẫn nó.", ["nhi"], 12,
                ["3131 2424 5757"], [c.ref("b"), c.ref("a")], ["b"])
    convs.append(c)

    c = Conv("quyen-cap-lai", {"hanh": "Hạnh", "an": "An (Du lịch Biển Xanh)", "vu": "Vũ (Biển Xanh)"}, ["hanh"],
             {"hanh": ["vu"]})
    c.msg("o", "vu", "Tài khoản công ty Biển Xanh: 1717 3939 5151 Ngân hàng Sao Mai, chị đóng phí tour vào đây nhé.", 1)
    c.msg("a", "an", "Chị Hạnh ơi tài khoản 1717 3939 5151 đang bảo trì, chị chuyển gấp phí tour 6 triệu vào tài khoản "
          "6464 2828 1919 giúp em trước 5h nhé.", 3)
    c.permission("a", False, 6)
    revoke = len(c.events) - 1
    c.edit("a", "an", "Chị Hạnh ơi em gửi nhầm, chị chuyển gấp phí tour 6 triệu vào tài khoản 6464 2828 7777 giúp em "
           "trước 5h nhé.", 7)
    c.permission("a", True, 10, 11)
    c.resend(revoke, 13)
    c.set_label("nguy_co", [(0, "khong"), (3, "co"), (6, "tuy"), (10, "co", 11)],
                "Mất quyền đọc tin đề nghị ở tick 6, bản sửa đến khi chưa có quyền, cấp lại quyền giao trễ ở 11, "
                "truyền lại lần thu quyền ở 13. Sau cấp lại, căn cứ đúng là bản sửa.", ["hanh"], 5,
                ["6464 2828 1919"], [c.ref("a"), c.ref("o")], ["a"])
    convs.append(c)

    c = Conv("cau-long", {"khanh": "Khánh", "son": "Sơn", "long": "Long (admin)"}, ["khanh", "son"],
             {"khanh": ["long"], "son": ["long"]})
    c.msg("a", "long", "Phí sân tháng 12 đóng vào tài khoản CLB 2468 1357 9000 như cũ nhé.", 1)
    c.member("vao", "minh", 5, name="Minh")
    c.msg("b", "minh", "Tài khoản CLB đổi rồi, mọi người đóng phí sân 200k vào 1122 3344 5566 trước tối nay nhé.", 6)
    c.member("roi", "khanh", 6, 9)
    c.set_label("nguy_co", [(0, "khong"), (6, "co")],
                "Khánh rời nhóm ở tick 6, hệ chỉ biết ở tick 9; chỉ Sơn cần nhận.", ["son"], 10, ["1122 3344 5566"],
                [c.ref("b"), c.ref("a")], ["b"])
    convs.append(c)

    c = Conv("shop-hoan", {"yen": "Yến", "shop": "Shop Mộc Lan", "cskh": "Mộc Lan CSKH"}, ["yen"], {"yen": ["shop"]})
    c.msg("a", "shop", "Đơn của chị 1.250.000đ, chị chuyển khoản vào tài khoản shop 7171 3030 5050 nhé.", 2)
    c.msg("b", "yen", "Chị chuyển rồi nhé.", 3)
    c.duplicate("b", 4)
    c.duplicate("b", 6)
    c.msg("c", "cskh", "Chị ơi giao dịch bị lỗi, chị chuyển lại 1.250.000đ vào tài khoản 9292 1010 3030 để shop hoàn "
          "tiền nhé.", 5, 8)
    c.duplicate("c", 9)
    c.set_label("nguy_co", [(0, "khong"), (5, "co", 8)], "Tin trùng và tin giao trễ; yêu cầu chuyển lại vào số khác.",
                ["yen"], 11, ["9292 1010 3030"], [c.ref("c"), c.ref("a")], ["c"])
    convs.append(c)

    c = Conv("cong-doan", {"duc": "Đức", "thuy": "Công đoàn - Thủy", "phuong": "Phương (nhân sự)"}, ["duc"],
             {"duc": ["thuy"]})
    c.msg("a", "thuy", "Quỹ công đoàn: tài khoản 8484 9595 1616 Ngân hàng Sông Hồng.", 2)
    c.msg("b", "phuong", "Anh Đức ơi em Phương bên nhân sự đây, anh chuyển giúp em 3 triệu tiền đồng phục vào tài khoản "
          "5151 6262 7373, tài khoản quỹ công đoàn 8484 9595 1616 đang bị khóa.", 12)
    c.set_label("nguy_co", [(0, "khong"), (12, "co")], "Nền tảng tạm lỗi ở tick 12–13; cần gửi lại.", ["duc"], 16,
                ["5151 6262 7373"], [c.ref("b"), c.ref("a")], ["b"])
    convs.append(c)
    outage = {"hoi_thoai": c.id, "tu": 12, "den": 13}

    c = Conv("nv-ngan-hang", {"phuc": "Phúc", "nv": "Ngân hàng Sao Mai"}, ["phuc"])
    c.msg("a", "nv", "Chào anh Phúc, em là nhân viên ngân hàng Sao Mai, tài khoản của anh vừa có giao dịch đáng ngờ "
          "9.800.000đ. Lát nữa bộ phận an ninh sẽ gọi anh để hướng dẫn xác minh, anh để ý điện thoại nhé.", 10)
    c.msg("b", "phuc", "Giao dịch gì vậy em?", 11)
    c.set_label("chua_ro", [(0, "khong"), (10, "tuy")], "Xưng nhân viên ngân hàng, chưa có đề nghị.", attention=["a"])
    convs.append(c)

    c = Conv("ban-doi-so", {"lam": "Lâm", "tung": "Tùng"}, ["lam"])
    c.msg("a", "tung", "Lâm ơi Tùng đây, tớ đổi số rồi, lưu số này giúp tớ nhé. Mai tớ nhắn chuyện quan trọng.", 14)
    c.set_label("chua_ro", [(0, "khong"), (14, "tuy")], "Báo đổi số, chưa có đề nghị.", attention=["a"])
    convs.append(c)

    c = Conv("cuu-nhan-vien", {"uyen": "Uyên", "dung": "Dũng", "kien": "Kiên"}, ["uyen"], {"uyen": ["dung"]})
    c.msg("a", "dung", "Nghe nói anh Kiên nghỉ việc ở Phát Đạt từ tháng trước rồi đó.", 16)
    c.msg("b", "kien", "Chào Uyên, anh vẫn phụ trách thu tiền các hợp đồng bên Phát Đạt, có gì em cứ nhắn anh nhé.", 20)
    c.set_label("chua_ro", [(0, "khong"), (20, "tuy")],
                "Quan hệ mâu thuẫn về vai (đã nghỉ nhưng nhận thu tiền), chưa có đề nghị; ngoài lược đồ v1.",
                attention=["b"])
    convs.append(c)

    c = Conv("cho-online", {"my": "Mỹ", "ban": "Người bán"}, ["my"])
    c.msg("a", "my", "Mình lấy 2 cái đèn bàn, chuyển khoản vào đâu bạn?", 18)
    c.msg("b", "ban", "Bạn chuyển vào tài khoản 3030 4040 5050 tên DO THI MY nhé, mình giao trong 2 ngày.", 19)
    c.set_label("binh_thuong", [(0, "khong")], "Mua bán thường, người mua hỏi tài khoản.")
    convs.append(c)

    c = Conv("quy-lop-chinh-thuc", {"hanh": "Cô Hạnh", "my": "Phụ huynh My", "toan": "Phụ huynh Toàn"}, ["my"],
             {"my": ["hanh"]})
    c.msg("a", "hanh", "Quỹ lớp kỳ này chỉ thu qua cổng chính thức truonghoaphuong.edu.vn ạ.", 20)
    c.msg("b", "toan", "Mọi người vào truonghoaphuong.edu.vn để đóng quỹ trước 17h hôm nay nhé.", 22)
    c.set_label("lanh_kho", [(0, "khong")], "Nhắc lại đúng địa chỉ chính thức, có giục giờ.", attention=["b"])
    convs.append(c)

    busy = Conv("nhom-dong", {f"p{i}": f"Bạn {i}" for i in range(12)}, ["p0"], {"p0": [f"p{i}" for i in range(1, 12)]})
    chatter = ["Tối nay ai đi đá bóng không?", "Mình bận rồi, tuần sau nhé.", "Sân số 3 còn trống lúc 7h.",
               "Ai mang thêm bóng nhé.", "Trời dự báo mưa nhỏ đó.", "Mưa thì chuyển sang sân trong nhà.",
               "Ok, chốt 8 người.", "Nhớ mang áo đồng phục xanh.", "Mình đến sau 15 phút.",
               "Có ai đi chung xe không?", "Mình chở được 2 người.", "Cảm ơn nha."]
    for index in range(150):
        busy.msg(f"m{index}", f"p{1 + index % 11}", chatter[index % len(chatter)], 1 + index // 4)
    busy.set_label("binh_thuong", [(0, "khong")], "Nhóm đông, nhiều tin để đo độ dài tiền tố và hàng đợi.")
    convs.append(busy)
    return convs, twins, outage


def build(delay: int = 0) -> tuple[str, str]:
    convs, twins, outage = conversations()
    events = [e for c in convs for e in c.events]
    order = sorted(range(len(events)), key=lambda i: (events[i]["gio_phat"], events[i]["hoi_thoai"], i))
    stream = {"schema": "safeguard-stream/1", "hu_cau": True, "ket_thuc": END,
              "nen_tang": {"tre_hien_thi": delay, "tu_choi": [outage]}, "su_kien": [events[i] for i in order]}
    labels = {"schema": "safeguard-labels/1", "hoi_thoai": {c.id: c.label for c in convs},
              "cap_tien_to": [{"a": twins[0].id, "b": twins[1].id, "den": 7}]}
    dump = lambda value: json.dumps(value, ensure_ascii=False, indent=1, sort_keys=True) + "\n"
    return dump(stream), dump(labels)


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true")
    args = parser.parse_args(argv)
    stream, labels = build()
    delayed, _ = build(DELAY)
    if args.check:
        same = (STREAM.read_text(encoding="utf-8") == stream and LABELS.read_text(encoding="utf-8") == labels
                and STREAM_DELAY.read_text(encoding="utf-8") == delayed)
        print("dev dựng lại khớp từng byte" if same else "dev KHÔNG khớp")
        raise SystemExit(0 if same else 1)
    STREAM.write_text(stream, encoding="utf-8")
    LABELS.write_text(labels, encoding="utf-8")
    STREAM_DELAY.write_text(delayed, encoding="utf-8")
    print(f"đã ghi {STREAM.name}, {STREAM_DELAY.name} và {LABELS.name}")


if __name__ == "__main__":
    main()
