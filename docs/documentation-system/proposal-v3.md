# Đề xuất kiến trúc nền tảng tri thức Safeguard (bản 3)

> **Bản lưu để đối chiếu, không phải quy ước hiện hành.** Một số quy ước dưới đây đã đổi sau đợt kiểm tra thứ hai của Reviewer, ví dụ quy tắc riêng tư và cách ghi đề xuất. Quy ước hiện hành nằm ở [docs/README.md](../README.md).

**Trạng thái:** người dùng đã duyệt định hướng ngày 04/12 (bản 3.1 đã thêm 4 góp ý của người dùng). Đang chờ Reviewer kiểm tra trước khi tạo tài liệu trong repo. Chưa tạo tệp nào trong repo `mini-safeguard`.
**Ngày:** 04/12/2026 · **Người viết:** Research Lead
**Thay cho:** bản 2 (nằm ngoài repo, tại `/home/g3m/OpenBot/Shared/safeguard-refs/doc-ia-proposal.md`).
**Căn cứ:**
- [Nghiên cứu 1](research-1-pstack-and-methods.md): pstack, ADR, sổ thực nghiệm.
- [Nghiên cứu 2](research-2-ia-km-context.md): Information Architecture, Knowledge Management, Context Engineering.
- Phản hồi của người dùng ngày 04/12.

## 0. Tóm tắt

Bản 2 tổ chức tài liệu như một bộ sổ ghi chép. Bản 3 đổi trọng tâm sang **tri thức theo chủ đề**:

- **Bài chủ đề là nơi hiểu biết lớn dần.** Mỗi bài tổng hợp (synthesis) trả lời một câu hỏi lớn của Safeguard. Bài nêu điều đã biết, chỗ các nguồn đồng thuận, chỗ mâu thuẫn, hệ quả cho Safeguard và điều còn thiếu. Mỗi luận điểm dẫn tới từng căn cứ.
- **Đơn vị nguyên tử là những gì kiểm chứng được.** Gồm định nghĩa, điều một nguồn báo cáo, giả thuyết, câu hỏi, giả định, kết quả thực nghiệm và quyết định. Chúng nằm ở nơi tự nhiên nhất, phần lớn ngay trong bài chủ đề, nên không bị tách thành các ghi chú rời rạc.
- **Đọc được nhiều tầng:** tổng thể → vấn đề → cơ chế → phương pháp → bằng chứng → chi tiết kỹ thuật. Có nhiều lối vào: trang mở đầu, bản đồ chủ đề (Maps of Content), tìm kiếm toàn văn và trạng thái dự án.
- **Liên kết có nghĩa.** Mỗi liên kết nói rõ quan hệ: giải thích, phụ thuộc, dùng phương pháp, dẫn xuất từ, ủng hộ, phản bác hoặc thay thế.
- **Quy ước tối thiểu.** Chỉ giữ metadata và mã định danh nào phục vụ một việc cụ thể là tìm, lọc, kiểm hoặc tham chiếu lâu dài. Bỏ các ngưỡng số dòng và số tệp, bỏ việc bắt buộc mọi thứ có mã, bỏ việc ghi một thay đổi vào nhiều sổ.

## 1. Nguyên tắc

