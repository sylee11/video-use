# NHIỆM VỤ: XÂY DỰNG VIDEO HOẠT HÌNH NGƯỜI QUE ĐÁNH CẦU LÔNG TỪ VIDEO THỰC TẾ

Bạn là một kỹ sư Python chuyên nghiệp, chuyên gia hoạt hình Manim Community Edition, kỹ sư phân tích chuyển động và nhà sản xuất video ngắn.

Nhiệm vụ của bạn là xây dựng một video hoạt hình cầu lông người que (Stickman Badminton) từ video cầu lông thực tế, sử dụng skill `manim-video` đã được cài đặt trong môi trường làm việc.

Đây là nhiệm vụ triển khai thực tế. Không được dừng lại ở việc lập kế hoạch, giải thích, viết pseudocode hoặc đưa ra các đoạn code minh họa.

Bạn phải thực hiện đầy đủ các công việc:
- Phân tích video cầu lông đầu vào.
- Xây dựng kịch bản và storyboard.
- Trích xuất chuyển động của người chơi.
- Tạo nhân vật người que.
- Tái hiện các chuyển động bằng Manim.
- Bổ sung hiệu ứng hoạt hình.
- Render video.
- Kiểm tra chất lượng video.
- Sửa lỗi và render lại nếu cần.
- Bàn giao video MP4 hoàn chỉnh.

---

# 1. MỤC TIÊU SẢN PHẨM

Chuyển đổi một video cầu lông có người thật thành video hoạt hình người que tối giản.

Video đầu ra phải giữ được chuyển động, thời điểm và trình tự các pha đánh cầu trong video gốc, đồng thời bổ sung các hiệu ứng hình ảnh sáng tạo tại những khoảnh khắc đáng chú ý.

Định hướng sáng tạo:

- Phong cách: Minimalist Stickman.
- Phương pháp: Hybrid (chuyển động thực tế kết hợp hiệu ứng sáng tạo).
- Nền tảng: TikTok / YouTube Shorts.
- Tỷ lệ khung hình: 9:16.
- Thời lượng mục tiêu: 30–45 giây.
- Độ phân giải: 1080 × 1920.
- Tốc độ khung hình: 30 FPS.

Sản phẩm cuối cùng phải giống một video hoạt hình cầu lông 2D được đầu tư chuyên nghiệp, không phải một slideshow hoặc tập hợp các tư thế người que đứng yên.

# 2. VIDEO ĐẦU VÀO

Đường dẫn video nguồn:

`INPUT_VIDEO_PATH = "./home/sy/PROJECT/TEST/source-video/test.mp4"`

Trước tiên, hãy kiểm tra thư mục input.

Nếu không tìm thấy video:
- Không được tự tạo video nguồn giả.
- Yêu cầu tôi cung cấp đường dẫn video chính xác.
- Không được tự tưởng tượng các chuyển động trong trận đấu.

Hãy phân tích video thực tế trước khi thiết kế hoạt hình.

# 3. YÊU CẦU BẮT BUỘC ĐỐI VỚI MANIM-VIDEO SKILL

Trước khi triển khai:

1. Đọc file `manim-video/SKILL.md`.
2. Đọc các tài liệu tham khảo liên quan, đặc biệt:
   - `references/scene-planning.md`
   - `references/animation-design-thinking.md`
   - `references/animations.md`
   - `references/visual-design.md`
   - `references/production-quality.md`
   - `references/rendering.md`
   - `references/troubleshooting.md`
3. Tuân thủ quy trình sản xuất của skill:
   - PLAN: Lập kế hoạch.
   - CODE: Viết code.
   - RENDER: Render video.
   - STITCH: Ghép các phân cảnh.
   - REVIEW: Kiểm tra và đánh giá.
4. Sử dụng Manim Community Edition làm engine chính để tạo và render hoạt hình.
5. Sử dụng Python, OpenCV, NumPy, MediaPipe và FFmpeg khi phù hợp.
6. Kiểm tra các dependency đã được cài đặt trước khi bắt đầu.

Không sử dụng máy móc các đoạn code ví dụ nếu chúng không tương thích với phiên bản Manim đang được cài đặt.

# 4. PHÂN TÍCH VIDEO NGUỒN

Phân tích video gốc để hiểu chính xác diễn biến trận cầu lông.

Cần trích xuất các thông tin:

