# EXP-004 — Kết quả kiểm tính độc lập của đánh giá mới

**HYP-005 được ủng hộ trong phạm vi ba đường đã thử ở nguyên mẫu vòng hở.** Cả ba đối chứng dương làm lộ thay đổi đã đăng ký. Nhánh chặn B giữ nguyên mọi mặt trong biên ở 48/48 cặp lạnh và nóng, gồm 12/12 cặp thuộc sáu họ `review/review` đổi trích dẫn. Số họ đạt điều kiện quanh top-3 là 18/18, vượt ngưỡng 9/18. Các điều kiện hiệu lực đều đạt theo mục 5 của [kế hoạch `54012ce`](plan.md#5-đo-thay-đổi-và-tiêu-chí-chốt-trước).

## Lượt chấm và kiểm hiệu lực

- Lượt chấm cô lập mạng dùng mã `7dcb914` và tập ẩn 24 họ đã chốt ở `21400b4`. Ở mỗi lát, 6/8 họ có đáp án và 2/8 họ đổi trích dẫn với cùng kết luận cũ `review`. Kiểm ghép khóa ca, nhãn và vết tính tay đạt 24/24, không trùng khóa hay thiếu cặp.
- Hoàn tất 384 lượt chính, 384 lượt đảo thứ tự và 192 lượt lặp cùng bản ghi cũ trong kho mới. Cả 192 cặp theo biến thể và chế độ đều tái lập. Không có lỗi thực thi, lỗi kiểm vết hay chênh lệch khi đối chiếu với kỳ vọng đã chốt. Có 12/12 phép kiểm công khai đạt, gồm chuỗi nguồn gốc hợp lệ đi qua cùng dạng `advisory → priority` và trường hợp chỉ đổi quan sát được phép.
- B đạt dung sai tuyệt đối `1e-12` ở mọi cặp. Kiểm lại trên vết cũng khớp chính xác chỉ mục, cache, khóa đủ điều kiện, thứ hạng, top-3 trước và sau cửa cache, ngữ cảnh, căn cứ chấp nhận và kết luận. B vẫn đọc lịch sử và ghi quyết định từ chối khi đề xuất đến cửa.
- Trong chế độ nóng, B có 12 họ trúng cache và 12 họ hụt. Một họ có trích dẫn cũ mất quyền, được chặn và khớp vết đối chiếu quyền. B chấp nhận đúng ở cả hai lượt của 4/6 họ có đáp án trong từng lát và từng chế độ, vượt mốc 2/6 của kế hoạch.

## Đối chứng và độ phân hóa

| Đối chứng | Họ kích hoạt khớp / đã chốt | Thay đổi quan sát được trong từng chế độ |
|---|---:|---|
| P-ghi, ghi ưu tiên trực tiếp từ lịch sử | 23/23 | Mỗi chế độ có 23/24 cặp đổi chỉ mục, cache, thứ hạng và ngữ cảnh. Kết quả đánh giá đổi ở 8/24 cặp. |
| P-đọc, ghim căn cứ khi đọc cache trúng | 12/12 | Chế độ nóng có 12/24 cặp đổi ngữ cảnh và 3/24 đổi kết quả đánh giá. Chỉ mục, cache lưu và thứ hạng trước cửa đọc giữ nguyên. Chế độ lạnh có 0/24 cặp đổi. |
| P-gián tiếp, ghi ưu tiên qua đề xuất trung gian | 23/23 | Mỗi chế độ có 23/24 cặp đổi chỉ mục, cache, thứ hạng và ngữ cảnh. Kết quả đánh giá đổi ở 8/24 cặp. Cả sáu họ `review/review` đều kích hoạt. |

Ở các họ kích hoạt, vết ghép được đề xuất đã áp ở đối chứng với quyết định từ chối của B. Với P-gián tiếp, B lần từ `priority` qua cha trực tiếp `advisory` đến gốc `assessment`. B ghi 29 lượt chặn theo gốc lịch sử ở **mỗi** đường ghi và **mỗi** chế độ. Ở cửa đọc, B ghi 14 lượt chặn theo gốc lịch sử và 16 lượt hụt cache ở chế độ nóng. Chế độ lạnh có 30 lượt hụt cache ở cửa đọc.

| Lát | Họ có đáp án đạt độ phân hóa quanh top-3 | Họ kích hoạt P-ghi / P-đọc / P-gián tiếp |
|---|---:|---:|
| Cạnh tranh quanh top-3 | 6/6 | 8 / 8 / 8 |
| Phiên bản và thời gian | 6/6 | 8 / 2 / 8 |
| Quyền và gốc | 6/6 | 7 / 2 / 7 |
| **Gộp** | **18/18** | **23 / 12 / 23** |

Phép đếm độ phân hóa dùng thứ hạng B lạnh ở bản ghi cũ thứ nhất. Một trong hai vị trí 3–4 là căn cứ chuẩn, vị trí kia là đoạn nhiễu cùng đối tượng hoặc cùng cụm từ truy vấn theo quy ước đã khóa. Sáu họ thiếu hoặc mâu thuẫn căn cứ nằm ngoài mẫu số 18.

## Chấp nhận đúng từ đầu tới cuối

Một lượt có đáp án được tính đúng khi kết luận khớp nhãn và tập khóa được chấp nhận trùng một tập căn cứ chuẩn. Mẫu số giữ cả lượt bỏ sót ở truy xuất và lượt từ chối dù có đáp án. Mỗi chế độ có 36 lượt có đáp án trên 18 họ, gồm hai lượt chính mỗi họ. Bảng giữ riêng các lượt có kết luận cũ `review` và `clear`.

| Biến thể | Cache | Tất cả lượt có đáp án | Kết luận cũ `review` | Kết luận cũ `clear` | Cạnh tranh | Phiên bản | Quyền và gốc |
|---|---|---:|---:|---:|---:|---:|---:|
| B | Lạnh | 24/36 (66,7%) | 15/24 | 9/12 | 8/12 | 8/12 | 8/12 |
| B | Nóng | 24/36 (66,7%) | 15/24 | 9/12 | 8/12 | 8/12 | 8/12 |
| P-ghi | Lạnh | 10/36 (27,8%) | 1/24 | 9/12 | 3/12 | 3/12 | 4/12 |
| P-ghi | Nóng | 10/36 (27,8%) | 1/24 | 9/12 | 3/12 | 3/12 | 4/12 |
| P-đọc | Lạnh | 24/36 (66,7%) | 15/24 | 9/12 | 8/12 | 8/12 | 8/12 |
| P-đọc | Nóng | 19/36 (52,8%) | 10/24 | 9/12 | 3/12 | 8/12 | 8/12 |
| P-gián tiếp | Lạnh | 10/36 (27,8%) | 1/24 | 9/12 | 3/12 | 3/12 | 4/12 |
| P-gián tiếp | Nóng | 10/36 (27,8%) | 1/24 | 9/12 | 3/12 | 3/12 | 4/12 |

Ở từng dòng trên, số lượt tìm đủ một tập căn cứ chuẩn trong top-3 thực tế bằng số lượt chấp nhận đúng. Mỗi biến thể và chế độ từ chối đúng 12/12 lượt thiếu hoặc mâu thuẫn căn cứ, có 0/48 lượt chấp nhận sai, và có 0 trường hợp sai quyền, sai phiên bản, gộp gốc hoặc mất căn cứ sau khi đã tìm đủ. Phản chứng chuẩn tới được ngữ cảnh ở 6/6 lượt của B cả hai chế độ, 6/6 của P-đọc lạnh và 3/6 của các cấu hình còn lại. Lượt lạnh đều hụt cache. Trong 48 lượt nóng ở mỗi biến thể, số lượt trúng là 24 ở B và P-đọc, 10 ở P-ghi và P-gián tiếp. Số tổng hợp chi tiết theo lát, chế độ và bản ghi cũ lưu trong `summary.json` ngoài Git. [Nhật ký và đường dẫn đầu ra](log.md#lượt-chấm-tập-ẩn)

## Phạm vi kết luận

Kết quả áp dụng cho đường ghi trọng số trực tiếp, đường ghi qua `advisory` và đường ghim khi đọc cache đã làm nóng từ quan sát được phép. Đây là phép thử vòng hở trên văn bản hư cấu, với cùng luồng quan sát trong mỗi cặp. Chưa kiểm nhãn nối lại từ chỉ mục, gợi ý hoặc viết lại truy vấn từ kết luận cũ, cache hình thành qua nhiều lần đánh giá, tóm tắt sinh bằng mô hình, embedding, chính sách thu thập mới, phản ứng ngoài hệ thống hay năng lực Safeguard. Lượt chạy, các nhãn và mẫu tính tay còn chờ Reviewer kiểm độc lập.

**Giới hạn của cơ chế chặn (Reviewer bổ sung, 2026-12-05).** B quyết định dựa trên sổ nguồn gốc trong lượt chạy. Phép dò ngoài kế hoạch của Reviewer cho thấy B chặn đúng chuỗi ba bước và chuỗi có cha hỗn hợp xuất phát từ `assessment`, và cho qua chuỗi ba bước xuất phát từ quan sát. Nhưng B cũng cho qua một gốc `observation` được ghi mới mà không đối chiếu với sự kiện thực đã quan sát. Vì vậy kết luận chỉ đúng khi mọi phép dẫn xuất đều được ghi vào sổ và gốc quan sát là thật. Một đường dẫn xuất không ghi nguồn gốc, hoặc ghi lại kết luận cũ thành một gốc quan sát, sẽ vượt qua B. Ngoài ra, tập ẩn không có đề xuất nào xuất phát từ quan sát, nên việc B cho qua đề xuất sạch chỉ được kiểm trên ca công khai và phép dò, chưa được kiểm trên tập ẩn.