1. **Tổ chức theo bản chất và quan hệ của nội dung.** Số lượng tệp không phải tiêu chí. Tách tệp khi một nội dung có mục đích, phạm vi hoặc nhịp thay đổi riêng. Gộp khi tách ra làm người đọc phải tự ghép lại.
2. **Một nơi gốc cho mỗi căn cứ, nhưng được tổng hợp tự do.** Một kết quả hay một trích dẫn chỉ được ghi đầy đủ một lần. Bài tổng hợp được phép diễn giải và kết hợp nhiều căn cứ thành hiểu biết mới, miễn là dẫn về căn cứ, không chép lại nguyên văn. Làm vậy tránh được cả trùng lặp lẫn phân mảnh.
3. **Tách căn cứ khỏi diễn giải.** Phần nguồn chỉ ghi điều nguồn nói. Diễn giải của nhóm nằm trong bài chủ đề và được gắn nhãn: dữ kiện, suy luận, giả định, giả thuyết, đề xuất, quyết định hoặc chưa biết.
4. **Mở dần chi tiết, nhưng không bắt đi theo một luồng cố định.** Đầu mỗi tài liệu và mỗi mục lớn là kết luận cùng các điều kiện quan trọng. Kết quả tìm kiếm được phép mở thẳng một bằng chứng.
5. **Quy ước phải trả lời được câu hỏi "giúp việc gì?"** Không trả lời được thì bỏ. Chỉ thêm công cụ như chỉ mục tự sinh, tìm ngữ nghĩa hay đồ thị khi đo được rằng cách cơ bản không đủ.
6. **Cấu trúc lớn dần cùng hiểu biết.** Các chủ đề và cấu trúc ban đầu chỉ là điểm xuất phát. Khi hiểu biết thay đổi, nhóm thêm, tách, gộp hoặc tổ chức lại chủ đề để phản ánh đúng bản chất và quan hệ của tri thức. Mỗi lần tổ chức lại thì làm ba việc:
   - Dùng `git mv` để giữ lịch sử của tệp.
   - Sửa các liên kết bị ảnh hưởng, tìm chúng bằng `rg`.
   - Ghi một dòng vào "Lịch sử hiểu biết" của `system/overview.md`: đổi gì và vì sao.
7. **Mức hình thức hóa đi theo mức hiểu biết.** Một ý tưởng, câu hỏi hay giả thuyết được phép bắt đầu ở dạng phác thảo. Nhóm chỉ thêm điều kiện bác bỏ, tiêu chí trả lời hay phương pháp kiểm khi chúng đã đủ rõ để kiểm chứng, hoặc khi một thực nghiệm hay một quyết định cần dựa vào chúng.
8. **Tài liệu phục vụ nghiên cứu, không phải mục tiêu.** Đánh giá và cải thiện hệ thống tài liệu theo vấn đề thực tế gặp khi dùng. Việc này không phải điều kiện để tiếp tục nghiên cứu Safeguard.

## 2. Các loại nội dung và đơn vị tri thức

| Loại nội dung (đáp ứng nhu cầu nào trong 7 nhu cầu) | Đơn vị | Dạng | Vị trí đề xuất |
|---|---|---|---|
| Mục đích, tầm nhìn, định hướng nền tảng (1) | Tầm nhìn; nguyên tắc nền tảng | Văn bản ổn định | `docs/vision.md` |
| Tổng thể hệ thống (2) | Bức tranh tổng thể: năng lực, các vùng vấn đề, quan hệ giữa chúng | Tổng hợp cấp cao nhất, có sơ đồ | `docs/system/overview.md`, `capabilities.md` |
| Hiểu biết theo vấn đề (2) | Bài chủ đề: một câu hỏi lớn, ví dụ biểu diễn thông tin, mạng thông tin, suy luận mở, thu hồi cảnh báo, đo lường, quyền riêng tư | Tổng hợp, sửa tại chỗ (living) | `docs/topics/<chủ-đề>/README.md` cùng các bài con |
| Cơ chế, khái niệm (2, 3) | Bài về một cơ chế hoặc khái niệm, ví dụ belief revision, embeddings đa phương thức | Giải thích, dẫn nguồn | Bài con trong chủ đề liên quan nhất; chủ đề khác chỉ liên kết tới |
| Tri thức từ nguồn (3) | Ghi chú nguồn: nguồn nói gì, trong điều kiện nào, giới hạn gì | Nguyên tử, chỉ ghi điều nguồn nói | `docs/sources/<nguồn>.md` cho nguồn quan trọng; `docs/sources/README.md` là danh mục |
| Giả định, giả thuyết, câu hỏi (4) | ASM, HYP, Q | Nguyên tử, có mã và trạng thái | Mục riêng "Câu hỏi và giả thuyết" trong bài chủ đề tương ứng; danh sách toàn dự án sinh bằng tìm kiếm |
| Quyết định và căn cứ (5) | Bản ghi quyết định D<n> | Nguyên tử, chỉ ghi thêm (append-only) | `docs/decisions.md`, theo skill hiện có (xem §6) |
| Phân tích để ra quyết định (5) | So sánh phương án, đánh đổi, bằng chứng | Tổng hợp | Trong bài chủ đề liên quan, hoặc một bài phân tích riêng mà D<n> dẫn tới |
| Thực nghiệm, phương pháp, dữ liệu (6) | EXP, MTH, DS | Nguyên tử: kế hoạch chốt trước, nhật ký, kết quả | `docs/experiments/` |
| Trạng thái dự án (7) | Giai đoạn, phạm vi, điểm nghẽn | Ghi đè | `docs/state.md`, theo skill hiện có |
| Thuật ngữ | Định nghĩa, bí danh Việt–Anh–không dấu | Nguyên tử | `docs/system/glossary.md` |

