# Ports and adapters và lớp chuyển đổi ngữ nghĩa

Tóm tắt: cổng mô tả mục đích tương tác, adapter chuyển giao thức và ngữ nghĩa của một hệ bên ngoài sang ngôn ngữ hệ bên trong. Đọc ngày 2026-12-05.

- **Dữ kiện từ nguồn.** Cockburn minh họa cùng ứng dụng có thể được điều khiển bởi giao diện người dùng hoặc bộ thử, và có thể dùng phụ thuộc thật hoặc bản giả qua cổng. Một cổng đại diện mục đích trao đổi, có thể có nhiều adapter. [Cockburn, Hexagonal Architecture, 2005](https://alistair.cockburn.us/hexagonal-architecture).
- **Dữ kiện từ nguồn.** Hướng dẫn anti-corruption layer của Microsoft mô tả lớp chuyển đổi giữa các hệ có mô hình hoặc ngữ nghĩa khác nhau. Tài liệu nêu chi phí chuyển đổi, độ trễ, bảo trì và quan sát vận hành, đặc biệt nếu triển khai lớp này thành một dịch vụ riêng. [Microsoft, Anti-Corruption Layer pattern](https://learn.microsoft.com/en-us/azure/architecture/patterns/anti-corruption-layer).
- **Giới hạn nguồn.** Mẫu thiết kế cung cấp cách phân định phụ thuộc. Phải hiểu nghĩa và giới hạn của từng luồng thực tế để ánh xạ đúng, và kiểm tra sự thay thế thông qua phần giao tiếp công khai.
