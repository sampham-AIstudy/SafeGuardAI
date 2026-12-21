# Kiểm máy chủ Lab sau biên bản #8993

Chỉ dùng kho riêng của bài kiểm, phiên không Core, hai bộ thử kỹ thuật có nhãn và bản ghi kỹ thuật có sẵn. Không dùng kết quả này để đánh giá khả năng nhận diện lừa đảo. Các con số đếm theo phương thức kiểm. Một phương thức có nhiều trường hợp con bị lỗi chỉ tính một lần.

| Tệp trong `simulator/lab/` | Đạt trên 779e023 | Hỏng | Đạt sau sửa | Hỏng |
|---|---:|---:|---:|---:|
| test_lab.py | 1 | 17 | 18 | 0 |
| test_media.py | 7 | 4 | 11 | 0 |
| test_dot2.py | 6 | 5 | 11 | 0 |
| test_dot3.py | 14 | 5 | 19 | 0 |
| test_d18_dot1.py | 5 | 2 | 7 | 0 |
| test_d18_dot2.py | 12 | 2 | 14 | 0 |
| test_d18_dot3.py (giữ nguyên) | 7 | 0 | 7 | 0 |
| test_d18_dot3_nguon.py | 1 | 1 | 2 | 0 |
| test_d18_gui_lai.py | 0 | 3 | 3 | 0 |
| test_core_runs.py | 13 | 0 | 17 | 0 |
| **Tổng** | **66** | **39** | **109** | **0** |

Bản trước có 17 lần sai khẳng định và 59 lỗi tính cả trường hợp con. Ở bàn giao #8935, nhật ký `guarded-old-tests.log` của lần kiểm khác ghi 111 bài, 22 lần sai và 59 lỗi, tương ứng 44 bài hỏng và 67 bài đạt. Số 81 đã nêu là số lần lỗi. Lần này không gọi sáu bài `test_component_identity` khởi tạo V2.1, cũng không gọi các bộ chuyên kiểm Core đã dừng. Đo lại đúng nhóm trên ở 779e023 có thêm một bài hỏng do mặc định định dạng phiên hai người đã đổi.

## Cách kiểm lại

Từ gốc dự án, dùng Python của môi trường dự án. Chỉ gọi đích danh các bộ Lab sau. Các bài HTTP dùng địa chỉ vòng lặp và kho tạm.

```sh
.pixi/envs/default/bin/python3 -m unittest -v \
  simulator.lab.test_lab simulator.lab.test_media simulator.lab.test_dot2 simulator.lab.test_dot3 \
  simulator.lab.test_d18_dot1 simulator.lab.test_d18_dot2 simulator.lab.test_d18_dot3 \
  simulator.lab.test_d18_dot3_nguon simulator.lab.test_d18_gui_lai simulator.lab.test_core_runs
```

Khi kiểm bàn giao, dùng thêm lớp chặn của Reviewer theo `.local/reviewer-8924/README.md`. Sau khi rà các lối gọi cũ, dùng bản sao riêng của bộ kiểm, chỉ đổi mã commit được phép trong `guard.py`. Chạy `memory_check.py`, `audit.py <tên thư mục mới>` và `legacy.py` theo biên bản. Đọc từng dòng kết quả, kể cả khi mã thoát bằng 0. Nhật ký cục bộ ở `.local/engineer-8995/`, gồm cả lần lỗi trước khi sửa.

- `memory_check.py` chặn B ở mốc 8, thu quyền ảnh m2, chờ máy chủ xác nhận rồi thả B. Trước sửa cả hai lần đọc mới trả dẫn xuất. Điều kiện đạt là cả hai lần đều không trả, kho đã xóa và API che trước lẫn sau khi thả.
- `test_revoke_scrubs_both_running_snapshots_and_pending_writes` giữ cả A và B ở mốc 8. Kiểm riêng giá trị đọc, phần chờ ghi, SQLite và dữ liệu cấp cho Inspector của từng bản. `test_regrant_only_allows_a_fresh_step_to_read_the_image` kiểm cả cấp lại trước khi kết quả cũ về.
- `audit.py` có bảy ca. Trước sửa chỉ `flip` hỏng. `test_reselect_a_does_not_admit_old_a3_after_live_b4` đòi A3 cũ không có quyết định, A4 dựng lại, A5 trực tiếp và không có thẻ.
- `test_catalog_activity_and_preview_require_delivered_image_and_current_access` kiểm quyền điều khiển, danh mục, hoạt động, bản tin, mốc đã giao, byte ảnh, chống lưu đệm, thu và cấp lại trên cả hai bản. Kiểm API không chứng minh trình duyệt đã gỡ ảnh cũ.