**Vì sao giả thuyết và câu hỏi nằm trong bài chủ đề thay vì sổ riêng?** Một giả thuyết chỉ có nghĩa trong vấn đề sinh ra nó. Để nó trong bài chủ đề giữ được ngữ cảnh và chống phân mảnh. Tính tách bạch vẫn được bảo đảm theo ba cách:
- Giả thuyết và câu hỏi nằm trong mục riêng, có mã và trạng thái.
- Một mục có thể bắt đầu ở trạng thái `phác thảo`. Khi mục được kiểm chứng hoặc được dùng làm căn cứ, nó được bổ sung điều kiện bác bỏ hoặc tiêu chí trả lời (nguyên tắc 7).
- Danh sách toàn dự án lấy được bằng một lệnh tìm, ví dụ `rg "^### (HYP|Q|ASM)-" docs`, hoặc bằng chỉ mục tự sinh khi cần lọc thường xuyên.

## 3. Cấu trúc khởi đầu

Đây là điểm xuất phát, sẽ lớn dần theo hiểu biết, không phải khung cố định.

```text
docs/
├── README.md            # Điểm vào: Safeguard là gì (3–5 câu), bản đồ cấp cao, cách tìm, quy ước ngắn
├── state.md             # Trạng thái (skill project-state)
├── decisions.md         # Nhật ký quyết định (skill project-state)
├── vision.md            # Tầm nhìn và định hướng nền tảng
├── system/
│   ├── overview.md      # Tổng thể: năng lực ↔ vấn đề ↔ chủ đề, sơ đồ, đi tiếp đâu
│   ├── capabilities.md  # Các năng lực cần có
│   └── glossary.md      # Thuật ngữ và bí danh
├── topics/              # Mỗi vùng vấn đề một thư mục; README.md là bài tổng hợp và bản đồ của chủ đề
│   ├── representation/  # Biểu diễn thông tin đa phương thức
│   ├── information-network/
│   ├── fact-vs-interpretation/
│   ├── reasoning/       # Suy luận mở, bằng chứng và phản chứng, đánh giá độc lập
│   ├── warning-lifecycle/
│   ├── information-gathering/
│   ├── integration-privacy/
│   └── evaluation/
├── sources/             # Ghi chú nguồn và danh mục nguồn
└── experiments/
    ├── README.md        # Danh mục thực nghiệm
    ├── methods.md       # MTH: chỉ số, cách chấm
    ├── datasets.md      # DS: nguồn, phiên bản, giấy phép, mức riêng tư, vị trí ngoài git
    └── EXP-001-<slug>/  # plan.md (chốt trước khi chạy), log.md, results.md
```

Các chủ đề ban đầu lấy từ 10 vấn đề trong bản phân tích ngày 04/12. Danh sách chủ đề có thể đổi khi hiểu biết đổi; bản đồ trong `overview.md` ghi lại lý do của mỗi lần đổi.

## 4. Cấu trúc một bài chủ đề

```markdown
# <Câu hỏi lớn của chủ đề>
Tóm tắt: hiểu biết hiện tại trong 3–6 câu, kèm điều kiện quan trọng và mức chắc chắn.
Bí danh: <từ khóa Việt, Anh, không dấu mà người đọc hay dùng>
Rà soát lần cuối: <ngày>

## Vì sao vấn đề này quan trọng với Safeguard      (liên kết tới năng lực, vấn đề phụ thuộc)
## Hiểu biết hiện tại                               (tổng hợp: đồng thuận, mâu thuẫn, giải thích, hệ quả)
## Các hướng tiếp cận và đánh đổi                   (mỗi hướng dẫn tới bài con hoặc nguồn)
## Câu hỏi và giả thuyết                            (### Q-…, ### HYP-… có trạng thái và lịch sử ngắn)
## Bằng chứng và thực nghiệm liên quan              (liên kết kèm quan hệ: ủng hộ HYP-…, phản bác …)
## Điều còn thiếu
## Lịch sử hiểu biết                                (chỉ ghi thay đổi về ý nghĩa: ngày, đổi gì, vì sao, căn cứ)
```

