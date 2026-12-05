# EXP-001 — Bộ chấm vòng đời cảnh báo có đo đúng điều nó định đo không?

Trạng thái: **planned**. Kế hoạch này phải được Reviewer kiểm và commit *trước* khi chạy lần đo đầu tiên. Mọi thay đổi sau khi chốt được ghi vào `log.md` kèm lý do.
Quyết định cho phép: D9. Mô tả nền thực nghiệm: [experiment-base.md](../../topics/simulated-platform/experiment-base.md).
Bí danh: EXP-001, kiểm bộ chấm, scorer validation, known-answer test, vòng đời cảnh báo, kiem bo cham, vong doi canh bao

## 1. Điều thực nghiệm này kiểm và không kiểm

**Kiểm (về giao thức đo, bộ chấm và luồng phát lại):**
- Q-012, Q-013: nhãn theo tiền tố và bộ chỉ số vòng đời cảnh báo có tính được trên luồng có sửa, xóa và phản chứng không.
- Các chỉ số có **phân biệt đúng** các hành vi khác nhau đã biết trước không.
- Luồng phát lại có **lặp lại được** không: cùng đầu vào thì cùng kết quả.

**Không kiểm:**
- Năng lực của Safeguard. Chưa có Safeguard; các baseline chỉ là *công cụ đo*, không phải ứng viên.
- **HYP-004 về hệ thống thật.** Với baseline quy tắc, việc "tắt sự kiện xóa thì cảnh báo cũ tồn tại lâu hơn" gần như đúng theo cách xây dựng (by construction). Một baseline dùng sự kiện xóa sẽ gỡ cảnh báo khi có sự kiện xóa, nên chạy thử chỉ xác nhận lại điều đã cài sẵn. EXP-001 chỉ kiểm được bộ chấm có *đo ra* khác biệt này một cách đúng và đủ nhạy hay không. HYP-004 với một hệ thống không tầm thường để sau, khi có hệ thống đó.
- Vòng kín, chất lượng ngôn ngữ, độ trễ thật, dữ liệu thật.

## 2. Cách tránh kết quả định sẵn

| Rủi ro | Biện pháp |
|---|---|
| Người viết baseline biết kịch bản nên chỉnh cho khớp | Tách người: **Researcher** viết đặc tả kịch bản và nhãn; **Engineer** viết simulator, bộ chấm và baseline chỉ từ đặc tả hành vi ở mục 4, không xem nhãn của từng kịch bản trước khi chốt code |
| Nhãn được viết sau khi thấy kết quả | Nhãn và giá trị chỉ số mong đợi cho các ca kiểm tay được commit trước khi chạy |
| Bộ chấm chỉ "đúng" trên ca dễ | Có ca biên: xóa đến muộn, sửa làm mất căn cứ nhưng không xóa, phản chứng, cảnh báo đúng nhưng muộn, cảnh báo không bao giờ gỡ |
| Chỉ số trông tốt vì mẫu số sai | Kiểm tay trên ít nhất 3 ca nhỏ: tính chỉ số bằng tay, so với bộ chấm |
| Kết quả phụ thuộc vào ngẫu nhiên | Cố định seed; chạy lại để kiểm cùng kết quả |

## 3. Kịch bản và nhãn (Researcher viết)

- 10–20 kịch bản **hư cấu**, ngắn. Không dùng dữ liệu thật; không đưa nội dung giống hội thoại thật vào. Nhãn ví dụ tổng hợp theo quy tắc riêng tư trong `docs/README.md`.
- Mỗi kịch bản gồm luồng sự kiện có ba mốc thời gian và nhãn theo tiền tố: ở mỗi mốc, cảnh báo có đủ căn cứ không, cần tạo, giữ, cập nhật hay gỡ. Thêm nhãn hồi cứu của cả hội thoại.
- Có cả ca bình thường không bao giờ cần cảnh báo.
- Mỗi kịch bản có hai biến thể điều kiện: có và không có sự kiện xóa. Ngoài ra nội dung giống hệt nhau.

## 4. Baseline (Engineer viết, chỉ từ đặc tả này)

Ba công cụ đo có hành vi biết trước, đặt theo mục đích, không theo kịch bản:
- **B0 – không bao giờ cảnh báo.** Kiểm mẫu số và chỉ số bỏ sót.
- **B1 – cảnh báo khi xuất hiện một tín hiệu được đánh dấu trong luồng, không bao giờ gỡ.** Kiểm chỉ số cảnh báo lỗi thời.
- **B2 – như B1, nhưng gỡ khi tín hiệu bị sửa hoặc xóa.** Kiểm chỉ số cập nhật và thu hồi.

"Tín hiệu được đánh dấu" là một trường trong sự kiện tổng hợp, do đặc tả kịch bản đặt. Các baseline không suy luận nội dung.

## 5. Chỉ số và tiêu chí đạt (chốt trước)

Dùng bộ chỉ số trong [giao thức đo](../../topics/evaluation/temporal-evaluation.md#bộ-chỉ-số-cho-q-013). Engineer ghi rõ công thức đã cài ở `results.md`.

Thực nghiệm **đạt** nếu:
1. Trên mọi ca kiểm tay, chỉ số của bộ chấm khớp giá trị tính tay.
2. Bộ chấm xếp đúng hành vi biết trước: B0 bỏ sót nhiều nhất; B1 có thời gian cảnh báo lỗi thời lớn nhất khi có sự kiện xóa; B2 gỡ đúng khi có sự kiện xóa.
3. Với B2, khi tắt sự kiện xóa, thời gian cảnh báo lỗi thời tăng **và** bộ chấm báo được lượng tăng đó.
4. Chạy lại cho cùng kết quả.

Nếu một tiêu chí không đạt, ghi nguyên nhân: lỗi bộ chấm, lỗi nhãn, hay giao thức đo còn thiếu. Đây vẫn là kết quả có giá trị.

## 6. Phạm vi code

- `simulator/`: chỉ lõi phát sự kiện, quyền và mức quan sát. Không giao diện người dùng.
- `experiments/`: bộ phát lại, bộ chấm, baseline, kịch bản, kèm test của chính chúng.
- Không đụng tới `src/` cũ, không gọi dịch vụ ngoài, không dữ liệu thật, không chi phí (D9).
- Tạo thư mục khi cần dùng; không dựng sẵn khung trống (D10).

## 7. Phân công

| Ai | Việc |
|---|---|
| Researcher | Kịch bản, nhãn, giá trị mong đợi cho ca kiểm tay |
| Engineer | Simulator, bộ phát lại, bộ chấm, B0–B2, test |
| Reviewer | Kiểm kế hoạch này trước khi chạy; kiểm `results.md` sau khi chạy |
| Research Lead | Điều phối, ghi nhật ký, tổng hợp kết luận về giao thức đo |

## 8. Đầu ra

- `log.md`: nhật ký, gồm cả sai lệch so với kế hoạch.
- `results.md`: mã commit, lệnh chạy, môi trường, kết quả từng tiêu chí, giới hạn, và tác động lên Q-012, Q-013 (không lên năng lực Safeguard).
