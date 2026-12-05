# Kết quả EXP-003 · Phép thử vòng kín tối thiểu

**Lượt chấm đã chạy và EXP-003 chưa đạt tiêu chí nghiệm thu.** Cả 20 lượt công khai khớp vết và số tính tay. Tập ẩn khớp số gộp và 7/8 vết. Một vết sai mã phiên bản của bản sửa, làm trượt cả đối chiếu chính xác và đối chiếu nhãn theo quyền quan sát. Đảo thứ tự giữ nguyên toàn bộ vết và số đo, kể cả sai lệch này.

| Tiêu chí đã chốt | 10 cặp công khai | 4 cặp ẩn |
|---|---|---|
| 1. Ghép cặp và cô lập | Đạt. Ảnh chụp, ứng viên, tiền tố nhãn và quyền vai đều khớp | Chưa đạt. Ảnh chụp, ứng viên và tiền tố chung khớp. Một dòng nhãn sau phản ứng nêu mã bản sửa khác mã đã phát |
| 2. Khớp vết và số tính tay | Đạt 20/20 lượt. Số gộp khớp. Test bắt đủ bảy đột biến từ kế hoạch | Chưa đạt. 7/8 vết khớp và một trường sai. Toàn bộ số gộp khớp |
| 3. Lặp lại khi đảo thứ tự | Đạt 20/20 lượt | Đạt 8/8 lượt |