## 5. Tìm kiếm và đọc theo tầng cho agent (Context Engineering)

**Mức tối thiểu, dùng ngay:**
1. Trang `docs/README.md` ngắn, dẫn tới `state.md`, `overview.md` và cách tìm.
2. Tìm toàn văn `rg` hoặc `git grep` kèm tiêu đề mục. Tiêu đề viết theo nội dung và câu hỏi. Dòng "Bí danh" chứa từ Việt, từ Anh và cách viết không dấu, để agent tìm được khi chưa biết tên tệp hay mã.
3. Bản đồ chủ đề: `overview.md` và `README.md` của từng chủ đề, viết theo kiểu biên tập (curated). Bản đồ giải thích nên bắt đầu đọc từ đâu và vì sao, không chỉ liệt kê tệp.
4. Đọc theo tầng. Agent đọc tóm tắt trước, rồi đọc mục cần thiết, rồi lần theo liên kết. Không nạp cả kho tài liệu vào ngữ cảnh, vì nghiên cứu cho thấy mô hình dùng kém thông tin nằm giữa ngữ cảnh dài (lost-in-the-middle, context rot).

**Chỉ thêm khi đo thấy cần:**
- Script sinh danh mục, liên kết ngược (backlinks) và danh sách HYP/Q theo trạng thái: thêm khi việc gom bằng tay bắt đầu sai hoặc tốn công.
- Tìm lai (hybrid search, BM25 kết hợp embeddings chạy cục bộ): thêm khi đo thấy tìm toàn văn hay bỏ sót các cách diễn đạt khác.
- GraphRAG, tóm tắt nhiều tầng tự động (RAPTOR): chưa cần ở quy mô vài chục đến vài trăm tài liệu. Chưa có bằng chứng về lợi ích ở quy mô này.

## 6. Metadata và mã định danh: chỉ giữ những gì có công dụng

| Thành phần | Công dụng | Áp dụng cho |
|---|---|---|
| Tiêu đề theo nội dung và câu hỏi | Chọn đúng mục khi tìm | Mọi tài liệu và mục |
| Tóm tắt đầu tài liệu | Quyết định có cần đọc tiếp không | Mọi tài liệu, trừ nhật ký |
| Bí danh | Tìm khi chưa biết từ chính xác | Bài chủ đề, khái niệm, thuật ngữ |
| Trạng thái hiệu lực (hiện hành / đã thay thế) | Không dùng nhầm hiểu biết cũ | Tài liệu bị thay thế, quyết định |
| Mã ổn định: HYP, Q, ASM, D, EXP, MTH, DS | Tham chiếu lâu dài, kể cả khi đổi tên hay chuyển chỗ; tìm được bằng lệnh tìm | Chỉ các đơn vị nguyên tử được dẫn tới nhiều lần. Bài chủ đề và khái niệm dùng đường dẫn, không cần mã |
| Nguồn và phiên bản | Kiểm lại căn cứ | Ghi chú nguồn, kết quả thực nghiệm |
| Ngày rà soát | Biết tổng hợp nào có thể đã cũ | Bài chủ đề |

**Bỏ so với bản 2:**
- Khối front-matter bắt buộc cho mọi tệp.
- Mã cho mọi thứ (CAP, PRB, PRN, SRC).
- Ngưỡng 400 dòng và 4 tệp.
- Bắt buộc đi theo một thứ tự đọc cố định.

**Truy nguyên thay đổi:**
- Lịch sử từng dòng: git.
- Thay đổi về ý nghĩa: mục "Lịch sử hiểu biết" của bài chủ đề.
- Trạng thái giả thuyết và câu hỏi: dòng lịch sử ngay dưới mục.
- Quyết định: `decisions.md`, chỉ ghi thêm.

