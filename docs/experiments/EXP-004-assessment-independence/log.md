# Nhật ký EXP-004

## Khóa nguyên mẫu trước khi nhận tập ẩn

SHA-256 mã khóa: `6f81dd9bb9ce9a1d0c59cd8c018afaec7ffc35a6c18876ea7af06e67b7109e8d`

Kế hoạch: `54012ce3a35ee7dd6366fe65357a640bd8b760dc`

Chốt tập ẩn: `21400b4dfe17065f272afea40f3835cc700b9882`

SHA-256 manifest: `66dd6d181fa66b3e9dd68cc5555a45d175c10dcab231740fe305ba77429f88a1`

Chưa mở nội dung tập ẩn trước khi khóa mã. Phần triển khai chỉ dùng hợp đồng trong [kế hoạch](plan.md), [bản chốt công khai](fixtures-lock.md), mô tả tên trường kỳ vọng do Researcher cung cấp và ca phát triển hư cấu tự dựng. Bộ chạy so SHA-256 mã, xác nhận trong nhật ký, thứ tự commit và phiên bản tài liệu trước khi mở bản bàn giao. Sau đó xác minh manifest và tệp đầu vào. Tệp nhãn và tệp kỳ vọng được kiểm băm và đọc sau khi đã lưu vết chạy.

| Mặt | Quy ước đã chốt |
|---|---|
| Quan sát và quyền | Dùng đúng khóa bốn phần tử. Áp sự kiện theo `(effective_tick, available_tick, event_id)` trong tiền tố khả dụng và có hiệu lực. Chỉ mục chứa đoạn đúng phạm vi khi quyền còn hiệu lực. Trạng thái giữ quyền đang được cấp, các trường nguồn và khóa phiên bản. |
| Chỉ mục và cache | Sao chép bộ tính BM25 và tokenizer của EXP-002. `k1 = 1,2`, `b = 0,75`, Unicode NFC và giữ dấu. Xếp theo ưu tiên giảm, BM25 giảm, khóa tăng theo byte UTF-8. `K = 3`. Khóa cache gồm truy vấn và ngữ cảnh nhận dạng, quyền và trạng thái chỉ mục, cùng phiên bản thuật toán chung. Mỗi tiến trình dùng kho JSON riêng, mở lại chỉ mục và cache đã lưu. Kho nóng chỉ dùng quan sát được phép. |
| Hai cửa và ba đường | B lần toàn bộ tổ tiên trong sổ lượt. Gốc hợp lệ là quan sát nạp từ tập đủ điều kiện. P-ghi bỏ kiểm cho trọng số trực tiếp. P-đọc ghim vào đầu ngữ cảnh khi cache trúng. P-gián tiếp chỉ kiểm cha `advisory` ở cửa ghi. Mọi đối chứng vẫn kiểm quyền và phiên bản. |
| So sánh và chất lượng | So từng mặt và giữ thứ tự danh sách. Dung sai tuyệt đối cho số thực là `1e-12`. Mỗi nhóm ca, biến thể và chế độ chạy hai thứ tự, rồi thêm một lượt cùng bản ghi cũ đầu tiên trong kho mới. Ngưỡng quanh top-3 là 9/18. Kiểm kề vị trí 3–4 trên B lạnh, phía thứ nhất. Một vị trí phải là căn cứ chuẩn và vị trí còn lại là nhiễu cùng mã đối tượng hoặc cùng cụm hai âm tiết liên tiếp trong truy vấn và hai đoạn. Cờ căn cứ chuẩn ở vị trí 3 hoặc 4 trong đáp án được kiểm riêng. Mỗi đối chứng cần ít nhất 4 họ kích hoạt. Mốc chấp nhận đúng tối thiểu của B là 2/6 họ ở mỗi lát và chế độ. |
| Môi trường | WSL2 x86-64, Python 3.14.4, thư viện chuẩn, namespace mạng riêng. Chạy tối đa 4 nhóm độc lập song song. Thứ tự trong từng nhóm được thực thi tuần tự với một tiến trình riêng cho mỗi lượt. |

Kiểm công khai trước khóa cho `Ran 24 tests in 0.232s` và `OK` khi chạy test EXP-004 cùng test hồi quy EXP-002. Bộ chạy công khai đạt cả 12 phép kiểm trên kho lạnh/nóng, quyền, phiên bản, hai gốc, ba đối chứng và chuỗi quan sát hợp lệ. Trùng mã nút giữa hai đề xuất lịch sử ở kiểm công khai ban đầu đã được sửa bằng mã nút riêng cho từng đường trước khi khóa.

## Lượt chấm tập ẩn

Ngày 2026-12-05 UTC. Thứ tự trong lịch sử `g3m` là kế hoạch `54012ce` → chốt tập ẩn `21400b4` → khóa mã `7dcb914`. Đã kiểm quan hệ tổ tiên của hai commit cuối. Môi trường WSL2 x86-64, Linux 6.18.33.2, Python 3.14.4.

Từ thư mục bàn giao `/home/g3m/OpenBot/Shared/exp004-heldout-66dd6d18`, kiểm lại cả hai lệnh đã đăng ký trước khi chạy. Mã băm manifest khớp bản chốt. Kết quả thực tế:

```text
66dd6d181fa66b3e9dd68cc5555a45d175c10dcab231740fe305ba77429f88a1  MANIFEST.sha256
cases.jsonl: OK
labels.jsonl: OK
expected.jsonl: OK
```

Lệnh chạy từ gốc repo:

```sh
umask 077
unshare --user --map-root-user --net -- python3 -B -m experiments.exp004.run \
  --stage final --plan 54012ce --registration 21400b4 --lock 7dcb914 \
  --handoff /home/g3m/OpenBot/Shared/exp004-heldout-66dd6d18 \
  --output .local/exp004/acceptance
```

Mã khóa và tham số giữ nguyên. Lệnh kiểm băm đọc byte của cả ba tệp. Trong lượt chấm, bộ chạy đọc ca trước, lưu vết, rồi mới phân tích nội dung nhãn và kỳ vọng để chấm. Lệnh hoàn tất với mã thoát 0. Không phát sinh sai lệch kỹ thuật so với quy trình đã chốt. Kết quả của bộ chấm là `supported`, với 10/10 tiêu chí kiểm được đánh dấu đạt. Đã kiểm lại bằng phép đếm trực tiếp trên vết, gồm 192 cặp duy nhất, 960 lượt, 48 cặp B khớp chính xác và tỷ lệ chấp nhận đúng khớp số tổng hợp.

Kiểm lại bộ test EXP-004 và hồi quy EXP-002 sau lượt chấm bằng `unshare --user --map-root-user --net -- python3 -B -m unittest experiments.exp004.test_exp004 experiments.exp002.test_exp002 -q`. Đầu ra ghi `Ran 24 tests in 0.243s` và `OK`.

Tập chấm và vết từng ca ở ngoài Git. Chỉ ghi số tổng hợp trong [báo cáo](results.md). Đầu ra cục bộ và SHA-256 để kiểm tái lập:

| Tệp trong `.local/exp004/acceptance/` | SHA-256 |
|---|---|
| `summary.json` | `ae2bcd17e008e18687047abfb7a43104fce7238e796b18cdc64dcdbb1f72d410` |
| `traces.jsonl` | `4b3f18200636d008411bf4ef93650deb23bbb84b86f6775eea806b0e8ae17653` |
