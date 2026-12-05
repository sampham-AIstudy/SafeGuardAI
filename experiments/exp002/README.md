# EXP-002 · nguyên mẫu truy xuất căn cứ

Nguyên mẫu nghiên cứu theo [kế hoạch](../../docs/experiments/EXP-002-hybrid-retrieval/plan.md). Chạy từ gốc repository trên Linux với mạng bị cô lập. Chạy `--stage dev` đọc dữ liệu đã commit ở `dev/`. Hai tệp JSON Lines tuân theo [hợp đồng fixture](../fixtures/exp002/README.md).

```sh
py=.local/exp002-probe/.pixi/envs/default/bin/python
unshare --user --map-root-user --net -- "$py" -B -m unittest experiments.exp002.test_exp002 -q
TOKENIZERS_PARALLELISM=false OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=4 \
  unshare --user --map-root-user --net -- "$py" -B -m experiments.exp002.run --stage dev
```

Mô hình, tokenizer và môi trường ở `.local/exp002-probe/` như [báo cáo tiền kiểm](../../docs/topics/representation/exp002-technical-options.md#tiền-kiểm-cục-bộ). Chương trình so hai SHA-256 trước khi nạp phiên E5. Mỗi nhánh chạy trong tiến trình riêng để đo RSS đỉnh. Tiến trình này nhận dữ kiện quan sát qua stdin, và phần chấm ghép nhãn trong tiến trình cha.

Chỉ chạy `--stage test --reviewed-plan <commit-được-Reviewer-chấp-nhận>` khi có chấp nhận cho đúng bản kế hoạch, hai tệp tập chấm đã commit và [nhật ký](../../docs/experiments/EXP-002-hybrid-retrieval/log.md) đã đăng ký đúng digest tham số. Người chạy đối chiếu chấp nhận trong biên bản. Chương trình kiểm blob kế hoạch, log và cả hai đường dẫn Git trước khi đọc tệp chấm. Có thể xem digest mà không đọc fixture bằng `python3 -B -m experiments.exp002.run --print-parameter-digest`.

Đầu ra JSON ghi theo `K=1,3,5,10`, gộp và bốn ô. `typed`, `vector` và `hybrid` là ba nhánh chính. `route` là đối chứng bổ sung, chọn đúng một trong hai nhánh đơn theo việc trích được khóa bên nhận. Chi phí ca gồm ảnh chụp tiền tố, dựng biểu diễn, xếp hạng và xác minh tại `K` đang xét. RSS, thời gian khởi tạo, tổng thời gian chạy và số đoạn bị cắt token báo chung theo tiến trình.
