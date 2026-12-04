# Đo chất lượng, độ trễ, tài nguyên và hành vi cảnh báo theo thời gian bằng cách nào?

Tóm tắt: chưa từng đo hệ thống nào của Safeguard (**Dữ kiện**, xem [ghi chú về mã hiện có](../../sources/g3m-codebase-2026-12-03.md)). Muốn đo đúng tầm nhìn, cần dữ liệu hội thoại có nhãn theo thời gian: lúc nào đáng cảnh báo, lúc nào một cảnh báo bị bác bỏ. Cũng cần đo cảnh báo sai, thời điểm cảnh báo và việc thu hồi cảnh báo. Bộ SGC-250 hiện có chỉ chấm thời điểm cảnh báo đầu tiên (**Dữ kiện**, theo `evaluation/private/SGC-250/tools/score.py`), nên chưa đủ. Đây là một trong ba vấn đề gốc.
Bí danh: evaluation, benchmark, harness, metric, đo lường, đánh giá chất lượng, false positive, cảnh báo sai, do luong
Rà soát lần cuối: 2026-12-04

## Vì sao quan trọng với Safeguard

- Mọi giả thuyết về [biểu diễn](../representation/README.md), [mạng thông tin](../information-network/README.md), [suy luận](../reasoning/README.md) và [vòng đời cảnh báo](../warning-lifecycle/README.md) đều cần được đo để kiểm chứng.

## Hiểu biết hiện tại

- Sổ dữ liệu cũ `evaluation/datasets.md` chưa được kiểm chứng. Sổ này liệt kê SGC-250, ICFD-31k, BABILong, PhishRewrite, PhishVN và BothBosu. Thông tin đã kiểm sẽ chuyển sang [experiments/](../../experiments/README.md) dưới dạng DS-nnn.
- Theo sổ cũ, chưa có bộ công khai nào đo được việc kết hợp tiếng Việt với đa phương thức, hay vòng đời cảnh báo (**chưa kiểm chứng**).

## Câu hỏi và giả thuyết

### Q-012 — Cần dữ liệu và nhãn như thế nào để đo hành vi cảnh báo theo thời gian, gồm cả cảnh báo sai, cập nhật và thu hồi?
Trạng thái: phác thảo

### Q-013 — Bộ chỉ số nào phản ánh đúng mục tiêu của Safeguard?
Trạng thái: phác thảo

## Lịch sử hiểu biết

- 2026-12-04: khởi tạo.
