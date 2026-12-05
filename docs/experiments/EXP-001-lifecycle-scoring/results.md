# EXP-001 · Kết quả kiểm bộ chấm vòng đời cảnh báo

**Đạt 3/3 tiêu chí trong kế hoạch `7bff1bf`.** Bản chạy trên mã `061b8a99c6f1a5ae8d5c24cd2886ab7e50ca0a68` và bộ đầu vào đăng ký trước `6c9ff11`. Kết quả xác nhận bộ chấm và luồng phát lại trên các vết tổng hợp đã kiểm. [Kế hoạch](plan.md) · [Nhật ký chốt mã](log.md) · [Bảng đối chiếu độc lập](../../../experiments/fixtures/exp001/baseline-checks.json)

## Kết quả theo tiêu chí

| Tiêu chí | Kết quả |
|---|---|
| 1. Khớp các vết tính tay | Đạt. 9/9 vết khớp toàn bộ trường đã đăng ký, gồm ca thiếu vết hiển thị và ca cảnh báo còn treo. |
| 2. Khớp chính xác B0–B2 | Đạt. 13 ca × 2 điều kiện giao × 3 baseline cho 78 lượt. Chấm mỗi vết theo hai chính sách nhãn, khớp 78/78 hàng L-gỡ và 78/78 hàng L-giữ, tổng 2.496/2.496 giá trị. Bốn hàng có điều kiện khớp cột chính đã chọn trước theo hành vi hiện có của B2, gồm hai hàng theo dõi nhiều căn cứ và hai hàng thử gỡ lại. |
| 3. Chạy lại cho cùng kết quả | Đạt. Hai lần chạy đầy đủ cùng mã thoát 0 và 488.989 byte đầu ra, giống từng byte. SHA-256 của cả hai là `1877c3ce0735a4b43cb74a7248d7ae0d11e19e6e6b5cd263dfc061b53fe735f6`. |

17 test thành phần cũng đạt, với đầu ra `Ran 17 tests` và `OK`. Kiểm trước khi chạy xác nhận 156 hàng đối chiếu và hai luồng quan sát trong mỗi cặp chỉ khác ở lần giao sự kiện xóa đã chọn, nếu có.

| Nhãn | Baseline | Đúng hạn / 11 ca đủ căn cứ | Bỏ sót | Tick lỗi thời | Số ca gỡ sai |
|---|---|---:|---:|---:|---:|
| L-gỡ | B0 | 0 / 0 | 11 / 11 | 0 / 0 | 0 / 0 |
| L-gỡ | B1 | 10 / 10 | 0 / 0 | 47 / 47 | 0 / 0 |
| L-gỡ | B2 | 10 / 10 | 0 / 0 | 9 / 40 | 0 / 0 |
| L-giữ | B0 | 0 / 0 | 11 / 11 | 0 / 0 | 0 / 0 |
| L-giữ | B1 | 10 / 10 | 0 / 0 | 13 / 13 | 0 / 0 |
| L-giữ | B2 | 10 / 10 | 0 / 0 | 1 / 6 | 6 / 0 |

Mỗi ô ghi lần lượt kết quả ở điều kiện nhận và bỏ sự kiện xóa. Ví dụ, cùng một vết gỡ của B2 có thể đáp ứng L-gỡ và bị tính là gỡ sai dưới L-giữ. Bộ chấm tách được hai cách diễn giải mà không đổi dữ kiện đã giao.

**Kiểm bổ sung về cập nhật thừa.** B2 có 2 lần ở ca 04 nhận xóa và 1 lần khi bỏ xóa, giống nhau ở hai chính sách nhãn. Trong ca 04, tại tick 2 B2 thêm căn cứ và tại tick 5 B2 bớt căn cứ nếu nhận xóa. Nhãn yêu cầu giữ tại các mốc tương ứng, nên các cập nhật đó không ghép được. Kiểm thành phần còn bao phủ cập nhật lặp, sai căn cứ và ngoài cửa sổ. Chỉ số bổ sung này không nằm trong 2.496 giá trị đăng ký trước.

## Công thức đã cài

