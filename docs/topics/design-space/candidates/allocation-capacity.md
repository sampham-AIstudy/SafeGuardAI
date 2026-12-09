# Khi nào việc cấp lượt đọc sâu thực sự là ràng buộc?

**Phân tích của Engineer, 09-12-2026, trên giấy.** Lập luận E3 so với S1 giả định rằng trước một hành động chỉ còn công cho một lượt đọc sâu. Tài liệu này đặt giả định đó thành các đại lượng có thể đo, dùng số đo đã có trên máy dự án để ước lượng thứ bậc, và nêu điều Harness đánh giá cần ghi để phân xử hai cách đề cử. Không chạy thực nghiệm mới. Mọi con số dẫn từ hồ sơ có sẵn; công thức hàng chờ là **suy luận chưa kiểm** trên dữ liệu Safeguard. [Đối chiếu E3 và S1](learned-attention.md) · [Điều phối của S1](../designs/S1-harness-and-flows.md) · [Harness](../../harness/README.md)

## 1. Đại lượng

| Ký hiệu | Nghĩa |
|---|---|
| `S` | Thời gian một lượt đọc sâu, gồm mọi lần gọi model của lượt đó. |
| `c` | Số lượt đọc sâu chạy song song thực sự (khe GPU, kể cả gộp lô nếu bộ phục vụ hỗ trợ). |
| `Δ` | Khoảng từ lúc chi tiết cần đọc có mặt đến mốc muộn nhất còn đổi được hành động, đã trừ thời gian kiểm cổng và giao hiển thị. |
| `N` | Số hồ sơ cùng cần một lượt sâu trong cùng khoảng `Δ`. |
| `s₀`, `λ` | Công chấm của bộ đề cử cho mỗi thay đổi; tốc độ thay đổi đến (tin, sửa, bản đọc ảnh hoàn tất). |
| `ρ` | Tỷ lệ sử dụng của tài nguyên đọc sâu. |

**Điều kiện cạnh tranh.** Một lượt sâu không chia được giữa hai khe, nên làm tròn xuống **ở từng khe**: khi mọi khe đang rảnh và các hồ sơ có cùng hạn, `K = c·⌊Δ/S⌋`. Ví dụ hai khe, ba hồ sơ, mỗi hồ sơ cần 10 giây và cùng hết hạn sau 15 giây cho `K = 2`, không phải 3. Khi có khe đang bận hoặc hạn khác nhau, `K` là tổng số lượt vừa phần thời gian còn trống trước hạn của từng khe, và phải kiểm theo từng hồ sơ (xếp theo hạn sớm nhất) thay cho một con số chung. Việc **chọn hồ sơ nào được cấp thời gian** chỉ đổi kết quả khi `N > K` theo cách tính này. Khi không có hồ sơ nào bị lỡ dù xếp theo thứ tự nào, E3 chỉ còn có thể tạo khác biệt ở **quyết định đưa vào hàng** (đề cử hồ sơ chưa có câu hỏi tường minh). *Sửa theo phản biện của Reviewer, 09-12-2026.*

## 2. Số đo hiện có cho `S`

Máy dự án: GPU RTX 1000 Ada 6 GB, chạy cục bộ, ca chữ hư cấu.

| Nguồn | Số đo | Suy ra |
|---|---|---|
| [EXP-005](../../../experiments/EXP-005-minimal-reasoner/results.md) | 900 quyết định trong khoảng 71 phút, Qwen3 ≤ 8B tắt thinking | ≈ 4,7 giây mỗi quyết định ngắn |
| [EXP-007](../../../experiments/EXP-007-s1-text-diagnostic/results.md) | 42 lượt, 424 giây, 18.623 token ra, Qwen3-4B; nhánh S/G/D: 180,86/120,12/116,84 giây trên 12 ô mỗi nhánh | ≈ 10 giây mỗi lượt gọi; ≈ 15/10/9,7 giây mỗi ô; ≈ 44 token ra mỗi giây trên cả lô |
| [EXP-008](../../../experiments/EXP-008-t2/results.md) | 576 token trong 22,28 giây, Qwen3-8B | ≈ 26 token ra mỗi giây |
| [EXP-009](../../../experiments/EXP-009-reference-model/results.md) | 63 giây một lượt kể cả nạp gpt-oss-20b | Không tách được thời gian sinh |

Với `S ≈ 10–15 giây` và `c = 1`, ta có:

