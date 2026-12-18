# TASK: NÂNG CẤP STICKMAN BADMINTON LÊN VERSION 2.0

Bạn là Senior Python Engineer, Manim Animation Engineer và chuyên gia mô phỏng chuyển động thể thao.

Tôi đã có một phiên bản Stickman Badminton được render thành công.

Video hiện tại:
`output/final.mp4`

Nhiệm vụ của bạn là review toàn bộ source code hiện tại, phân tích các vấn đề của video và nâng cấp chất lượng animation lên Version 2.0.

Đây là nhiệm vụ cải tiến sản phẩm hiện có, không phải xây dựng lại từ đầu.

## 1. MỤC TIÊU

Giữ nguyên phong cách Minimalist Stickman và nâng cao:

- Độ mượt của chuyển động.
- Tính nhất quán của nhân vật.
- Độ chính xác của chuyển động cầu lông.
- Chất lượng mô phỏng vợt và quả cầu.
- Hiệu ứng smash và defensive save.
- Camera movement.
- Nhịp dựng video.
- Âm thanh và trải nghiệm xem.

Video đầu ra:
- 9:16.
- 1080 × 1920.
- 30 FPS.
- 35–40 giây.
- MP4 H.264.

## 2. REVIEW SOURCE CODE TRƯỚC KHI SỬA

Trước tiên:

1. Đọc toàn bộ source code liên quan đến quá trình tạo video.
2. Kiểm tra kiến trúc hiện tại.
3. Xác định cách tạo nhân vật.
4. Xác định cách xử lý chuyển động.
5. Xác định cách render vợt và shuttlecock.
6. Kiểm tra cách tạo hiệu ứng.
7. Kiểm tra timeline và scene transitions.

Tạo file:

`output/review_v2.md`

File phải bao gồm:
- Các vấn đề đã phát hiện.
- Nguyên nhân kỹ thuật.
- Mức độ ưu tiên.
- Giải pháp cải tiến.
- Những module cần thay đổi.

Không sửa code ngay trước khi hiểu kiến trúc hiện tại.

## 3. NÂNG CẤP ANIMATION ENGINE

Đây là ưu tiên cao nhất.

Hiện tại một số chuyển động có cảm giác chuyển đổi đột ngột giữa các tư thế.

Hãy cải tiến:

- Interpolation giữa các keypoints.
- Temporal smoothing.
- Motion continuity.
- Joint position stabilization.
- Bone length consistency.
- Anticipation.
- Follow-through.
- Landing và recovery.

Không sử dụng smoothing quá mạnh khiến chuyển động cầu lông mất tốc độ.

Không chỉ thay đổi tư thế nhân vật giữa các frame. Phải tạo chuyển động liên tục theo thời gian.

## 4. NÂNG CẤP CHARACTER RIGGING

Xây dựng một character rig dùng chung cho hai người chơi.

Các thành phần:

- Head.
- Torso.
- Shoulder.
- Elbow.
- Wrist.
- Hip.
- Knee.
- Ankle.

Yêu cầu:

- Giữ tỷ lệ cơ thể ổn định.
- Không thay đổi chiều dài các đoạn xương bất thường.
- Chuyển động khớp tự nhiên.
- Tay cầm vợt phải được liên kết với vợt.
- Hai nhân vật có nhận diện nhất quán.

Tách character rig khỏi animation logic.

## 5. NÂNG CẤP BADMINTON OBJECT SYSTEM

### Racket

Không tiếp tục biểu diễn vợt bằng một hình oval đơn giản.

Tạo đối tượng racket bao gồm:

- Racket head.
- Racket frame.
- Shaft.
- Handle.

Racket phải:
- Có tỷ lệ ổn định.
- Được gắn vào cổ tay.
- Xoay theo hướng bàn tay.
- Có thể thực hiện các chuyển động smash và defensive shot.

### Shuttlecock

Tạo shuttlecock với:
- Phần đầu cầu.
- Phần thân/lông cầu.
- Hướng bay.
- Quỹ đạo chuyển động.

Cải thiện tracking và khả năng hiển thị.

Không để quả cầu biến mất hoặc nhảy vị trí trong các frame quan trọng.

### Contact Detection

Xác định thời điểm vợt tiếp xúc quả cầu.

Đồng bộ:
- Racket position.
- Shuttlecock position.
- Character pose.
- Impact effect.
- Sound effect.

Không để hiệu ứng va chạm xuất hiện sai thời điểm.