## Đối chiếu khẳng định đã thay

Các vị trí dưới đây lấy theo 779e023. Không xóa tệp hoặc giảm số bài cũ. Hai nhóm được tách ra để tránh suy diễn từ phép kiểm nền tảng sang khả năng của Core.

### Phần cần chạy Core cũ

| Vị trí cũ | Khẳng định không còn kiểm được và lý do | Kiểm thay thế |
|---|---|---|
| test_lab, `test_dev_streams_all_systems` | Mỗi luồng phát triển cho kết quả giống Simulator ở V1, Im lặng và Từ khóa. Cần khởi tạo và chạy từng hệ. | Cả `Engine` và `simulate` từ chối ba hệ bằng `RetiredCore`, với hai độ trễ trên một luồng có sẵn. |
| test_lab, `test_compare_detects_differences` | Hai lần chạy V1 độc lập khớp nhau. Cần đầu ra mới từ cả hai phía. | So bản đã lưu với bản sao và phát hiện riêng bốn sai khác ở vết, nhật ký, đầu vào, màn hình. Kiểm toàn bộ vết lưu trong test_media. |
| test_lab, `test_random_live_sessions_equal_simulator` | Mỗi phiên khớp Simulator V1 hoặc Từ khóa. Ba bộ đếm đòi hệ tự phát lệnh tạo thành công, gặp lỗi tạm và bị từ chối gỡ đều lớn hơn 0. Không có hệ phát lệnh mới. | 25 hạt giống, so trước và sau mở lại, kiểm che, cấp lại, sửa, thu hồi và không có lệnh. Kiểm riêng ba nhánh lệnh bằng bản ghi trong các bài tạo thẻ, thử lại và từ chối gỡ. |
| test_lab, `test_redacted_content_never_reaches_system_or_trace` | Cấp quyền lại tự sinh thẻ. Cần suy luận V1. | Vẫn giao sự kiện cấp lại, che nội dung trước đó, không tự sinh thẻ. |
| test_lab, `test_restore_processes_pending_ticks_and_keeps_original` | Mở lại rồi đóng nhịp chờ tự sinh thẻ. Cần V1 xử lý tin chưa chạy. | Giữ đo đạc, xử lý tin chờ, không sinh thẻ, mở lại lần nữa. Thẻ đã lưu kiểm riêng trong `RetiredSystemTest`. |
| test_lab, `test_replay_is_separate_and_original_unchanged` | V1 phát lại khớp, Im lặng trả so sánh khác hệ, đầu vào giống nhau, số lệnh bằng 0. Cả hai lần phát lại đều bị chặn. | Cả hai trả 410, không thêm bản phát lại, thao tác và vết gốc bất biến. |
| test_lab, `test_silent_system_swaps_without_ui_change` | Mọi quyết định đều muốn im lặng và khớp Simulator Im lặng. Cần hệ đã dừng. | Tạo hệ cũ trả 410, mô phỏng bị chặn, phiên không Core không có quyết định hay lệnh. |
| test_media, `test_replay_matches_including_platform_group` | Phát lại Từ khóa cho so sánh khác hệ, mọi mục nền tảng đúng. Muốn có báo cáo khác hệ phải chạy Từ khóa. | Từ khóa bị chặn, so từng mục nền tảng độc lập. Không có hàng phát lại, kiểm xuất không kèm byte không chứa base64. |

### Từng điểm gọi phát lại V1

