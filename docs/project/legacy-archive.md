# Khôi phục hồ sơ cũ

## Mốc trước đợt dọn 22/12/2026

Tag cục bộ `archive/pre-clean-2026-12-22` trỏ tới `da80ad24f8da493b783f002c8a60acf445ffc4c5`. [Bài học](bai-hoc.md) dẫn đúng bản này. Tag có thể chưa có ở máy khác. Nếu kho có commit, có thể tra trực tiếp mà không đổi nhánh.

```sh
git show da80ad2:docs/experiments/EXP-002-hybrid-retrieval/results.md
git ls-tree -r --name-only da80ad2 -- docs/experiments experiments evaluation
```

Bản lưu riêng của Lead ở `backups/mini-safeguard-pre-clean-2026-12-22/history.bundle` ngoài kho. Từ thư mục chứa bundle, chọn tên thư mục đích mới. Chạy bước checkout **trong bản sao** vì bundle lưu tag, sau khi nhân bản thư mục làm việc có thể trống.

```sh
git clone --no-checkout history.bundle mini-safeguard-archive
cd mini-safeguard-archive
git checkout archive/pre-clean-2026-12-22
git rev-parse HEAD
git ls-tree -r --name-only HEAD | wc -l
```

Đối chiếu SHA ở trên và 1.102 tệp. Bản kiểm phục hồi độc lập khớp cây Git, 302/303 bài không cần mô hình đạt. Một bài trí nhớ cũ còn gọi thao tác đổi quyền đã bỏ. Đây không phải bản sao trọn môi trường.

Bundle nằm trên cùng máy và không chống mất ổ đĩa. Nó không chứa dữ liệu riêng, bộ chấm riêng, trọng số, kho phiên, vết trong `.local/` hoặc phiếu độc lập ngoài Git. Một số báo cáo chỉ phục hồi được kết luận và mã, chưa đủ đầu vào để chạy lại.

## Mốc trước đợt tổ chức lại 05/12/2026

**Dữ kiện.** Tag chú giải cục bộ `archive/pre-reorg-2026-12-05` trỏ tới commit `5822121beda62f0aa7e03de6b77130899426f6c2` trên `g3m`. Git bundle riêng ngoài repository chứa tag và toàn bộ lịch sử tới commit này. Hồ sơ tổ chức lại nằm ở Git 9d370ed (D10). Hồ sơ khảo sát tại `da80ad2:docs/project/repository-survey.md`.

Ví dụ lệnh đọc mã cũ qua SHA mà không cần đổi nhánh:

```sh
git ls-tree -r --name-only 5822121 -- src tests evaluation
git show 5822121:src/safeguard/partner_demo.py
git show 5822121:src/safeguard/service/http.py
git show 5822121:pixi.toml
```

### Bản sao và kiểm phục hồi

Bản sao nằm trong thư mục riêng `backups/mini-safeguard-pre-reorg-2026-12-05/` tại vùng làm việc của Engineer trên cùng máy. Thư mục quyền `0700`, hai bản lưu quyền `0600`. `git-anchor.txt` ghi SHA và tag. `SHA256SUMS` ghi checksum của `history.bundle` và `local-inputs.tar`. `restore-verification.log` ghi kết quả trích xuất và khôi phục. Bản lưu đầy đủ nằm ngoài Git.

- **Git.** `sha256sum -c SHA256SUMS`, `git bundle verify` và `git fsck --full --no-reflogs` đều đạt. Nhập bundle vào kho Git rỗng trong thư mục tạm, kiểm đúng commit, đối chiếu các mục do `git ls-tree` trả về rồi giải nén được 263 tệp được theo dõi ngoài tài liệu.
- **Tài nguyên ngoài Git.** Khôi phục từ tar vào thư mục tạm rồi đối chiếu kích cỡ, SHA-256, quyền và đích symlink của các mục. Khớp 29 tệp benchmark, 15 tệp QC/scorer riêng, 1 mô hình Whisper, 9 tệp kết quả kiểm cũ và prefix Pixi gồm 24.279 tệp thường, 2.969 symlink. Dữ liệu benchmark chỉ được sao chép và băm để xác minh bản sao.
- **Chạy lại bản cũ.** Cây đã phục hồi dùng Python 3.14.4 từ prefix Pixi `speech` đã phục hồi và Whisper Tiny đã lưu. Lệnh tương đương `python -I -B tests/run_checks.py --output-dir <thư-mục-kết-quả>` với `SAFEGUARD_TEST_SPEECH_MODEL` trỏ tới bản phục hồi. Kết quả `Ran 675 tests in 17.960s`, `OK (skipped=3)`, 1.858 ca con, 23/23 ca kiểm schema, 0 lỗi và 0 lần truy cập benchmark bị chặn trong suite. Chạy với môi trường biến được giới hạn; các test dùng fixture tổng hợp.

### Phạm vi dọn và giới hạn

Đợt dọn đã đưa `src/`, `tests/`, manifest/lock Pixi gốc, `pyproject.toml` và `pytest.ini` của implementation cũ ra khỏi cây hiện hành và giữ nguyên audit, danh mục đánh giá, quy tắc bỏ qua dữ liệu, benchmark/QC gốc và môi trường cục bộ. Reader và test cũ có thể truy xuất từ snapshot để cân nhắc tái sử dụng theo nhu cầu.

Phép kiểm xác nhận phục hồi mã, tệp và lần chạy tổng hợp trên máy hiện tại. Chưa thử phục hồi trên máy thứ hai, cài lại gói từ nguồn bên ngoài hoặc chạy dữ liệu đánh giá. Bản sao cùng máy chưa bảo vệ đủ trước sự cố mất ổ đĩa.