| `Δ` | `K` khi `S = 15 s` | `K` khi `S = 10 s` |
|---|---|---|
| 30 giây | 2 | 3 |
| 60 giây | 4 | 6 |
| 120 giây | 8 | 12 |

**Giới hạn.** Các ô của EXP-007 chưa phải một lượt đọc sâu đầy đủ của S1; một lượt thực có thể cần nhiều vòng. EXP-008/009 dừng ở lượt đầu. Chưa đo gộp lô hay nhiều khe song song trên GPU này (đỉnh 3.363 MiB ở EXP-007 cho thấy còn chỗ, nhưng chưa thử). Máy chủ của nền tảng có thể có `c` và `S` khác hàng chục lần. Vì vậy **mức khan hiếm là tham số triển khai, không phải hằng số thiết kế**.

## 3. Thời gian chờ tăng phi tuyến theo tải

Giả sử thay đổi đến ngẫu nhiên độc lập (Poisson), một khe, `S` cố định. Công thức Pollaczek–Khinchine cho thời gian chờ trung bình `W = ρ·S / (2(1−ρ))`:

```chart
type: line
title: Thời gian chờ + đọc sâu trung bình theo tải (một khe, suy luận chưa kiểm)
unit: giây
ρ,S = 10 s,S = 15 s
0.5,15,22.5
0.7,21.7,32.5
0.8,30,45
0.9,55,82.5
```

Hội thoại lừa đảo thường đến theo cụm, nên phân phối thực có thể tệ hơn trung bình Poisson; p95 chưa ước lượng.

