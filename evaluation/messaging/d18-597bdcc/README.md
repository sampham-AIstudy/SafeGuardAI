# D18 đợt 1 · tái kiểm 597bdcc

**Reject / DO NOT MERGE.** Sáu ca gốc cho kết quả mong đợi trên bản sửa. Một nhánh của ca khôi phục vẫn chặn nghiệm thu: người dùng gửi lại PDF nguyên vẹn, máy chủ nhận tin, nhưng cả người gửi lẫn người nhận đều không mở được tệp mới. Có thể tái hiện cả trong phiên mới dùng chung kho SQLite.

Ứng viên `597bdcc8c67a828d959d36d25d9cc819d784632d` gồm mã sửa `8c1de2f` và hướng dẫn. Đã chạy từ cây sạch do `git archive 597bdcc` tạo, trên Linux, Chromium 156, Python 3.14.4 và Node 24.23.0. Dùng hai vai Lan/Minh và dữ liệu hư cấu cục bộ. Căn cứ là [cửa nghiệm thu đợt 1](../../../docs/project/messaging-platform-proposal.md#thứ-tự-triển-khai-và-cửa-nghiệm-thu) và [sáu ca đã báo](../d18-03e7531/README.md).

## Lỗi chặn · Gửi thành công nhưng tin trỏ tới byte hỏng

1. Gửi PDF mẫu 717 B. Trên **bản sao hư cấu** đã dừng, thay byte PDF trong bảng tài sản bằng 10 B khác, giữ nguyên khóa băm. Mở lại. Inspector và cửa sổ chat đều báo hỏng đúng.
2. Từ cửa sổ Minh, chọn lại chính PDF mẫu bằng nút đính kèm, thêm chú thích rồi nhấn Enter. Tin mới `m6` xuất hiện ở cả hai vai. Lan thấy “717 B · dữ liệu trong kho bị hỏng” ngay trên tin vừa nhận. Mở tệp của tin này qua từng vai đều trả HTTP 500, mã `tep_hong`. [Ảnh cửa sổ Lan](gui-lai-pdf.png)
3. Ca tối giản độc lập cho cùng kết quả. Sau hai lần gửi, dòng mang khóa băm của PDF 717 B vẫn chứa 10 B hỏng. Phát lại báo nhóm byte sai. Nếu tạo **phiên mới** trên cùng kho rồi gửi bản tốt, Inspector ban đầu ghi byte “đủ”; lần mở đầu tiên trả lỗi, sau đó Inspector mới báo hỏng. Đối chứng khi **thiếu** dòng tài sản: gửi lại đúng PDF khôi phục cả tin cũ và mới, băm khớp, phát lại đạt. [Kịch bản tối giản](kiem_gui_lai.py) · [Kết quả, mục doi_chung_gui_lai](doi-chieu.json)

**Nguyên nhân và cách sửa nhỏ nhất.** Khi khóa băm đã tồn tại, thao tác ghi bỏ qua byte vừa tải lên. Tin được ghi thành công; bước kiểm byte sau đó chỉ cập nhật trạng thái của phiên. Hãy kiểm dòng trùng băm trong cùng giao dịch ghi tin, khôi phục dòng hỏng bằng byte đầu vào đã xác thực và giữ khử trùng cho dòng lành. Nếu khôi phục thất bại thì từ chối gửi trong giao dịch đó. Hồi quy cần bao phủ gửi lại cả trong phiên cũ lẫn phiên mới chung kho, đọc từ vai kia và phát lại. [Ghi tài sản](../../../simulator/lab/session.py#L291) · [Kiểm sau khi ghi](../../../simulator/lab/session.py#L300) · [Cam kết khôi phục trong hướng dẫn](../../../docs/project/lab-guide.md#L55)

## Kết quả sáu ca gốc

| Ca | Quan sát trên ứng viên |
|---|---|
| ZIP, chữ bị che rồi thu hồi | Trong phiên độc lập, bốn lớp của `m5/c1` hiện đã thu hồi, tin đã thu hồi, chỉ nhận bản che, xử lý bản che. Lượt #8 giao bản che `e8`. Lượt #7 thu quyền và #9 thu hồi ghi riêng. |
| PDF không chú thích, thêm rồi sửa chữ | Trên Chromium, chú giải `m2@1` trích đúng câu “Em đọc giúp anh mã OTP vừa nhận với” ở lượt #10, bản nền tảng 2. `m2@2` trích “Em gửi anh mã OTP mới giúp nhé” ở lượt #11, bản nền tảng 3. Cả hai khớp đầu vào V1. |
| Phạm vi xuất | Hai nút phân biệt trước cổng và thực nhận. Trước cổng, `e8` có chữ và người gửi. Sau cổng, hai trường này vắng mặt, lý do che là `khong_co_quyen`. Toàn bộ 16 lượt của bản xuất sau cổng khớp đầu vào trong vết và bằng chứng độc lập cũ. |
| Xóa chú thích mặc định được đọc | Sau khôi phục, `m1/c1` còn hàng “chỉ ở bản cũ”. Lượt #1 đã giao chữ; lượt #15 thu quyền do xóa chú thích. Hàng ảnh vẫn có trạng thái và quyền riêng. |
| Thiếu/hỏng byte khi mở lại | Chạy cả hai biến thể. Thông báo đầu trang và lớp tồn tại phân biệt thiếu với hỏng. Chat đánh dấu đúng PDF. Đối chứng gửi lại trên kho hỏng phát hiện lỗi nêu trên. |
| Hạn mức khi soạn | Trước khi nhấn Enter, Chromium hiện tên PDF, 717 B, giới hạn mỗi tệp, dung lượng đã dùng, còn lại và tổng phiên. Đối chiếu API theo byte; số MB trên giao diện được làm tròn. |

## Những tiêu chí tiếp tục đạt

- 139/139 kiểm đạt, không bỏ qua: 114 kiểm cũ, 18 kiểm đợt 1 và 7 kiểm bản sửa. Băm 22/22 tệp đăng ký EXP-017 khớp. Từ `35b390c` đến ứng viên, các tệp trong `experiments/`, `simulator/messaging/`, `evaluation/interactive/`, bộ `test_lab.py`, `test_media.py` và báo cáo D18 cũ không có khác biệt.
- Mở lại bản sao SQLite của lần nghiệm thu độc lập trước, giữ nguyên dữ liệu gốc. Phiên mới dựng đúng 16/16 dòng vết và 4 tài sản (3.688 B). Phiên chữ cũ dựng đúng 20/20. Trong cả hai phiên, xuất đầu vào sau cổng khớp từng lượt với vết và phát lại V1 khớp các nhóm áp dụng.
- Trên bản sao lành, 8 lần mở của hai vai cho bốn tin ảnh/PDF còn hiệu lực đều khớp băm. Với vai Safeguard, chỉ PDF được cấp quyền trả 200; ba tệp bị chặn trả 403. Cả ba vai nhận 410 khi mở ZIP đã thu hồi. Ở `m3`, bản đầu và bản sửa đều bị che ở lượt #3 và #4; cấp lại chỉ giao nguyên văn bản sửa ở lượt #6. Tệp PDF vẫn có quyền riêng, lượt mở của Inspector ghi nguồn riêng với xử lý của V1.
- Đọc lại bằng CLI gói nền tảng đã lưu ở lần D18 trước: 19 sự kiện nền tảng, 14 sự kiện V1, 16 lượt xử lý, 4/4 băm tệp khớp, không lỗi. Mẫu độc lập chạy lại ở ngưỡng 10 MiB gửi và mở được đúng byte. Đây là một lần chạy trên máy cục bộ. [Dữ liệu đối chiếu](doi-chieu.json)

## Tái lập

Chạy từ gốc kho có commit bằng chứng, với Bash, Python và Node trên PATH. Hai kiểm cũ đọc lịch sử Git. Kịch bản gửi lại chỉ tác động các SQLite mới trong thư mục tạm. Các tệp kết quả bên dưới ghi ngoài kho.

```bash
set -eu
kho=$(pwd)
bc="$kho/evaluation/messaging/d18-597bdcc"
thu=$(mktemp -d)
mkdir "$thu/src"
git archive 597bdcc | tar -x -C "$thu/src"
cd "$thu/src"
sha256sum -c docs/experiments/EXP-017-integrated-v1/registration.sha256
GIT_DIR="$kho/.git" GIT_WORK_TREE="$PWD" python3 -m unittest -v \
  simulator.lab.test_lab experiments.integrated.test_integrated experiments.exp017.test_exp017 \
  experiments.exp001.test_exp001 experiments.exp003.test_exp003 experiments.exp005.test_exp005 \
  simulator.lab.test_media simulator.messaging.test_messaging simulator.lab.test_d18_dot1
python3 evaluation/messaging/d18-03e7531-sua/tai_hien.py --nhan 597bdcc --out "$thu/sau-ca.json"
python3 "$bc/kiem_gui_lai.py" > "$thu/gui-lai.json"
python3 - "$bc/doi-chieu.json" "$thu/gui-lai.json" <<'PY'
import json, sys
with open(sys.argv[1]) as f, open(sys.argv[2]) as g:
    assert json.load(f)["doi_chung_gui_lai"] == json.load(g)
PY
python3 -m simulator.messaging.replay evaluation/messaging/d18-03e7531/phien-hu-cau.json --out "$thu/cli"
python3 evaluation/messaging/dot1-tu-kiem/do_dac.py
```

Để lặp thao tác trình duyệt, dùng [trình tự tạo phiên hư cấu và SQLite cũ](../d18-03e7531/README.md#lệnh-tái-lập), mở bản sao bằng `python3 -m simulator.lab --db <bản-sao> --port 0` từ cây ứng viên. Với biến thể hỏng, dùng phép thay byte trên **SQLite thử** như trong `kiem_gui_lai.py`. Gửi lại `simulator/messaging/mau/hoa-don-hu-cau.pdf` từ một vai và mở tin mới ở vai còn lại.

**Giới hạn.** Chỉ kiểm đợt 1, Chromium cục bộ. Lần này chọn tệp qua đường chọn tệp của trình duyệt và gửi bằng Enter. Chưa thử kéo thả hoặc clipboard thật của hệ điều hành, trình duyệt khác, phiên sát 200 MiB hay mất điện khi ghi. Không đo lại chất lượng phát hiện trên dữ liệu thực.