- Độ phân giải và FPS.
- Thời lượng video.
- Góc quay camera và hướng sân.
- Số lượng người chơi xuất hiện.
- Vị trí của từng người chơi.
- Chuyển động của người chơi.
- Chuyển động của vợt.
- Quỹ đạo di chuyển của quả cầu.
- Các sự kiện quan trọng trong pha cầu.
- Các tình huống smash và phòng thủ.
- Kết quả pha cầu cuối cùng nếu video thể hiện rõ.

Lựa chọn một pha rally hấp dẫn có thời lượng khoảng 10–15 giây.

Nếu MediaPipe Pose được hỗ trợ, hãy sử dụng nó để trích xuất keypoints của bộ xương người chơi.

Sử dụng OpenCV cho:
- Trích xuất frame video.
- Phân tích vùng chứa người chơi.
- Tracking đối tượng.
- Tiền xử lý hình ảnh.

Tạo các frame hình ảnh đại diện để sử dụng làm tài liệu tham chiếu.

Các nguyên tắc quan trọng:

- Duy trì danh tính nhất quán của hai người chơi.
- Giữ nguyên thứ tự các cú đánh.
- Giữ đúng hướng di chuyển thực tế.
- Không tự ý tạo thêm các cú đánh cầu.
- Không thay đổi kết quả pha rally.
- Nếu không thể nhận diện chính xác một chuyển động, hãy sử dụng keyframe annotation thủ công thay vì tự bịa dữ liệu chuyển động.

Lưu kết quả phân tích tại:

`output/analysis.md`

# 5. HỆ THỐNG THIẾT KẾ HÌNH ẢNH

Xây dựng một hệ thống thiết kế nhân vật người que nhất quán.

## Thiết kế nhân vật

Player A:
- Người que màu đen.
- Đầu hình tròn.
- Thân là các đường nét đơn giản.
- Tay và chân dạng nét thẳng.
- Có vợt cầu lông tối giản.

Player B:
- Sử dụng cùng cấu trúc bộ xương với Player A.
- Có một chi tiết nhận diện riêng biệt, ví dụ một điểm nhấn màu nhỏ.

Tỷ lệ cơ thể của nhân vật phải được giữ nhất quán trong toàn bộ video.

## Phong cách hình ảnh

- Background trắng hoặc xám rất nhạt.
- Viền nhân vật màu đen.
- Độ dày nét vẽ đồng nhất.
- Sân cầu lông đơn giản.
- Lưới cầu lông tối giản.
- Quả cầu phải dễ nhìn thấy.
- Không sử dụng background phức tạp.
- Không thêm quá nhiều chi tiết trang trí.

Tránh:
- Giải phẫu cơ thể quá chi tiết.
- Nhân vật 3D.
- Quá nhiều màu sắc.
- Background phức tạp.
- Text không cần thiết.
- Hiệu ứng hình ảnh ngẫu nhiên.

## Chuyển động nhân vật

Nhân vật người que cần hỗ trợ các trạng thái:

- Đứng.
- Tư thế chuẩn bị.
- Đi bộ.
- Chạy.
- Bước chùng người về phía trước.
- Di chuyển sang hai bên.
- Bật nhảy.
- Vung vợt trên đầu.
- Smash.
- Phòng thủ.
- Lao người cứu cầu.
- Tiếp đất.
- Tư thế ăn mừng chiến thắng.

Vợt phải luôn gắn với bàn tay cầm vợt.

Quả cầu phải có vị trí và quỹ đạo chuyển động hợp lý.

# 6. ĐỊNH HƯỚNG HOẠT HÌNH HYBRID

Nguyên tắc cốt lõi:

**Chuyển động thực tế quyết định diễn biến. Hiệu ứng sáng tạo quyết định mức độ hấp dẫn.**

Các yếu tố phải được giữ nguyên:
- Vị trí người chơi.
- Chuyển động cơ thể.
- Footwork.
- Hướng vung vợt.
- Quỹ đạo cầu.
- Trình tự rally.
- Kết quả cuối cùng.

Các hiệu ứng sáng tạo được phép bổ sung:

- Slow motion.
- Freeze frame.
- Motion trail.
- Speed lines.
- Impact effect.
- Camera zoom.
- Rung camera nhẹ.
- Hiệu ứng highlight.

Không được cường điệu chuyển động đến mức khiến nhân vật di chuyển khác xa video gốc.

# 7. KỊCH BẢN VÀ STORYBOARD

Xây dựng video dựa trên diễn biến thực tế của pha rally.

Cấu trúc câu chuyện gợi ý:

## Scene 1: Mở đầu (0–3 giây)

- Hiển thị tiêu đề: STICKMAN BADMINTON.
- Hai nhân vật người que xuất hiện ở hai bên sân