# Ghi chú nguồn: nguồn gốc dữ liệu của kết quả truy vấn

Tóm tắt: Buneman, Khanna và Tan phân biệt dữ liệu làm kết quả xuất hiện với vị trí nguồn của giá trị kết quả.

Nguồn đã mở 2026-12-04. [Why and Where: A Characterization of Data Provenance, ICDT 2001](https://homepages.inf.ed.ac.uk/opb/papers/ICDT2001.pdf).

- **Dữ kiện.** *Why-provenance* hỏi những phần dữ liệu đầu vào ảnh hưởng đến sự xuất hiện của một kết quả. *Where-provenance* hỏi giá trị đó được lấy từ vị trí nào trong nguồn.
- **Giới hạn phạm vi.** Bài báo nghiên cứu cách tính nguồn gốc trên mô hình và dạng truy vấn xác định. Nó không đo xác suất một mệnh đề đúng hay sự đầy đủ của nguồn quan sát.

## Bổ sung (2026-12-07): Buneman, Khanna và Tan, 2002

[On Propagation of Deletions and Annotations Through Views, PODS 2002](https://homepages.inf.ed.ac.uk/opb/papers/PODS2002.pdf). Đọc tóm tắt và phần mở đầu (bản 9 trang trích chữ; chưa đọc chứng minh).

- **Dữ kiện.** Cho cơ sở dữ liệu nguồn S, truy vấn đơn điệu Q và khung nhìn Q(S). Bài toán xóa trên khung nhìn: tìm tập tối thiểu T các bộ ở nguồn mà xóa đi thì một bộ t biến mất khỏi khung nhìn. Hai mục tiêu: giảm *hiệu ứng phụ trên khung nhìn* (số bộ khác cũng biến mất) hoặc *hiệu ứng phụ trên nguồn* (|T|). Kết quả: với từng lớp truy vấn, bài toán hoặc ở P hoặc NP-khó; ngay cả lớp hẹp (kết nối với chiếu hoặc hợp) cũng có thể NP-khó. Họ gắn hai bài toán với hai khái niệm nguồn gốc: why- và where-provenance.
- **Giới hạn nguồn.** Đây là bài toán ngược (chọn xóa gì ở nguồn để mất một kết quả). Hướng thuận, tính kết quả nào mất khi một bộ nguồn bị xóa, thuộc duy trì khung nhìn ([ghi chú](incremental-maintenance-and-truth-maintenance.md)), không phải kết quả của bài này. Không nói về dữ liệu hội thoại hay kết luận do mô hình sinh.