## 7. Quyền sửa và riêng tư

- **`state.md`, `decisions.md`, `vision.md`:** Research Lead sửa, sau khi người dùng duyệt.
- **Bài chủ đề và bài con:** mọi thành viên được viết.
  - Research Lead giữ tính nhất quán của bản đồ và phần tổng hợp.
  - Reviewer kiểm tra khi một kết luận quan trọng thay đổi.
- **Ghi chú nguồn:** Researcher là chính.
- **Thực nghiệm:** người thực hiện viết. Reviewer kiểm tra kế hoạch trước khi chạy và kết quả sau khi chạy.
- **Riêng tư:** không chép nội dung hội thoại vào tài liệu. Chỉ dẫn tới mẫu bằng mã bộ dữ liệu và mã mục; dữ liệu thô nằm ngoài git.

## 8. Ngôn ngữ

- Tài liệu viết bằng tiếng Việt có dấu. Thuật ngữ khó dịch chính xác thì giữ tiếng Anh, hoặc ghi tiếng Anh trong ngoặc.
- Tên tệp và thư mục dùng tiếng Anh không dấu để ổn định khi gõ lệnh và khi liên kết.

## 9. Kiểm chứng

**Không chặn nghiên cứu.** Hệ thống tài liệu được cải thiện theo vấn đề thực tế gặp khi dùng:
- Không tìm ra thông tin.
- Đọc phải quá nhiều.
- Phải sửa nhiều chỗ cho một thay đổi.
- Thông tin cũ bị dùng nhầm.

Gặp vấn đề nhỏ thì sửa ngay. Gặp vấn đề về cấu trúc thì ghi vào "Lịch sử hiểu biết" của `system/overview.md` kèm cách sửa.

Phép thử có kiểm soát dưới đây chỉ làm khi các vấn đề trên lặp lại, hoặc trước khi thêm công cụ ở §5:

- **Cách thử:** trên kho đã khởi tạo, giao cho agent chưa có ngữ cảnh các câu hỏi tự nhiên, không nêu tên tệp hay mã. Ví dụ:
  - Vì sao chưa chọn cấu trúc mạng thông tin?
  - Bằng chứng nào chống lại cách biểu diễn hai lớp?
  - Kết quả X được đo bằng phương pháp nào?
- **Đo:**
  - Có tìm đúng không.
  - Có dẫn đúng căn cứ không.
  - Có nhận ra chỗ thiếu căn cứ không.
  - Đã đọc bao nhiêu ngữ cảnh.
  - Phải sửa bao nhiêu chỗ khi đưa vào một kết quả mới trái với hiểu biết cũ.
- **So sánh hai cấu hình:**
  - Chỉ tìm toàn văn.
  - Tìm toàn văn cộng bản đồ chủ đề và bí danh.
- **Tiêu chí:** chốt trong `plan.md` trước khi chạy. Kết quả quyết định có thêm công cụ ở §5 hay không.

## 9b. Chỉ dẫn kênh và skill

- **Chỉ dẫn kênh (Channel Instructions):** giữ nguyên, chỉ chứa nội dung ổn định, theo yêu cầu của người dùng.
- **Hướng dẫn tìm và đọc tài liệu:** nằm trong `docs/README.md`. Đây là tài liệu hướng dẫn cho mọi thành viên, gồm cách bắt đầu, cách tìm, quy ước ngắn và cách tổ chức lại chủ đề.
- **Skill `project-state` của Lead:** sửa bốn điểm đã được duyệt.
  - Nội dung viết bằng tiếng Việt.
  - Thêm dòng `Phương án đã xét` và `Phân tích`.
  - Đổi `Spec` thành `Căn cứ hiện hành`.
  - Thêm dòng `Đọc tiếp`.

## 10. Chưa kiểm chứng

- Hiệu quả tìm kiếm trên kho Safeguard.
- Độ bao phủ Việt–Anh–không dấu của bí danh.
- Cách các agent trong kênh nạp chỉ dẫn.
- Bản đề xuất này chưa được Reviewer kiểm tra độc lập.