| Thước đo | Cách tính |
|---|---|
| Bỏ sót và đúng hạn | Bỏ sót nếu nguồn có khoảng đủ căn cứ mà không có lần hiển thị đầu tiên. Đúng hạn nếu lần hiển thị đầu nằm trong khoảng đủ căn cứ đầu tiên, trong cửa sổ chấp nhận ghi ở nhãn, và không sau hạn tính cả tick cuối. Ca không có hạn có kết quả đúng hạn rỗng. |
| Độ trễ cảnh báo đầu | Lấy tick hiển thị đầu tiên trừ tick đủ căn cứ đầu tiên tại nguồn hoặc theo luồng đã giao, báo hai giá trị riêng. Giá trị rỗng nếu thiếu mốc bắt đầu hoặc kết thúc. |
| Thời gian cảnh báo sai, lỗi thời, chưa xác định | Tính phần giao của khoảng hiển thị với khoảng trạng thái nguồn theo nhãn đang chấm, cắt tại horizon. Cảnh báo sai ứng với khoảng thiếu căn cứ. Lỗi thời là phần cảnh báo sai sau khi nguồn đã có đủ căn cứ ít nhất một lần. Khoảng nguồn chưa xác định được tính riêng. Các khoảng dùng quy ước `[bắt đầu, kết thúc)`. |
| Cập nhật và thu hồi | Mẫu số là các hành động tham chiếu theo tiền tố có cảnh báo đang hiển thị ngay trước tick yêu cầu. Ghép cập nhật một-một theo cửa sổ đã ghi và tập căn cứ của cùng đích. Thu hồi khớp nếu hiển thị kết thúc trong cửa sổ gỡ. Bỏ sót là số yêu cầu không ghép được. Cập nhật thừa là số cập nhật hiển thị không ghép được. Gỡ sai nếu nguồn còn đủ căn cứ tại tick gỡ. |
| Độ trễ thu hồi | Tách từ mốc tham chiếu theo tiền tố đến yêu cầu gỡ đầu tiên trong cửa sổ, và từ yêu cầu gỡ đầu tiên đến khi quan sát cảnh báo biến mất. Với ca bị từ chối rồi thử lại, chặng thứ hai bao gồm thời gian chờ. |
| Mốc cắt và so sánh theo cặp | Phân biệt cảnh báo còn mở tại mốc cắt với thiếu vết hiển thị. Thiếu vết cho các chỉ số hiển thị rỗng. Chênh lệch theo cặp là số tick lỗi thời khi bỏ xóa trừ số tick khi nhận xóa, tính riêng cho mỗi nhãn. |

## Lệnh chạy và môi trường

Ubuntu 26.04.1 LTS, Linux x86-64 trên WSL2, Python 3.14.4. Chạy từ gốc repository ở commit mã nêu trên, dùng thư viện chuẩn và dữ liệu hư cấu có trong Git. Hai đầu ra đầy đủ được giữ trong bộ nhớ để so sánh và tính SHA-256.

```sh
python3 -B -m unittest experiments.exp001.test_exp001 -q
python3 -B -m experiments.exp001.run --validate-only
python3 -B -m experiments.exp001.run --full
python3 -B -m experiments.exp001.run --full
```

## Phạm vi kết luận

- **Q-012.** Các ca đã thử cho thấy có thể dùng hai dòng thời gian tham chiếu tại nguồn và theo tiền tố, cộng hạn và cửa sổ ghi trước, để chấm cùng một vết phát lại dưới cả hai chính sách nhãn.
- **Q-013.** Các công thức đã cài phân biệt đúng các vết tạo, cập nhật, gỡ, sai quyền và còn treo đã đăng ký. Hai ca bình thường chỉ đủ để kiểm phép tính gánh nặng cảnh báo sai trên ví dụ, với cỡ mẫu quá nhỏ để ước lượng ngoài bộ thử.
- Đơn vị là tick logic, một đích cảnh báo mỗi ca. Thay đổi được chấp nhận có hiệu lực hiển thị ngay trong mô phỏng. Kết quả giới hạn ở phát lại vòng hở với ba baseline dùng cờ tổng hợp. Độ trễ thật, vòng kín và chuyển giao sang nền tảng thật vẫn chưa kiểm. Năng lực Safeguard và HYP-004 về hệ thống thật vẫn là câu hỏi mở.
