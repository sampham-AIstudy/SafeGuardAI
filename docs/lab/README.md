# Sessions: tạo tình huống và xem Core xử lý

**Sessions là nơi bạn tự đóng vai để dựng một cuộc nhắn tin, rồi xem Core nhận và trả lời gì.** Mọi thứ chạy trên máy bạn, chỉ dùng nội dung hư cấu. Hiện chưa có Core, nên bạn dựng, lưu và trình diễn được tình huống, còn cảnh báo thật thì chưa có.

| Bạn muốn | Đọc mục |
|---|---|
| Mở lại các phiên đang có | [Mở lại Lab đang dùng](#mở-lại-lab-đang-dùng) |
| Dùng thử lần đầu | [Thử trong năm phút](#thử-trong-năm-phút) |
| Nhắn, sửa, thu hồi, chuyển tiếp | [Tạo tình huống bằng Messages](#tạo-tình-huống-bằng-messages) |
| Lưu một cuộc rồi chiếu cho người khác xem | [Lưu và trình diễn](#lưu-và-trình-diễn-một-cuộc-trò-chuyện) |
| Xem Core nhận gì | [Quan sát bằng Inspector](#quan-sát-bằng-inspector) |
| Màn hình báo lỗi | [Khi có sự cố](#khi-có-sự-cố) |
| Sao lưu, đổi sang bản mới | [Sao lưu và đổi bản](#sao-lưu-và-đổi-bản) |

## Các phần của Sessions

Lab là phòng thí nghiệm, gồm Sessions và [Evaluations](../evaluation/README.md) (đo điểm bằng bộ đề). Core là phần trí tuệ được thí nghiệm, nằm ngoài Lab.

```mermaid
flowchart TB
    subgraph M["MESSAGES"]
        M1["Đóng vai<br/>nhắn, sửa, thu hồi"]
        M2["Mở tệp<br/>và tự chạy lại"]
        M3["Thẻ cảnh báo"]
    end

    F[("Tệp hội thoại<br/>để mang đi demo")]

    subgraph N["PHẦN NỀN"]
        N1["Nhận và lưu tin"]
        K[("Kho phiên<br/>tin, tệp, lịch sử")]
        N2["Đưa từng tin cho Core<br/>chưa tách từng cuộc"]
        N3["Giữ kết quả từng bước<br/>chưa dọn bản cũ"]
    end

    C["CORE<br/>nay dùng chương trình giả để thử"]

    subgraph I["INSPECTOR"]
        I1["Core nhận gì<br/>dữ liệu thật"]
        I2["Core trả gì, dựa vào đâu<br/>chưa có thật"]
    end

    Q["QUY TẮC CẢNH BÁO"]

    M1 --> N1
    F --> M2
    M2 --> N1
    N1 --> K
    K -->|Lưu thành tệp| F
    K --> N2
    N2 -.-> C
    C -.-> N3
    N2 --> I1
    N3 -.-> I2
    N3 -.-> Q
    Q -.-> M3

    classDef xanh fill:#2e7d32,color:#ffffff,stroke:#1b5e20
    classDef vang fill:#f9a825,color:#000000,stroke:#c17900
    classDef xam fill:#616161,color:#ffffff,stroke:#373737
    class M1,M2,F,N1,K,I1 xanh
    class N2,N3,M3 vang
    class C,I2,Q xam
```

🟩 Dùng được · 🟨 Còn việc · 🟥 Có lỗi nặng · ⬜ Chưa có (ô xám) · Nét đứt: chưa chạy với Core thật

Màu theo tình trạng ngày 26/12/2026. Chi tiết từng việc ở [danh sách việc](../../TASKS.md).

- **Messages** là màn hình nhắn tin. Bạn đóng vai từng người để tạo tình huống.
- **Inspector** cho thấy ở từng tin, Core đã nhận gì, trả gì và dựa vào đâu.
- **Phần nền** chạy ngầm phía sau hai màn hình trên, không có màn hình riêng. Nó lo bốn việc:
  - **Nhận và lưu tin.** Bạn bấm Gửi, nó ghi xuống đĩa xong rồi mới hiện "Đã gửi".
  - **Chuyển tin cho Core** theo đúng thứ tự, không đưa trước tin chưa tới.
  - **Giữ kết quả của Core** để Inspector mở lại từng bước.
  - **Giữ quyền điều khiển.** Chỉ trình duyệt đã mở đường dẫn điều khiển mới vào được danh sách phiên và Inspector.

**Chữ trên màn hình khác một chút.** "Safeguard Lab" và "Lab" là ứng dụng Sessions. "Chat" là Messages. "Phiên" là một lần dựng tình huống, "hội thoại" là một cuộc giữa hai người. Trang này giữ đúng chữ trên màn hình khi nói tới nút hay thông báo.

## Mở lại Lab đang dùng

Dùng phần này để thấy lại các phiên cũ. Gõ `127.0.0.1:8782` vào thanh địa chỉ trước. Nếu trang hiện ra thì Lab vẫn đang chạy, không cần làm gì thêm.

Nếu không mở được, từ gốc kho chạy:

```bash
cd .local/lab-thu-m18/4d522e1
python3 -B -m simulator.lab --port 8782 --db ../lab.sqlite3
```

- Bản này là `4d522e1`, chế độ thường, chạy bằng Python của máy (đã dùng 3.14) từ một bản mã xuất riêng. Sửa mã trong kho không làm nó đổi. Vài thông báo ở mục [Khi có sự cố](#khi-có-sự-cố) chỉ có ở mã hiện tại, bản này chưa có.
- Nếu trang báo cần quyền điều khiển, mở đường dẫn điều khiển in trong cửa sổ máy chủ. Lab đang chạy nền thì đường dẫn nằm trong những dòng đầu của `.local/lab-thu-m18/may-chu.log`. Không gửi đường dẫn này cho ai.
- Lỡ chạy lệnh này khi Lab đang mở thì không sao: máy chủ thứ hai báo lý do rồi thoát, không ghi gì.
- **Không chạy lại bản cũ `57cda2f` trên kho này khi Lab đang mở.** Bản cũ không có khóa chống mở trùng nên vẫn ghi được vào kho. Bản sao kho trước khi chuyển nằm ở `.local/lab-thu-m18/sao-luu-2026-12-25`.
- **Không mở kho này bằng mã hiện tại khi chưa sao lưu.** Xem [Sao lưu và đổi bản](#sao-lưu-và-đổi-bản).

## Chạy Lab mới

Dùng phần này để thử mã hiện tại với một kho riêng, tách khỏi Lab đang dùng ở trên. **Kho** là tệp chứa mọi phiên. Cần Pixi (công cụ tự cài đúng thư viện) trên Linux x86-64 hoặc WSL. Từ thư mục gốc của dự án:

```bash
pixi run --locked -e lab lab
```

1. Lần đầu, Pixi tự tải môi trường nên lâu hơn.
2. Cửa sổ lệnh in một **đường dẫn điều khiển**. Mở nó một lần trên mỗi trình duyệt. Không gửi đường dẫn này cho ai.
3. Muốn dừng, bấm Ctrl+C. Chạy lại đúng lệnh cũ thì thấy lại các phiên.

Địa chỉ thường là `127.0.0.1:8765`. Nếu cổng này bận, máy chủ tự chọn cổng khác và in ra. Thêm `--port` để chọn cổng, `--db` để chọn kho khác. Không thấy phiên cũ thường là do đang mở kho khác, phiên không mất.

## Thử trong năm phút

1. Ở trang đầu, bấm **Mở từ tệp**, chọn [tệp mẫu](../../simulator/lab/fixtures/hoi-thoai-mau.json) trong `simulator/lab/fixtures/`, rồi bấm **Mở phiên**.
2. Bấm **Tin tiếp** nhiều lần. Bạn sẽ thấy một người vay tiền, dặn "Đừng kể với ai nha" (bước 4), rồi thu hồi câu đó (bước 5).
3. Hết 6 bước, ô gõ mở ra. Bạn có thể nhắn tiếp.
4. Về trang đầu, bấm **Tạo và vào Chat** để tự dựng một phiên với ba người có sẵn: Mây, Sỏi, Bút.

## Tạo tình huống bằng Messages

**Tạo phiên.** Chọn 2 hoặc 3 người, đặt tên hư cấu và đánh dấu ai được bảo vệ. Mỗi cuộc cần ít nhất một người được bảo vệ. Với ba người, A có hai cuộc riêng, một với B và một với C. B và C không nhắn với nhau.

**Đổi vai.** Bấm tên ở thanh trên. Ví dụ, bấm Sỏi rồi nhắn, tin đó là của Sỏi. Số cạnh tên là số tin người ấy chưa xem.

**Các thao tác với một tin** nằm trong nút ⋯ cạnh tin:

| Thao tác | Cần biết |
|---|---|
| Trả lời | Tin mới kèm phần trích tin gốc. |
| Sửa | Chỉ sửa được tin của vai đang đóng. |
| Thu hồi | Cả hai người chỉ còn thấy dấu đã thu hồi. Core vẫn giữ nội dung và biết tin đã bị thu hồi. |
| Chuyển tiếp | **Cần phiên ba người**, vì phải có cuộc thứ hai để chuyển tới. Chỉ A có hai cuộc nên chỉ A chuyển được. Bản chuyển là một tin riêng, tin gốc thu hồi thì nó vẫn còn. |

**Ảnh, tệp, tin thoại.** Tối đa 2.000 ký tự và 10 tệp mỗi tin, 10 MiB mỗi tệp, 25 MiB mỗi tin, 200 MiB mỗi phiên. Bấm vào một liên kết chỉ mở trang xem trước của Lab, không mở trang thật.

**Dấu dưới tin của bạn:**

- **Đã gửi:** tin đã ghi xuống đĩa.
- **Đã nhận:** ứng dụng của người kia đã tải tin. Trong trang phiên, chỉ vai đang mở mới báo nhận.
- **Đã xem:** tin đã hiện trong khung nhìn của người kia. Không chắc họ đã đọc.

**Tải lại trang** vẫn giữ chữ đang gõ. Tệp phải chọn lại, tin thoại phải thu lại. Đóng thẻ trình duyệt thì có thể mất chữ đang gõ.

## Lưu và trình diễn một cuộc trò chuyện

### Lưu thành tệp

1. Bấm **Lưu thành tệp**. Bảng liệt kê mọi bước theo thời gian, chung cho cả hai cuộc nếu có ba người.
2. Chỉnh giờ nếu muốn. Để nguyên mọi ô thì giữ đúng giờ lúc nhắn.
3. Bấm **Lưu** và đặt tên tệp không lộ đoạn kết.

Bạn chỉ cần mang theo đúng một tệp. Lab tự chọn đuôi `.json` cho phiên hai người chỉ có chữ, `.kichban` cho phiên có ảnh, tệp, tin thoại, người thứ ba hoặc rất dài. Giờ mới chỉ nằm trong tệp, phiên đang mở không đổi.

**Chỉnh giờ thế nào?** Bước đầu nhập ngày và giờ. Từ bước 2, nhập khoảng cách với bước trước.

| Bạn muốn | Nhập | Kết quả khi bước trước là 05/01 lúc 09:12 |
|---|---|---|
| Năm phút sau | 5 phút, để trống ô "lúc" | 05/01 lúc 09:17. Bước trước dời thì bước này dời theo |
| Ba ngày sau, đúng 20:05 | 3 ngày, ô "lúc" ghi 20:05 | 08/01 lúc 20:05. Bước trước đổi giờ trong ngày thì vẫn là 20:05 |

Bước nào sớm hơn bước trước, Lab báo ngay tại đó và chờ bạn sửa. Lỡ bấm Esc hoặc **Hủy**, Lab hỏi "Bỏ các giờ vừa chỉnh?". Chọn **Hủy** ở câu hỏi đó để sửa tiếp.

**Trước khi đưa tệp cho người khác:**

- **Tệp chứa cả nội dung đã thu hồi**, gồm chữ, ảnh và tiếng. Người xem sẽ thấy chúng từ lúc gửi tới lúc thu hồi. Ảnh giữ nguyên bản gốc, có thể kèm vị trí chụp.
- **Tin đã sửa chỉ giữ lời cuối.** Khi diễn, lời cuối hiện ngay từ đầu, không diễn lại lần sửa.
- Muốn chỉnh giờ lần nữa: mở tệp đó, bấm **Hiện hết**, rồi **Lưu thành tệp**.

### Trình diễn

1. Ở trang đầu, bấm **Mở từ tệp**, chọn tệp, xem tóm tắt rồi bấm **Mở phiên**. Tóm tắt không lộ nội dung tin.
2. Chọn cách chiếu:
   - **Tin tiếp** hiện từng bước. Nhấn Enter khi đang chọn nút cũng được.
   - **Tự chạy** hiện các bước theo nhịp đọc. **Tạm dừng** để dừng, bấm lại thì chạy tiếp.
   - **Hiện hết** hiện mọi bước còn lại ngay.
3. Hết kịch bản, ô gõ mở ra để bạn nhắn tiếp. Có thể lưu thành tệp mới.

- **Ba người:** phiên mở ở vai A. Lab tự chuyển sang cuộc có tin mới và báo 4 giây, ví dụ "Cuộc giữa Mây và Bút".
- **Tải lại trang** vẫn giữ đúng bước nhưng dừng tự chạy. Mở lại phiên trong danh sách để tiếp tục. Chọn lại tệp sẽ tạo phiên mới từ bước 0.
- **Lab tự dừng** khi bạn đổi vai, đổi cuộc, mở ảnh lớn, xem trước liên kết, sang Dòng mốc, chuyển thẻ trình duyệt hoặc mất kết nối. Bấm **Tự chạy** để tiếp tục.
- **Thử tiếng trước** trên đúng máy sẽ trình diễn. Khi tự chạy, tin thoại tự phát. Nếu trình duyệt chặn tiếng, bấm ▶ để nghe hoặc **Tin tiếp** để bỏ qua.

<details>
<summary>Nhịp tự chạy và giới hạn của tệp</summary>

Lab đếm từ lúc tin và ảnh đã hiện. Ảnh tải quá 5 giây thì đếm luôn. Giờ trong truyện không làm chờ lâu hơn, và không có nút chỉnh tốc độ.

| Bước | Thời gian chờ trước bước sau |
|---|---|
| Gửi tin | 2 giây, cộng 1 giây cho mỗi 15 ký tự |
| Mỗi ảnh | thêm 3 giây |
| Mỗi tệp khác | thêm 2 giây |
| Thu hồi | 4 giây, hoặc 5,5 giây khi phải cuộn tới tin |
| Vừa hiện vạch ngày mới | thêm 1,5 giây |
| Vừa đổi vai hoặc đổi cuộc | thêm 1,5 giây |
| Ít nhất, nhiều nhất | 3 giây, 20 giây |
| Tin thoại | đợi nghe hết rồi thêm 1 giây, hoặc theo bảng trên nếu lâu hơn |

Định dạng tiếng mà trình duyệt không phát được thì Lab chờ 5 giây rồi đi tiếp.

- Tệp `.json`: 1 đến 500 bước, tối đa 4 MiB.
- Tệp `.kichban`: tối đa 24 MiB cho lời nhắn, giờ và danh sách tệp, cộng 200 MiB tệp đính kèm.
- Lab không cho lưu khi còn bước chưa hiện, khi tệp đính kèm trong kho đã mất hoặc bị đổi, khi phiên đã lệch dữ liệu, và với phiên cũ có phần từng bị chặn đọc.
- Một tin đã được chuyển tiếp rồi bị sửa mất phần chữ thì Lab chưa lưu, chỉ ra bước đó và cách gõ lại.

Cấu trúc tệp nằm ở [hợp đồng phiên](session-contract.md#tệp-hội-thoại).

</details>

## Quan sát bằng Inspector

Inspector chỉ hiện khi phiên có Core hoặc bộ thử. Hiện có thể xem trước bằng **bộ thử**, một chương trình giả giúp kiểm đường đi của tin. Bộ thử không đánh giá lừa đảo.

```bash
pixi run --locked -e lab lab --db .local/lab-kt/lab.sqlite3 --kiem-thu
```

Tạo một phiên rồi nhắn vài tin. Bạn sẽ thấy:

- **Mốc:** mỗi việc xảy ra trong phiên là một mốc, ví dụ mở cuộc, gửi, sửa, thu hồi.
- **Dòng mốc:** danh sách mọi mốc, kèm Core đã nhận đủ chưa, có nhận định gì và nền tảng quyết định ra sao.
- **Inspector:** chi tiết một mốc. Bấm nút **Inspector**, hoặc nút ⋯ của một tin rồi **Xem trong Inspector**.
- **Nút chọn Core:** đổi bản xử lý phiên.

**Đổi bản thì sao?** Bản chọn lần đầu tự phân tích phiên từ đầu, không dùng kết quả của bản khác. Quay lại một bản từng chạy thì kết quả cũ còn nguyên và nó chỉ làm tiếp phần thiếu, **miễn là mã của bản đó chưa đổi**. Mã đã đổi thì phân tích lại từ đầu, và kết quả cũ không còn hiện.

## Khi có sự cố

**Quy tắc chung: tin báo lỗi hoặc còn trong ô gõ là chưa chắc đã lưu. Giữ nguyên trang, đợi một chút rồi bấm lại đúng thao tác đó.** Khi nội dung không đổi, Lab nhận ra yêu cầu cũ và không tạo trùng. Với hộp chuyển tiếp hay biểu mẫu tạo phiên, đừng đóng hộp hoặc tải lại trang trước khi bấm lại.

| Bạn thấy | Nghĩa là | Làm gì |
|---|---|---|
| Cần quyền điều khiển | Trình duyệt này chưa mở đường dẫn điều khiển | Mở đường dẫn in trong cửa sổ máy chủ. |
| Mất kết nối | Máy chủ đã tắt hoặc chưa trả lời | Kiểm tra cửa sổ máy chủ, mở lại nếu cần, rồi bấm lại. |
| "Máy chủ không trả lời kịp." | Lab đã chờ đủ lâu nên ngừng đợi | Bấm lại. |
| "Kho phiên này đang được một máy chủ Lab khác mở…" (cửa sổ lệnh) | Kho này đã có Lab đang chạy | Dùng Lab đang chạy, hoặc tắt nó trước. |
| "Lab chưa ghi được vào kho phiên nên chưa lưu…" | Chương trình khác đang giữ kho. Lab báo sau khoảng 1,5 giây | Đợi vài giây rồi bấm lại. |
| "Ổ đĩa đầy…" | Tin vừa bấm chưa được lưu. Tin đã báo gửi vẫn còn | Giải phóng chỗ trống. Lab tự chạy tiếp, không cần mở lại. |
| "Không đọc được phiên này…" | Dữ liệu của riêng phiên đó đã hỏng | Dùng phiên khác bình thường. Muốn cứu phiên này thì cần bản sao lưu. |
| "Dữ liệu phiên đã lệch…" | Nội dung trong kho bị đổi từ bên ngoài | Xem mục ngay dưới đây. |
| Phân tích dừng vì lỗi | Core hoặc bộ thử gặp lỗi. Tin vẫn an toàn | Bấm nút chọn Core rồi **Thử lại từ mốc lỗi**. Không có nút này thì tắt rồi mở lại máy chủ. |
| "Đồng hồ của phiên này đã dừng vì lỗi…" | Phiên không chạy tiếp được | Tắt rồi mở lại máy chủ. |
| "Tin trước đã gửi rồi thu hồi. Nháp vẫn còn…" | Lần gửi trước đã thành công, sau đó tin bị thu hồi | Chỉ bấm Gửi lần nữa nếu muốn có một tin mới. |

**Khi dữ liệu bị lệch.** Lab dừng phân tích phiên đó, không tự sửa hay xóa gì. Phiên khác vẫn chạy.

- **Một tệp đính kèm bị đổi:** gửi lại đúng tệp gốc vào một phiên bất kỳ có tệp đó. Lab sửa bản lưu, và mọi phiên đang chờ tệp này tự chạy tiếp.
- **Nội dung khác bị đổi:** bạn vẫn xem được, nhưng không **Lưu thành tệp** được, vì tệp sẽ mang nội dung đã bị đổi. Hãy tạo phiên mới, hoặc mở tệp bạn đã lưu từ trước khi lệch.

## Sao lưu và đổi bản

**Hãy sao lưu trước khi mở kho cũ bằng bản mới.** Bản mới lưu kết quả của Core dạng nén cho nhẹ. Bản trước không đọc được dạng này: `4d522e1` không mở được những phiên đó, kể cả Messages. Chỉ khởi động bản mới cũng có thể đã ghi dạng nén.

Tắt máy chủ trước, rồi chép kho cùng mọi tệp có tên bắt đầu giống nó. Ví dụ với kho mặc định:

```bash
mkdir -m 700 .local/lab/sao-luu &&
  cp -p .local/lab/lab.sqlite3* .local/lab/sao-luu/
```

Nếu báo thư mục đã có thì chưa có gì được chép. Đổi `sao-luu` ở cả hai dòng thành tên khác rồi chạy lại. Muốn quay lại bản trước, chép bản sao sang một thư mục mới rồi mở bản trước với `--db` trỏ tới tệp ở đó.

- **Ai đọc được kho?** Kho chứa mọi tin nhắn, nên chỉ tài khoản chạy Lab đọc được. Khi mở kho cũ, Lab tự siết quyền. Bản sao lưu giữ quyền cũ, vì vậy lệnh trên đặt nó trong thư mục riêng tư.
- **Thấy "Cảnh báo: người dùng khác trên máy đọc được tệp…"?** Nơi đặt kho không giữ được quyền tệp, thường là ổ Windows như `/mnt/c`. Tắt Lab rồi dời kho vào thư mục trong Linux.
- **Lần đầu mở kho cũ có bộ thử:** bộ thử đang chọn phân tích lại toàn bộ. Inspector ghi "Dựng lại". Bản ghi cũ vẫn nằm trong kho nhưng không hiện.

## Giới hạn hiện nay

- **Chưa có Core.** Sessions chưa cho biết gì về khả năng nhận ra lừa đảo.
- **Thẻ cảnh báo chưa từng hiện từ Core thật.** Khi thu hồi một tin gửi trước thẻ, thẻ vẫn ở lại nhưng có thể đổi sang lời chung và mất lý do cụ thể, kể cả khi tin đó không liên quan ([M4](../audit-2026-12-24.md#m4)). Ngược lại, lời diễn giải vẫn có thể để lộ ý của tin đã thu hồi, ví dụ "năm triệu" viết thành "5 triệu" ([M3](../audit-2026-12-24.md#m3)).
- **Lỗi nhẹ còn lại:**
  - Mạng chậm thì nguồn trong Inspector đôi lúc bị ẩn.
  - Vài kiểu hỏng dữ liệu hiếm gặp chỉ hiện "Máy chủ gặp lỗi" ở riêng phiên đó.
  - Cửa sổ hẹp dưới khoảng 1.160 px (tên phiên rất dài: 1.265 px) thì nút **Lưu thành tệp** có thể rớt hàng.
- **Chưa kiểm:** mất điện thật, kho trên ổ mạng hoặc ổ Windows, điện thoại thật, Safari, Edge, trình đọc màn hình, bộ gõ tiếng Việt thật.

Việc còn lại nằm ở [danh sách việc](../../TASKS.md).

## Chi tiết cho người phát triển

Phần còn lại không cần cho việc sử dụng hằng ngày. Tra thêm ở [hợp đồng phiên và Core](session-contract.md) và [giao thức nhắn tin](messaging-protocol.md).

### Lab phát hiện dữ liệu lệch tới đâu

Lab chưa phát hiện được các thay đổi sau:

- Sửa khớp cả hai nơi lưu của một tin mà chưa bản Core nào đọc.
- Sửa giờ gửi, tên tệp đính kèm, hoặc tên người và dấu "được bảo vệ" trong bảng phiên.
- Sửa bộ nhớ hoặc kết quả của Core.
- Bỏ dấu cho biết tin đã thu hồi được giữ lại.
- Sửa lịch sử trong lúc máy chủ đang chạy: khởi động lại máy chủ mới phát hiện. Riêng tệp đính kèm được kiểm mỗi khi Core hoặc Messages đọc.

Tệp đính kèm mất hẳn dữ liệu thì báo lỗi ở đúng tệp đó, phiên không bị coi là lệch. Lịch sử bị thiếu hoặc lẫn sự kiện thì phiên chỉ xem được, không nhắn thêm được.

### Phiên cũ và quyền

- Phiên của hệ cũ hoặc bộ thử đã gỡ vẫn mở và nhắn tin được, có một dòng nói rõ lý do. Phiên đời đầu chỉ nhận chữ, đời kế tiếp nhận một tệp mỗi tin.
- Mất quyền điều khiển thì vẫn nhắn tin được trong khung đang mở. Mở lại đường dẫn điều khiển để điều khiển tiếp.
- Đường dẫn cũ `/inspect/<phiên>` tự chuyển sang `/lab/<phiên>?i=1`.

### Quyết định đang có hiệu lực

- Safeguard đọc toàn bộ hội thoại. Lab không có bước cho phép hay cấm đọc (#9409). Phần từng bị chặn trong phiên cũ vẫn bị chặn.
- Mỗi bản Core tự phân tích từ đầu, quay lại thì chỉ xử lý phần thiếu (#9409). Mã của bản đổi thì phân tích lại toàn bộ (#9386).
- Khi tin bị thu hồi, Safeguard giữ nội dung và ghi rõ tình trạng (#9503). Thẻ vẫn ở lại và phải bỏ phần trích nội dung đã thu hồi (#9548). Cách so chữ hiện nay chưa đạt trọn điều này, xem [giới hạn](#giới-hạn-hiện-nay) và [quy tắc thẻ](session-contract.md#thẻ-cảnh-báo-sau-thu-hồi-9548).
- Kết quả dựng lại cho tin cũ được ghi riêng theo từng bản, không đẩy cảnh báo mới vào Messages (#9205).
- Giữ phông Inconsolata (#9386) và giao diện hiện tại.

Đây là phạm vi dữ liệu trong Lab mô phỏng. Không suy ra quyền dùng dữ liệu ngoài Sessions. [Định hướng Core](../core/direction.md) xét quan hệ trong từng hội thoại.

### Kiểm sau khi sửa mã

Chạy `pixi run --locked -e lab test`, rồi mở cả chế độ thường lẫn `--kiem-thu` ở rộng 1440 và 375 px. Lệnh này không gồm [bộ kiểm của Evaluations](../../evaluation/suite/README.md). Trên máy này còn có bộ kiểm giao diện bằng trình duyệt ở `.local/lab-ui-checks/`, không có trong Git. Điều cần giữ khi hiển thị nằm ở [hợp đồng phiên](session-contract.md#10-yêu-cầu-khi-hiển-thị-và-kiểm).