## 6. NÂNG CẤP SMASH ANIMATION

Tạo animation smash có đầy đủ các giai đoạn:

1. Preparation.
2. Jump.
3. Body rotation.
4. Racket acceleration.
5. Contact.
6. Follow-through.
7. Landing.
8. Recovery.

Mỗi giai đoạn phải có chuyển động liên tục.

Tại thời điểm contact:
- Slow motion ngắn.
- Camera zoom nhẹ.
- Impact effect.
- Motion trail.
- Sound synchronization.

Không lạm dụng hiệu ứng.

## 7. NÂNG CẤP DEFENSIVE DIVE SAVE

Tạo animation:

Run → Plant Foot → Launch → Reach → Contact → Landing → Recovery.

Phải thể hiện rõ:
- Hướng di chuyển.
- Trọng tâm cơ thể.
- Chân trụ.
- Tay cầm vợt.
- Điểm tiếp xúc với cầu.
- Quá trình tiếp đất.

Không tạo cảm giác nhân vật chỉ bay ngang trên sân.

## 8. NÂNG CẤP CAMERA VÀ COMPOSITION

Tách camera animation khỏi character animation.

Cải thiện:
- Dynamic framing.
- Camera zoom.
- Camera tracking.
- Camera transition.
- Safe area cho video dọc.

Không zoom quá mạnh.

Không để nhân vật hoặc quả cầu bị crop khỏi màn hình.

Giữ sân cầu lông dễ nhận diện trong toàn bộ video.

## 9. NÂNG CẤP STORYTELLING

Điều chỉnh video thành khoảng 35–40 giây.

Cấu trúc:

- Opening: 0–2s.
- Rally: 2–14s.
- Smash: 14–21s.
- Defensive save: 21–32s.
- Ending: 32–38s.

Điều chỉnh theo video gốc, không tự thay đổi diễn biến trận đấu.

Các tiêu đề RALLY, SMASH, CLIMAX phải xuất hiện đúng thời điểm và không bị lặp lại không cần thiết.

## 10. AUDIO SYSTEM

Bổ sung hệ thống âm thanh:

- Badminton hit.
- Smash impact.
- Footstep.
- Background music.
- Victory sound.

Đồng bộ âm thanh với các sự kiện trong animation.

Nếu không có tài nguyên âm thanh phù hợp, hãy báo rõ thay vì sử dụng tài nguyên không rõ nguồn gốc.

## 11. RENDER VÀ REVIEW

Thực hiện:

1. Tạo bản preview chất lượng thấp.
2. Kiểm tra các frame đại diện.
3. Phát hiện lỗi.
4. Sửa code.
5. Render lại.
6. Kiểm tra video hoàn chỉnh.

Không được chỉ kiểm tra code mà phải kiểm tra sản phẩm video thực tế.

## 12. TIÊU CHÍ NGHIỆM THU

- Nhân vật không bị biến dạng.
- Chuyển động không bị nhảy pose.
- Vợt gắn đúng tay.
- Shuttlecock có quỹ đạo hợp lý.
- Smash có đầy đủ các giai đoạn.
- Dive save có quá trình di chuyển và tiếp đất.
- Hiệu ứng đúng thời điểm.
- Camera không crop nhân vật.
- Storyboard nhất quán.
- Audio đồng bộ nếu có.

## 13. DELIVERABLES

Giữ lại phiên bản hiện tại và tạo phiên bản mới:

- `output/review_v2.md`
- `output/plan_v2.md`
- `output/preview_v2.mp4`
- `output/final_v2.mp4`

Không ghi đè video phiên bản cũ.

Cập nhật README để mô tả các thay đổi.

## EXECUTION RULES

- Làm việc trực tiếp trên code hiện tại.
- Không viết lại toàn bộ project nếu không cần thiết.
- Không loại bỏ các chức năng đang hoạt động tốt.
- Ưu tiên tái sử dụng module hiện có.
- Không tạo code giả hoặc TODO.
- Không tuyên bố hoàn thành nếu chưa render và kiểm tra video.
- Ưu tiên chất lượng chuyển động hơn hiệu ứng trang trí.

MỤC TIÊU CUỐI CÙNG:

Tạo ra một phiên bản Stickman Badminton chuyên nghiệp hơn, trong đó người que thực sự mô phỏng được chuyển động cầu lông, thay vì chỉ thay đổi giữa các tư thế minh họa.