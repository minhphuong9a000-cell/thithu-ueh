# ThiThử
Hệ thống luyện thi độc lập của Nguyễn Hoàng Minh Phương. Không phải hệ thống chính thức UEH.

## Sử dụng
- Mở index.html bằng Chrome/Edge để làm bài, tạo đề cá nhân và ôn tập; không cần tài khoản.
- Để có bộ đếm thống kê dùng chung, cài Python 3 và chạy `python server.py`, truy cập http://127.0.0.1:8000. Khi triển khai công khai, đặt HOST=0.0.0.0, PORT theo nhà cung cấp, STAT_DB vào ổ đĩa bền vững. Không công bố đề nguồn nếu chưa có quyền chia sẻ.
- Trang tĩnh không có số liệu truy cập tổng hệ thống; không hiển thị số liệu giả. Máy chủ mẫu chỉ lưu mã phiên ngẫu nhiên, thời điểm, ngày (UTC+7), mã lượt hoàn thành. Không lưu tệp, điểm hay nội dung đề cá nhân. Mã phiên dùng sessionStorage; số liệu là phiên, không phải người dùng duy nhất. Máy chủ mẫu chưa có cơ chế chống gian lận/bot nâng cao hoặc chính sách hết hạn dữ liệu.

## Ngân hàng đề
K47: 25 câu; K48: 25 câu; K49: 20 câu; K50: 22 câu (thiếu 16,17,24). Giữ nguồn và số thứ tự gốc. Tổng 92 câu. 87 đáp án giải tham khảo, 5 câu chưa xác định đáp án (K48: 2,21; K49: 8; K50: 3,9). K49 câu 9 chỉ có hai lựa chọn trong tệp. Đề tổng hợp lấy 25 câu có đáp án. Đề gốc thiếu câu dùng thời gian tương ứng theo tỷ lệ 60/25, có thể chỉnh. Đáp án biên soạn tham khảo, chưa được giảng viên kiểm duyệt. Câu 48-3 và 48-6 bỏ phần gợi ý có sẵn trong bản nguồn; các bảng dữ kiện được trình bày lại thành bảng HTML.

## Đề cá nhân
Nhập TXT/DOCX/JSON, PDF có lớp văn bản. PDF sử dụng PDF.js 4.10.38: ưu tiên hai tệp vendor/pdf.min.mjs, vendor/pdf.worker.min.mjs; nếu chưa có, tải thư viện từ jsDelivr khi chọn PDF. Không gửi tệp lên CDN. Có thể tải hai tệp từ npm package pdfjs-dist@4.10.38 và đặt vào vendor để dùng không cần mạng (chạy qua HTTP). Nếu PDF dạng scan hoặc không thể đọc, dán văn bản/nhập tay. Chưa hỗ trợ OCR, hình ảnh/bảng/công thức phức tạp trong đề cá nhân; cần kiểm tra thủ công. JSON nhận mảng câu hỏi hoặc {questions:[...]}, mỗi câu gồm text, options, correct (chỉ số từ 0 hoặc chữ A–H, null nếu không có), explain.

Các đề cá nhân chỉ tồn tại trong bộ nhớ của tab, không ghi vào localStorage hay server. Đề có sẵn lưu tiến độ và lịch sử trên thiết bị; người dùng có thể xóa lịch sử. Không có đăng nhập LMSE hoặc thông tin cá nhân.

## GitHub Pages
Website tĩnh: https://minhphuong9a000-cell.github.io/thithu-ueh/. Bật Settings > Pages > Source > GitHub Actions nếu chưa bật. Thống kê chung chỉ hoạt động khi kết nối máy chủ thống kê riêng.