**Hệ quả suy luận.**
- Tại `ρ = 0,8` trên máy dự án, riêng chờ và đọc đã chiếm 30–45 giây trung bình; tại `ρ = 0,9` là 55–82,5 giây. Đây là trung bình lý thuyết, chưa phải xác suất trễ hạn. Nếu người dùng thao tác trong khoảng một phút sau lời yêu cầu, phương án đối chứng **chờ chi tiết phân biệt rồi mới cấp lượt** (đã nêu trong [đối chiếu E3](learned-attention.md#khi-nào-bỏ-lỡ-một-hồ-sơ-là-lỗi-có-thể-tránh)) dễ trễ hạn khi tải cao, kể cả khi chi tiết đến đủ sớm theo nghĩa nội dung.
- Ở vùng tải cao, đường ưu tiên việc gần hạn và khả năng cắt lượt đang chạy của S1 có thể ảnh hưởng tới số lời khuyên kịp hạn nhiều hơn chất lượng xếp hạng. So E3 với S1 khi chưa giữ cùng cơ chế giành quyền ưu tiên này là so tổ hợp.

## 4. Chi phí của chính bộ đề cử

E3 chấm lại mỗi khi có thay đổi. Phần công này lấy từ cùng tài nguyên nếu bộ đề cử chạy trên cùng GPU. Riêng công chấm đã chiếm tỷ lệ `λ·s₀ / c`.

- Nếu bộ đề cử là một lượt gọi model cỡ EXP-005 (`s₀ ≈ 4,7 s`), một khe chỉ chấm được khoảng 760 thay đổi mỗi giờ mà không còn công cho đọc sâu. Khi đó E3 tiêu chính ngân sách nó định phân bổ.
- Một bộ phân loại nhỏ trên bộ mã hóa câu (encoder) có thể rẻ hơn nhiều bậc. EXP-002 đo được khoảng 215 ms p50 cho cả dựng chỉ mục, xếp hạng và xác minh trên 14 đoạn bằng E5 Small trên CPU; chưa đo riêng công chấm một tin. Đây là thứ bậc gợi ý, chưa phải số đo cho bộ đề cử. [EXP-002](../../../experiments/EXP-002-hybrid-retrieval/results.md)

**Điều kiện kỹ thuật cho E3.** Riêng `s₀` chưa đủ để loại E3. Ví dụ giả định: một thay đổi mỗi phút, chấm 4 giây và đọc sâu 10 giây vẫn chỉ dùng 14 giây mỗi phút dù thay đổi nào cũng dẫn tới một lượt đọc. Đại lượng cần so là tổng công `λ·(s₀ + p·S)/c`, với `p` là tỷ lệ thay đổi dẫn tới lượt sâu, đặt cạnh tổng công tương ứng của S1. Cùng với đó là mức dồn cụm và số hồ sơ còn kịp hạn trong cùng ngân sách. Phép so cùng ngân sách đã nêu trong [đối chiếu E3](learned-attention.md#đặt-quyết-định-ở-đâu) phải gồm cả `λ·s₀`. Phương án đối chứng rẻ (đưa lịch rà trung tính lên sớm) được nhận phần công này. *Sửa theo phản biện của Reviewer, 09-12-2026.*

## 5. Hai câu hỏi tách được theo vùng tải

| Vùng | Quyết định đưa vào hàng | Quyết định cấp thời gian |
|---|---|---|
| `N ≤ K`, `ρ` thấp | E3 có thể có giá trị nếu đề cử được hồ sơ mà sự kiện, khóa, vai và lịch rà không đưa vào. | Thứ tự gần như không đổi kết quả. |
| `N > K` hoặc `ρ` cao | Như trên, cộng chi phí đẩy lùi hồ sơ khác. | Thứ tự, cắt lượt và đường gần hạn đổi kết quả. Ví dụ X/Y trong [đối chiếu E3](learned-attention.md#hai-hồ-sơ-tranh-cùng-một-lượt) nằm ở vùng này. |

Vì vậy kết luận E3 hơn hay kém S1 nên được báo **theo tỷ lệ `N/K` và theo `ρ`**, không phải một con số chung.

## 6. Harness đánh giá còn thiếu gì?

[Bộ phát lại hiện có](../../../../simulator/replay.py) có tick nguồn, tick khả dụng, tick giao và hiển thị cho **một luồng**. Nó chưa có đồng hồ tính toán, tài nguyên giới hạn hay nhiều hội thoại cùng tranh. Để phân xử E3 với S1 trên một luồng phát lại, Harness cần thêm ở mức tối thiểu:

1. **Đồng hồ công.** Mỗi lượt đọc sâu tiêu `S` lấy từ phân phối đo được (log EXP-007 có thể làm phân phối khởi đầu); `c` cấu hình được; kết quả chỉ dùng được sau khi xong.
2. **Nhiều hội thoại hư cấu cùng luồng**, với `λ` và `Δ` điều chỉnh được để quét các vùng `N/K` và `ρ`.
3. **Bản ghi mỗi lần cấp lượt:** tập ứng viên lúc đó, nguồn đề cử của từng ứng viên (sự kiện, khóa, vai, lịch rà, bộ học), hồ sơ được cấp, hồ sơ bị đẩy lùi, hạn đã biết, công đã tiêu gồm cả `λ·s₀`.
4. **Đầu ra theo từng hồ sơ:** lời khuyên có căn cứ đến kịp hạn hay không, phân biệt “chưa được xem”, “đã xem nhưng chưa rõ”, “không còn kịp” như đã nêu cho Harness vận hành của E3.
5. **Chỉ số chính:** số lời khuyên đến kịp thêm trừ số lời khuyên bị lỡ ở hồ sơ khác, cùng ngân sách, theo từng vùng tải; tách số bỏ lỡ có thể tránh theo định nghĩa trong [đối chiếu E3](learned-attention.md#khi-nào-bỏ-lỡ-một-hồ-sơ-là-lỗi-có-thể-tránh).
6. **Nội dung lời khuyên, không chỉ số lượng.** Với mỗi lời khuyên kịp hạn, ghi điều nó giúp người dùng quyết định. Ở T4, một lời chỉ nêu chênh lệch tên và một lời đã xác định quyền thu đúng khoản đều kịp hạn nhưng không tương đương; chỉ số đếm sẽ cho hòa. Giữ riêng trường hợp lời nhắc hẹp đã đủ. [Điều có thể nói ở từng mốc T4](../action-point-advice.md) *(sửa theo phản biện của Reviewer, 09-12-2026)*

Phần này có thể dùng bộ đề cử giả (nhãn oracle có nhiễu điều khiển được) thay cho bộ học thật để xác định **mức chất lượng đề cử cần có** trước khi có dữ liệu huấn luyện. Đây là đề xuất; dựng nó là một nguyên mẫu nghiên cứu cần kế hoạch qua Reviewer và chưa thuộc phạm vi đang mở theo D30.

## 7. Chưa biết

- `S`, `c` và chi phí gộp lô trên phần cứng của nền tảng; `λ`, độ cụm và `Δ` của luồng thật.
- Một lượt đọc sâu đầy đủ của S1 cần bao nhiêu vòng gọi model.
- Công chấm một thay đổi của bất kỳ bộ đề cử cụ thể nào.
- Thời gian từ sự kiện đến lúc lời nhắc hiển thị trên nền tảng.