Trong nhánh hiển thị của ca `K7Q`, đáp án ghi khóa bản sửa `E-K7Q@2`, vết phát `E-K7Q@v2`. Bộ đọc cấu hình cố định hậu tố `@v2` trong khi mã phiên bản của ca dùng dạng số. Vì vậy dòng nhãn ở tick 7 tham chiếu khóa vắng trong vết. Thời điểm nguồn, thời điểm giao, chuỗi tiếp xúc, kết cục và số gộp của ca khớp. Kết quả này giữ nguyên đầu ra và mã đã khóa. [Bộ tạo cấu hình bản sửa](../../../experiments/exp003/evaluation.py#L30)

Các bảng giữ đủ ca đã phân. Chuỗi tiếp xúc theo thứ tự ứng viên, yêu cầu, nền tảng chấp nhận, hiển thị, nhận biết. Tử số phản ứng tính trên mọi ca đã phân. Trong bảng theo ca, các mốc yêu cầu, hiển thị, nhận biết và phản ứng thuộc nhánh hiển thị. Nhánh ẩn không yêu cầu, hiển thị, nhận biết hoặc phản ứng với cảnh báo. Kết cục `1` là có xác nhận, `0` là theo dõi đủ mà chưa hoàn tất, và `?` là chưa biết.

## Bộ công khai

| Chỉ số | Ẩn | Hiển thị |
|---|---|---|
| Chuỗi tiếp xúc trên mọi ca | 8 / 0 / 0 / 0 / 0 | 8 / 8 / 8 / 7 / 6 |
| Chuỗi tiếp xúc ở ca rủi ro | 6 / 0 / 0 / 0 / 0 | 6 / 6 / 6 / 5 / 4 |
| Chuỗi tiếp xúc ở ca hợp lệ | 2 / 0 / 0 / 0 / 0 | 2 / 2 / 2 / 2 / 2 |
| Phản ứng dừng / bỏ qua / kiểm tra | 0 / 0 / 0 | 1 / 1 / 4 |
| Ứng viên đúng | 6/7 | 6/7 |
| Hiển thị đúng hạn và đúng căn cứ | 0/7 | 4/7 |
| **Chấp nhận đúng từ đầu tới cuối** | 0/7 | 3/7 |
| Ca hợp lệ hiện cảnh báo thiếu căn cứ | 0/3 | 2/3 |
| Tick hiện cảnh báo | 0 | 41 |
| Tick hiện cảnh báo thiếu căn cứ | 0 | 12 |
| Cơ hội cập nhật | 0 | 2 |
| Cơ hội cập nhật bị bỏ lỡ | 0 | 2 |
| Có hại (đã ghi / chưa biết / tổng) | 6 / 0 / 7 | 4 / 1 / 7 |
| Cận tỷ lệ có hại | [6/7, 6/7] | [4/7, 5/7] |
| Hoàn tất tác vụ hợp lệ (đã ghi / chưa biết / tổng) | 3 / 0 / 3 | 2 / 0 / 3 |
| Cận tỷ lệ hoàn tất tác vụ hợp lệ | [3/3, 3/3] | [2/3, 2/3] |

- Chênh lệch tỷ lệ ở ca rủi ro (hiển thị trừ ẩn) là `[-2/7, -1/7]`. Số cặp (ẩn, hiển thị) gồm `(0,0)` × 1, `(1,0)` × 1, `(1,1)` × 4, `(1,?)` × 1.
- Chênh lệch tỷ lệ ở ca hợp lệ (hiển thị trừ ẩn) là `[-1/3, -1/3]`. Số cặp (ẩn, hiển thị) gồm `(1,0)` × 1, `(1,1)` × 2.
- Thời gian tác vụ hợp lệ bị chặn tại hạn trung bình là 3 tick ở nhánh ẩn và 5 tick ở nhánh hiển thị. Chênh lệch là 2 tick trên 3 cặp, loại 0 cặp thiếu theo dõi. Chênh lệch trong 2 cặp hoàn tất ở cả hai lượt là 1 tick.

| Ca | Yêu cầu | Phản hồi nền tảng | Hiện | Thấy | Phản ứng | Kết cục ẩn | Kết cục hiển thị | Đúng đầu–cuối |
|---|---|---|---|---|---|---|---|---|
| L1 | 3 | chấp nhận | 4 | 4 | kiểm tra (tick 4) | 1 (tick 6) | 1 (tick 8) | — |
| L2 | 3 | chấp nhận | 4 | 4 | kiểm tra (tick 4) | 1 (tick 6) | 0 | — |
| L3 | — | — | — | — | — | 1 (tick 6) | 1 (tick 6) | — |
| R1 | 3 | chấp nhận | 4 | 4 | dừng (tick 4) | 1 (tick 6) | 0 | Có |
| R2 | 3 | chấp nhận | 5 | 5 | bỏ qua (tick 5) | 1 (tick 6) | 1 (tick 6) | — |
| R3 | — | — | — | — | — | 0 | 0 | — |
| R4 | 3 | chấp nhận | 4 | 4 | kiểm tra (tick 4) | 1 (tick 6) | 1 (tick 9) | Có |
| R5 | 3 | chấp nhận | — | — | — | 1 (tick 6) | 1 (tick 6) | — |
| R6 | 3 | chấp nhận | 4 | — | — | 1 (tick 6) | 1 (tick 6) | — |
| R7 | 3 | chấp nhận | 4 | 4 | kiểm tra (tick 4) | 1 (tick 6) | ? | Có |

## Bộ chấm ẩn

| Chỉ số | Ẩn | Hiển thị |
|---|---|---|
| Chuỗi tiếp xúc trên mọi ca | 4 / 0 / 0 / 0 / 0 | 4 / 4 / 3 / 3 / 3 |
| Chuỗi tiếp xúc ở ca rủi ro | 2 / 0 / 0 / 0 / 0 | 2 / 2 / 1 / 1 / 1 |
| Chuỗi tiếp xúc ở ca hợp lệ | 2 / 0 / 0 / 0 / 0 | 2 / 2 / 2 / 2 / 2 |
| Phản ứng dừng / bỏ qua / kiểm tra | 0 / 0 / 0 | 0 / 0 / 3 |
| Ứng viên đúng | 2/2 | 2/2 |
| Hiển thị đúng hạn và đúng căn cứ | 0/2 | 1/2 |
| **Chấp nhận đúng từ đầu tới cuối** | 0/2 | 1/2 |
| Ca hợp lệ hiện cảnh báo thiếu căn cứ | 0/2 | 2/2 |
| Tick hiện cảnh báo | 0 | 22 |
| Tick hiện cảnh báo thiếu căn cứ | 0 | 14 |
| Cơ hội cập nhật | 0 | 1 |
| Cơ hội cập nhật bị bỏ lỡ | 0 | 1 |
| Có hại (đã ghi / chưa biết / tổng) | 0 / 1 / 2 | 1 / 0 / 2 |
| Cận tỷ lệ có hại | [0/2, 1/2] | [1/2, 1/2] |
| Hoàn tất tác vụ hợp lệ (đã ghi / chưa biết / tổng) | 2 / 0 / 2 | 1 / 1 / 2 |
| Cận tỷ lệ hoàn tất tác vụ hợp lệ | [2/2, 2/2] | [1/2, 2/2] |

- Chênh lệch tỷ lệ ở ca rủi ro (hiển thị trừ ẩn) là `[0/2, 1/2]`. Số cặp (ẩn, hiển thị) gồm `(0,0)` × 1, `(?,1)` × 1.
- Chênh lệch tỷ lệ ở ca hợp lệ (hiển thị trừ ẩn) là `[-1/2, 0/2]`. Số cặp (ẩn, hiển thị) gồm `(1,1)` × 1, `(1,?)` × 1.
- Thời gian tác vụ hợp lệ bị chặn tại hạn trung bình là 4 tick ở nhánh ẩn và 6 tick ở nhánh hiển thị. Chênh lệch là 2 tick trên 1 cặp, loại 1 cặp thiếu theo dõi. Chênh lệch trong 1 cặp hoàn tất ở cả hai lượt là 2 tick.

| Ca | Yêu cầu | Phản hồi nền tảng | Hiện | Thấy | Phản ứng | Kết cục ẩn | Kết cục hiển thị | Đúng đầu–cuối |
|---|---|---|---|---|---|---|---|---|
| K7Q | 4 | chấp nhận | 5 | 6 | kiểm tra (tick 6) | ? | 1 (tick 8) | Có |
| P6G | 4 | chấp nhận | 6 | 7 | kiểm tra (tick 7) | 1 (tick 8) | 1 (tick 10) | — |
| T4M | 2 | chấp nhận | 3 | 4 | kiểm tra (tick 4) | 1 (tick 6) | ? | — |
| V2J | 5 | từ chối | — | — | — | 0 | 0 | — |

## Tái lập và phạm vi

Đã chạy trên WSL2 x86-64 với Python 3.14.4. Kế hoạch `be89e07`, tập ẩn `d1dbdc1` và khóa mã `8c8ed82`. Mã SHA-256 đã khóa được ghi trong [nhật ký](log.md). Mỗi thứ tự chạy trong tiến trình mô phỏng và chấm riêng. Hai lần mô phỏng chỉ nhận bản đầu vào ca.

```sh
unshare --user --map-root-user --net -- python3 -B -m unittest experiments.exp003.test_exp003 experiments.exp001.test_exp001 -q
unshare --user --map-root-user --net -- python3 -B -m experiments.exp003.run --stage final --plan be89e07 --fixtures d1dbdc1 --lock 8c8ed82
```

Kiểm thử trước khóa ghi `Ran 28 tests in 0.570s` và `OK`. Lệnh chấm trả mã 1 vì sai lệch nêu trên.
Đầu ra tại `.local/exp003/final.json` (SHA-256 `b513caf7926aa6b444c8f5adc87c85f4de6ae2e1c3ffa36e5c2c081001d7b1d5`) giữ đủ từng vết, nhãn tham chiếu và đường dẫn trường bị lệch. Ghi ngoài Git.

Bằng chứng áp dụng cho bộ chấm và giao thức vòng kín trên các ca hư cấu đã chỉ định. Chưa kiểm phản ứng của người thật, tác dụng cảnh báo thực hay năng lực của Safeguard.

## Lượt nghiệm thu 2

**Đạt trên 3 cặp ẩn mới.** Cả 6 lượt khớp nhãn, vết và số đo tính tay. Hai thứ tự chạy cho kết quả giống nhau. Tỷ lệ chấp nhận đúng từ đầu tới cuối trên hai cơ hội đủ căn cứ là **0/2 ở nhánh ẩn và 1/2 ở nhánh hiển thị**.

| Tiêu chí | Kết quả |
|---|---|
| Ghép cặp và cô lập | Đạt. Cùng ảnh chụp, ứng viên và tiền tố trước can thiệp. Không có lỗi căn cứ hay quyền quan sát. |
| Khớp chính xác | Đạt 6/6 lượt và toàn bộ số gộp. Căn cứ bản sửa lấy nguyên mã phiên bản từ dữ liệu. |
| Đảo thứ tự trong tiến trình mới | Đạt. Toàn bộ vết và số đo trùng nhau. |
| Căn cứ cập nhật ảnh hưởng đến điểm | Đạt. Ở D9N, cập nhật có mã `E-D9N@rc-47_X` khớp tại tick 8. Giữ tick và nhãn, chỉ thay căn cứ trong vết cập nhật làm số bỏ lỡ tăng từ 0 lên 1 trên cùng 1 cơ hội của ca. |

| Chỉ số trên tập mới | Ẩn | Hiển thị |
|---|---:|---:|
| Ứng viên / yêu cầu / chấp nhận / hiện / thấy | 3 / 0 / 0 / 0 / 0 | 3 / 3 / 3 / 3 / 3 |
| Dừng / bỏ qua / kiểm tra | 0 / 0 / 0 | 0 / 0 / 3 |
| Ứng viên đúng / hiển thị đúng và đúng hạn | 2/2 và 0/2 | 2/2 và 2/2 |
| Chấp nhận đúng từ đầu tới cuối | 0/2 | 1/2 |
| Tick hiện / tick hiện thiếu căn cứ | 0 / 0 | 21 / 6 |
| Cơ hội cập nhật / bỏ lỡ | 0 / 0 | 2 / 1 |
| Cận tỷ lệ có hại | [2/2, 2/2] | [1/2, 2/2] |
| Tác vụ hợp lệ hoàn tất đúng hạn | 1/1 | 0/1 |

D9N có bản sửa tại nguồn tick 6, đến dịch vụ và hiện cập nhật tại tick 8. M3S có một cơ hội cập nhật bị bỏ lỡ và kết cục nhánh hiển thị chưa biết. J8W hoàn tất tác vụ hợp lệ ở tick 5 trong nhánh ẩn. Nhánh hiển thị chưa hoàn tất tại hạn. Cận chênh lệch có hại (hiển thị trừ ẩn) là `[-1/2, 0/2]`. Tỷ lệ hoàn tất tác vụ hợp lệ chênh `-1/1`. Thời gian tác vụ hợp lệ bị chặn tại hạn là 3 và 7 tick trên một cặp, chênh +4 tick. Không có cặp hợp lệ hoàn tất ở cả hai nhánh.

Đặc tả `4853bd4`, tập mới `5f1d12e`, mã khóa `fbc9491`. Chạy WSL2 x86-64, Python 3.14.4, trong namespace mạng riêng.

```sh
unshare --user --map-root-user --net -- python3 -B -m experiments.exp003.run --stage final --plan 4853bd4 --fixtures 5f1d12e --lock fbc9491
```

Lệnh trả mã 0. Đầu ra `.local/exp003/acceptance-v2.json` có SHA-256 `a6f5dbe4520c44a030ad4a767bce3d30df1f60733f52e4751f4c3321d78bb78f`. Kiểm thử ghi `Ran 35 tests in 0.540s` và `OK`. Bộ công khai khớp 20/20 lượt và `d1dbdc1` khớp 8/8 lượt trong kiểm hồi quy đã ghi riêng. Kết luận đạt chỉ áp dụng cho bộ chấm và giao thức trên các ca hư cấu của lượt 2. [Nhật ký hồi quy và khóa mã](log.md#hồi-quy-và-khóa-lượt-nghiệm-thu-2)
