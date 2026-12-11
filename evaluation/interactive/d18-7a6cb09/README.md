# Nghiệm thu D18 của Safeguard Lab tại 7a6cb09

**Chấp nhận bàn giao Lab để sử dụng cục bộ theo D37. OK TO MERGE (accept).** Đã kiểm commit `7a6cb099e07c8a01ff3100a5836304e31258e358`, cha `d61fa43`. Lỗi cuối ở bảng lịch sử thẻ đã được sửa. Không còn lỗi chặn trong các tiêu chí nghiệm thu đã kiểm. [Hướng dẫn khởi chạy và dùng Lab](../../../docs/project/lab-guide.md) · [Tiêu chí D37](../../../docs/project/interactive-messaging.md#nghiệm-thu-qua-giao-diện)

## Cùng lượt #5 trước, tại và sau nhịp 10

Đã trích cây mã từ Git và dùng lại đầu phiên ở lần kiểm trước. Trong Chromium, mở rồi đóng hẳn tab Bút trước khi máy chủ tạo thẻ. Giữ lựa chọn thủ công ở lượt #5, nơi Mây sửa đích từ 29295858 thành 29295757. Sau mỗi nhịp từ 7 đến 12, đọc bảng đã vẽ trên trang, ô kết quả lệnh và trạng thái thẻ trực tiếp từ bộ máy Lab. Số ở đầu trang là nhịp **đang mở**, lớn hơn nhịp vừa xử lý một đơn vị.

| Nhịp đã xử lý | Máy chủ giữ cho Bút | Hàng nhịp 10 trong Chromium |
|---|---|---|
| 7, 8, 9 | Bản 1, lệnh #0, đích 29295858. Lệnh #1 chờ nhịp 10. | Chưa có hàng. Ô kết quả vẫn ghi “chờ áp dụng ở nhịp 10” và dưới bảng có lịch dự kiến. [Ảnh tại nhịp 7](nhip-07.png) |
| 10 | Lệnh #1 vừa áp bản 2, đích 29295757. | Hàng xuất hiện lần đầu với lệnh #1 và đích 29295757. Lịch dự kiến biến mất. [Ảnh tại nhịp 10](nhip-10.png) |
| 11, 12 | Bản 2 giữ nguyên, kể cả sau lần từ chối gỡ ở nhịp 12. | Cùng hàng vẫn là lệnh #1 và đích 29295757, trong khi hàng nhịp 7 vẫn mang đích cũ. [Ảnh tại nhịp 12](nhip-12.png) |

Cả sáu mẫu đều khớp. Mây không có thẻ. Bút chưa xác nhận vẽ trong cả sáu mẫu. Khi mở lại tab Bút sau nhịp 12, cửa sổ hiển thị bản 2. API chỉ có mốc vẽ cho #1 (1796981858314902049 ns), đánh dấu xác nhận đến sau lần từ chối gỡ. Bảng bổ sung giờ xác nhận cho đúng lệnh mà vẫn giữ nguyên đích và lệnh nguồn ở hàng nhịp 10. [Dữ liệu đọc từ Chromium](chromium.tsv) · [Dữ liệu đọc từ máy chủ](may-chu.json)

## Các tiêu chí D37 còn lại

Diff giữa `d61fa43` và bản sửa có năm tệp. Hai tệp mã chạy của Inspector thay đổi phần dựng bảng và lịch dự kiến. Ba tệp còn lại là chương trình kiểm bằng Node, bộ kiểm Lab và hướng dẫn. Mã máy chủ, quyền theo vai, lưu SQLite, phát lại, xử lý V1, dữ liệu đăng ký và thư mục bằng chứng cũ đều giữ nguyên.

| Phần nghiệm thu | Căn cứ trên bản bàn giao |
|---|---|
| Tương đương Simulator và vòng đời thẻ | Chạy lại phép so độc lập với Simulator `a67b8a5` cho cả V1 và hệ im lặng. Cả bốn phiên khớp đầu vào, quyết định, lệnh và thẻ hai vai theo từng nhịp. V1 lần lượt khớp 17 lượt/7 lệnh/28 nhịp (Phòng vẽ), 17/5/408, 20/7/493 và 13/5/20 (ba phiên trình duyệt đã lưu). Hệ im lặng khớp 15, 17, 20 và 13 lượt, mỗi phiên 0 lệnh. |
| Hai vai, quyền, trạng thái thẻ, sửa/thu hồi | Bộ kiểm HTTP, kiểm chuyển trạng thái và kiểm tab đóng chạy đạt trên bản sửa. Quan sát lần này xác nhận lại đúng phiên bản ở cửa sổ Bút. Các thao tác gửi/sửa/thu hồi trực tiếp trên hai vai, quyền, từ chối gỡ và xác nhận muộn có bằng chứng ở [lần kiểm trước](../d18-dc7d10c/README.md) và [phiên trình duyệt dài hơn](../d18-ab93893/README.md). |
| Đầu vào thực nhận và chọn lượt | Chạy cả sáu hồi quy Inspector, gồm bản che, tự chọn, chọn tay và lọc rỗng, tất cả đạt. Phần dựng khung đầu vào và chọn chi tiết ngoài bảng lịch sử không đổi. [Ảnh lọc rỗng và cách tái hiện](../d18-dc7d10c/README.md) |
| SQLite và phát lại | Bộ kiểm đóng/mở, bảo toàn bản gốc và đổi hệ phát lại chạy đạt. Phép kiểm đồng hồ độc lập giữ mốc giao 1 giây ở cả hai lần gửi, kể cả khi khôi phục ở giây 101. Các bảng và sáu nhóm dữ liệu đã được so trước/sau khi khởi động lại trong [lần kiểm trước](../d18-dc7d10c/mo-lai.json). |
| Khởi chạy, hồi quy và băm | Lệnh khởi chạy Lab từ bản trích sạch trả trang đầu HTTP 200. Python 3.14.4, Node 24.23.0. Cả **114 kiểm thử đạt**, không bỏ qua. Chạy riêng sáu kiểm Inspector cũng đạt. **22/22 băm EXP-017 khớp**, gồm mã V1. Hướng dẫn có lệnh kiểm, yêu cầu Node và cách cung cấp lịch sử cho hai kiểm cũ. |

## Tái lập

Từ gốc kho có lịch sử Git và thư mục bằng chứng này. Các lệnh chạy Lab bằng mã trích từ đúng commit. Phép so Simulator dùng lại chương trình độc lập cũ với biến phiên bản Lab trỏ tới bản bàn giao.

```sh
kho="$PWD"
kiem="$kho/evaluation/interactive/d18-7a6cb09"
lab=$(mktemp -d)
git archive 7a6cb099e07c8a01ff3100a5836304e31258e358 | tar -x -C "$lab"
git diff --name-status d61fa43 7a6cb09
node --version
(cd "$lab" && sha256sum -c docs/experiments/EXP-017-integrated-v1/registration.sha256)
(cd "$lab" && GIT_DIR="$kho/.git" GIT_WORK_TREE="$lab" python3 -m unittest \
    simulator.lab.test_lab experiments.integrated.test_integrated experiments.exp017.test_exp017 \
    experiments.exp001.test_exp001 experiments.exp003.test_exp003 experiments.exp005.test_exp005)
(cd "$lab" && python3 -m unittest -v simulator.lab.test_lab.InspectorViews \
    simulator.lab.test_lab.ClosedTabAndEmptyFilter simulator.lab.test_lab.ScreenHistoryClock)
(cd "$lab" && PYTHONPATH=. python3 evaluation/interactive/d18-8818b37/hen_sau_khoi_phuc.py)
python3 - <<'PY'
import runpy
check = runpy.run_path("evaluation/interactive/d18-dc7d10c/doi_chieu.py")
check["prior"].LAB = "7a6cb099e07c8a01ff3100a5836304e31258e358"
check["run"]()
PY
(cd "$lab" && PYTHONPATH=. python3 "$kiem/dung_nhip.py" "$lab/kiem-moi.sqlite3")
```

Mở địa chỉ cục bộ do lệnh cuối in ra. Mở tab Bút rồi đóng lại. Nhấn Enter để chạy đến hết nhịp 7. Bấm lượt #5 để giữ lựa chọn, cuộn đến bảng “Thẻ máy chủ giữ cho từng người theo thời điểm”. Mỗi lần nhấn Enter, đợi số nhịp mở ở đầu trang tăng rồi đọc lại cùng bảng. So với bản ghi JSON mà chương trình in sau mỗi nhịp. Sau khi đọc xong nhịp 12, mở lại tab Bút để xem bản 2, rồi nhấn Enter để dừng. Khi dùng Lab bình thường, chạy `python3 -m simulator.lab` từ gốc kho. [Các bước tự thử](../../../docs/project/lab-guide.md)

**Giới hạn.** Nghiệm thu cho Lab cục bộ, CPU và dữ liệu hư cấu. Lần này dùng đồng hồ điều khiển để đọc đúng biên nhịp, không đo độ trễ thực. Các đường giao diện SQLite, phát lại và lọc rỗng sử dụng bằng chứng Chromium trước đó cùng hồi quy trên bản mới. Chưa kiểm trình duyệt khác, phiên nhiều giờ, mất điện giữa giao dịch, người dùng thực sự đọc thẻ hoặc chất lượng phát hiện trong thực tế.