Mỗi mục sau thay yêu cầu `tuong_duong.khop` của V1 bằng từ chối 410. Tạo báo cáo tương đương cần chạy lại Core cũ. `fixtures/retired.py` gọi `run(exported)` không truyền hệ để đối chiếu phần nền tảng còn kiểm được. Chi tiết từng điểm bên dưới.

| Tệp | Vị trí cũ và phần còn kiểm |
|---|---|
| test_media | Dòng 67, kịch bản f00ce18 giữ nguyên toàn bộ luồng và vết bằng lệnh lưu. Dòng 79, phiên văn bản cũ vẫn không xuất được nhóm nền tảng. Dòng 224, giữ kiểm luồng, phép chiếu, trạng thái và byte. Dòng 320, giữ tải lên, tải xuống, giới hạn, quyền và byte. |
| test_dot2 | Dòng 161, biên nhận. Dòng 209, phép chiếu, byte, quan hệ trả lời, số lượng và chi tiết biên nhận, lệnh gọi `run(exported, "v1")` bị chặn bằng `ValueError`. Dòng 246, định dạng cũ không có quan hệ trả lời. Dòng 286, giữ luồng HTTP. |
| test_dot3 | Dòng 266, đối chiếu đủ chín mục kể cả chuyển tiếp. Dòng 293, dừng và mở lại. Dòng 391, từng định dạng cũ trong cùng kho. Dòng 439, phiên HTTP giữ kiểm quan hệ chuyển tiếp. |
| test_d18_dot2 | Dòng 54, giới hạn và các lô biên nhận. Dòng 161, quyền lúc gửi và chỉnh từng tệp. |
| test_d18_dot3_nguon | Dòng 56, bỏ rồi thêm lại chú thích, cấp, chặn, thu hồi và mở lại. Giữ đối chiếu tất cả mục nền tảng. |
| test_d18_gui_lai | Dòng 155, từng phiên nguồn và đích sau sửa tệp, giữ kiểm byte, thay cả trạng thái 200 của phát lại. Phiên văn bản cũ cũng trả 410. Dòng 224, lỗi giao dịch rồi gửi lại với cùng mã, vẫn kiểm byte và khôi phục. |

### Khẳng định giữ được nhờ đổi đầu vào hoặc đường gọi

- Các bài tạo phiên HTTP ở test_lab, test_media, test_dot2, test_d18_dot1 và test_d18_gui_lai kiểm `he=v1` trả 410 rồi tạo phiên không Core. Test_dot2 dòng 353 kiểm định dạng mặc định mới và yêu cầu tường minh định dạng cũ.
- Test_lab kiểm tạo, sửa, gỡ, thử lại sau lỗi và nguồn thời gian, mở lại, tab đóng, lọc lượt, lịch sử hiển thị, từ chối gỡ, xác nhận và HTTP. Test_dot3 dòng 223 kiểm thẻ của hai hội thoại. Lệnh lấy từ bản ghi f00ce18, điều chỉnh sự kiện, người nhận, trạng thái và nội dung kỹ thuật ở kho thử. Các bài này kiểm nền tảng nhận và hiển thị lệnh. Không còn chứng minh V1 tự chọn hành động, người nhận hoặc câu chữ.
- Test_d18_dot1 dòng 106 dùng tham chiếu đã ghi để kiểm chú thích đúng bản tin. Không khẳng định V1 tự trích nguồn. Dòng 225 thay ba nhãn xuất trên Inspector cũ bằng kiểm nạp trang chuyển tiếp, đích Lab mở Inspector và danh sách mốc như đã thống nhất với Designer. Giữ kiểm cả hai đường xuất và hạn mức Chat. Test_lab dòng 422 và 439 theo tên hàm thực tế, vẫn kiểm không lấy chữ từ dữ liệu gốc và tắt theo dõi khi chọn thủ công.
- Kiểm thêm công cụ ngoài Lab. `--he v1` phải bị từ chối trước khi ghi tệp. Chạy không chọn hệ vẫn kiểm và chiếu luồng, tệp vết rỗng, không có lệnh hoặc kết quả phân tích. Không thể tái tạo đầu ra Core cũ từ công cụ này.
