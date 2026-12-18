# STICKMAN BADMINTON V5 — GAMEPLAY, VISUAL ENVIRONMENT & SHORT-FORM QUALITY

## 1. Mục tiêu

Nâng cấp phiên bản V4 thành một video stickman badminton có chất lượng hình ảnh và trải nghiệm tốt hơn, hướng đến TikTok, YouTube Shorts và Facebook Reels.

V5 cần tập trung vào 5 trụ cột:

1. Badminton Interaction Engine — tương tác thực tế giữa nhân vật, vợt và cầu.
2. Doubles Tactical Logic — chiến thuật và phối hợp đánh đôi.
3. Visual Environment — màu sắc, sân đấu, ánh sáng và không gian khán giả.
4. Impact & Storytelling — smash, defensive save, cao trào và kết quả rally.
5. Audio & Retention — âm thanh đồng bộ, hook mạnh và nhịp dựng tốt.

**Nguyên tắc:** Không rewrite toàn bộ project. Phải audit code và kiến trúc hiện tại, tái sử dụng những thành phần tốt của V4 và chỉ thay đổi những phần cần thiết.

---

## 2. VISUAL ENVIRONMENT ENGINE — ƯU TIÊN MỚI

Đây là hạng mục cần đầu tư đáng kể trong V5.

Mục tiêu là tạo ra một không gian thi đấu cầu lông có chiều sâu, màu sắc chuyên nghiệp và cảm giác như một nhà thi đấu thể thao thực tế, nhưng vẫn giữ phong cách stickman tối giản.

### 2.1. Color Design System

Xây dựng hệ thống màu sắc thống nhất cho toàn bộ video.

Yêu cầu:

- Không sử dụng quá nhiều màu bão hòa cùng lúc.
- Có màu chủ đạo, màu phụ và màu nhấn.
- Giữ độ tương phản tốt giữa nhân vật, cầu, vợt và sân.
- Màu sắc phải nhất quán giữa các cảnh.
- Tránh thay đổi palette không có lý do giữa video.

Định hướng màu sắc đề xuất:

- Sân đấu: xanh teal hoặc xanh thể thao, có thể sử dụng hai sắc độ để phân biệt khu vực sân.
- Đường kẻ sân: trắng hoặc trắng ngà, rõ ràng nhưng không quá sáng.
- Đội A: đỏ hoặc cam đỏ.
- Đội B: xanh dương.
- Khán đài: xanh navy, xám đậm hoặc màu trung tính.
- Ánh sáng: trắng trung tính, có điểm nhấn nhẹ từ hệ thống đèn nhà thi đấu.
- Shuttlecock: trắng, phải nổi bật trên nền sân và khán đài.

Không bắt buộc phải dùng chính xác các màu trên. Hãy đề xuất palette phù hợp nhất sau khi audit visual hiện tại.

Tạo một Color Palette Configuration tập trung để có thể điều chỉnh màu sắc toàn bộ video mà không phải sửa từng component.

### 2.2. Court Design — Thiết kế sân đấu

Cải thiện sân cầu lông để trông giống sân thi đấu chuyên nghiệp hơn.

Yêu cầu:

- Mặt sân có màu sắc và phân vùng rõ ràng.
- Đường biên, đường giao cầu, đường giữa sân phải đúng logic bố cục.
- Độ dày đường kẻ thống nhất.
- Lưới có chiều sâu, có cột lưới và độ căng hợp lý.
- Có thể thêm chi tiết phản chiếu hoặc texture rất nhẹ trên mặt sân.
- Không sử dụng texture quá phức tạp gây nhiễu hình ảnh.
- Giữ đúng tỷ lệ và phối cảnh của sân.
- Sân phải nhất quán khi camera thay đổi góc nhìn hoặc zoom.

Đặc biệt:

- Không để đường kẻ sân bị che khuất vô lý.
- Không để nhân vật di chuyển xuyên qua lưới.
- Không để shuttlecock xuyên qua lưới trong những tình huống không hợp lý.
- Vị trí người chơi phải tương ứng với khu vực sân đang thi đấu.

### 2.3. Audience & Stadium Environment — Không gian khán giả

Cải thiện không gian xung quanh sân để không còn cảm giác sân đấu trống hoặc chỉ có nền đơn giản.

Có thể bổ sung:

- Khán đài phía sau sân.
- Các hàng ghế với nhiều sắc độ.
- Silhouette khán giả.
- Một số chuyển động nhẹ của khán giả.
- Hệ thống đèn chiếu sáng nhà thi đấu.
- Biển quảng cáo hoặc bảng thông tin giải đấu.
- Background có nhiều lớp để tạo chiều sâu.

Yêu cầu đặc biệt:

**Không tạo hàng trăm nhân vật khán giả với animation phức tạp.**

Ưu tiên:
- Crowd silhouettes hoặc crowd sprites đơn giản.
- Chuyển động nhẹ, không đồng bộ hoàn toàn.
- Một số phản ứng khán giả tại những thời điểm quan trọng.
- Không để khán giả trở thành điểm thu hút hơn trận đấu.
- Không để background cạnh tranh với nhân vật và shuttlecock.

Có thể chia không gian thành các lớp:

1. Foreground: sân đấu và các nhân vật chính.
2. Midground: lưới, cột lưới và một phần thiết bị sân đấu.
3. Background: khán đài và khán giả.
4. Far background: tường nhà thi đấu, hệ thống đèn và kiến trúc.

Sử dụng parallax hoặc layering nếu phù hợp với kiến trúc hiện tại.

### 2.4. Lighting & Atmosphere

Cải thiện ánh sáng để tạo cảm giác nhà thi đấu.

Yêu cầu:

- Ánh sáng sân đấu sáng và đồng đều.
- Background tối hơn sân một mức hợp lý.
- Có thể sử dụng spotlight nhẹ tập trung vào khu vực thi đấu.
- Bóng đổ đơn giản dưới chân nhân vật.
- Có thể thêm ambient shading rất nhẹ.
- Không sử dụng glow quá mạnh.
- Không dùng bloom hoặc lens flare liên tục.

Tại những thời điểm quan trọng như smash hoặc defensive save:

- Có thể tăng nhẹ độ tương phản.
- Sử dụng impact flash rất ngắn.
- Có thể dùng ánh sáng nhấn trong thời gian ngắn.
- Không làm thay đổi toàn bộ màu sắc sân đấu.

### 2.5. Camera & Spatial Depth

Cải thiện cảm giác không gian:

- Giữ được góc nhìn sân nhất quán.
- Phân biệt rõ foreground, midground và background.
- Không để khán giả hoặc biển quảng cáo bị kéo giãn bất thường khi camera zoom.
- Camera chuyển động phải phục vụ hành động.
- Không zoom liên tục.
- Không thay đổi phối cảnh không có lý do.

Ưu tiên ba kiểu camera:

- Wide shot: cho thấy toàn bộ sân và vị trí bốn người chơi.
- Medium shot: theo dõi một pha rally.
- Action shot: nhấn mạnh smash, cứu cầu hoặc điểm tiếp xúc.

---

## 3. BADMINTON INTERACTION ENGINE

Cải thiện tương tác giữa nhân vật, vợt và shuttlecock.

Không được chỉ tạo animation nhân vật độc lập rồi cho cầu tự di chuyển.

Mỗi cú đánh cần có:

1. Player preparation.
2. Body rotation.
3. Arm and racket movement.
4. Contact point.
5. Shuttlecock trajectory change.
6. Follow-through.
7. Player recovery.

Yêu cầu:

- Vợt có shaft, head và handle rõ ràng.
- Không để vợt chỉ giống một hình oval.
- Vợt phải có hướng và góc phù hợp với cú đánh.
- Điểm tiếp xúc giữa vợt và cầu phải rõ ràng.
- Cầu phải đổi hướng và tốc độ sau khi được đánh.
- Phân biệt clear, drop, drive và smash.
- Không để cầu bay xuyên qua vợt hoặc nhân vật.

## 4. DOUBLES TACTICAL LOGIC

Cải thiện logic bốn người chơi.

Mỗi đội phải có sự phối hợp giữa người chơi phía trước và phía sau.

Các trạng thái cần xem xét:

- READY
- SPLIT_STEP
- MOVE
- PREPARE
- HIT
- RECOVER
- DEFEND
- ATTACK

Yêu cầu:

- Người chơi phía trước ưu tiên cầu ngắn và cầu lưới.
- Người chơi phía sau ưu tiên cầu cao và tấn công.
- Khi một người di chuyển, người còn lại phải bù vị trí.
- Không để hai người cùng đội đứng yên quá lâu.
- Không để hai người cùng lao về một quả cầu nếu không có chủ đích.
- Vị trí nhân vật phải phù hợp với hướng cầu và tình huống rally.

## 5. IMPACT & STORYTELLING

Cải thiện các pha hành động quan trọng.

### Smash

Thể hiện rõ:

1. Preparation.
2. Jump hoặc weight transfer.
3. Racket acceleration.
4. Contact.
5. Shuttlecock acceleration.
6. Follow-through.
7. Opponent reaction.

### Defensive Save

Thể hiện rõ:

1. Detect incoming shuttlecock.
2. Move toward shuttlecock.
3. Plant foot.
4. Launch or dive.
5. Reach with racket.
6. Contact shuttlecock.
7. Landing.
8. Recovery.

Pha cứu cầu phải có kết quả rõ ràng. Người xem phải hiểu rằng nhân vật thực sự cứu được cầu.

### Rally Ending

Không kết thúc video bằng một tư thế đứng giơ tay thiếu ngữ cảnh.

Cần thể hiện:

- Cầu chạm đất hoặc đối thủ không cứu được.
- Phản ứng của người thắng.
- Phản ứng của người thua.
- CTA ngắn xuất hiện ngay trên cảnh kết thúc.

---

## 6. AUDIO DESIGN

Tiếp tục sử dụng hướng Stylized Realistic Audio.

Không sử dụng nguyên bản âm thanh trận đấu thật làm nền liên tục vì rất khó đồng bộ với animation.

Ưu tiên:

1. Shuttlecock and racket impact.
2. Movement foley có chọn lọc.
3. Ambient stadium rất nhẹ.
4. Crowd reaction tại các điểm nhấn.
5. Background music nếu thực sự cần.

Nguyên tắc:

- Không thêm âm thanh cho mọi chuyển động.
- Không phát crowd liên tục.
- Không lạm dụng whoosh.
- Âm thanh phải đồng bộ với sự kiện.
- Có khoảng lặng ngắn trước những pha hành động quan trọng.

Thứ tự ưu tiên:

Audio Synchronization > Naturalness > Immersion > Cinematic Effects.

---

## 7. SHORT-FORM RETENTION

Định hướng video khoảng 30–35 giây.

Cấu trúc:

- 0–2s: Hook mạnh.
- 2–5s: Setup.
- 5–13s: Build-up.
- 13–25s: Climax.
- 25–30s: Payoff.
- 30–35s: Ending và CTA nếu cần.

Yêu cầu:

- Hành động phải xuất hiện ngay từ đầu.
- Không có đoạn sân trống hoặc nhân vật đứng yên kéo dài.
- Các thay đổi góc quay phải có mục đích.
- Không lạm dụng text overlay.
- Không để text che shuttlecock hoặc nhân vật.
- CTA không nên kéo dài quá 1–1,5 giây nếu không có lý do.

---

## 8. IMPLEMENTATION WORKFLOW

Không được bắt đầu bằng việc chỉnh sửa hàng loạt hoặc rewrite project.

Thực hiện theo quy trình:

### Phase 1 — Audit

Kiểm tra:

- Project structure.
- Animation Engine.
- Character Rig.
- Badminton Physics.
- Camera System.
- Court Rendering.
- Color Configuration.
- Background and Audience Rendering.
- Lighting System.
- Audio Engine.
- Render Pipeline.

Xác định những component có thể tái sử dụng và những component cần cải thiện.

### Phase 2 — Planning

Tạo:

- `review_v5.md`
- `plan_v5.md`
- `visual_style_guide_v5.md`
- `storyboard_v5.md`

Trong đó `visual_style_guide_v5.md` phải mô tả:

- Color palette.
- Court design.
- Audience design.
- Stadium background.
- Lighting.
- Camera perspective.
- Visual hierarchy.

### Phase 3 — Implementation

Ưu tiên triển khai theo thứ tự:

1. Color Design System.
2. Court Design.
3. Audience and Stadium Environment.
4. Lighting and Spatial Depth.
5. Badminton Interaction Engine.
6. Doubles Tactical Logic.
7. Impact and Storytelling.
8. Audio refinement.

Không thay đổi quá nhiều hệ thống cùng lúc nếu có thể gây khó khăn cho việc kiểm thử và xác định nguyên nhân lỗi.

### Phase 4 — Preview

Render preview khoảng 8–12 giây.

Preview phải thể hiện được:

- Sân đấu và khán đài.
- Bốn nhân vật.
- Một pha rally.
- Một cú smash hoặc defensive save.
- Camera và ánh sáng.
- Audio synchronization.

Đánh giá trước khi render toàn bộ video.

### Phase 5 — Full Render & Review

Sau khi preview đạt yêu cầu:

- Render video hoàn chỉnh.
- Kiểm tra visual consistency.
- Kiểm tra animation.
- Kiểm tra audio.
- Kiểm tra video specs.
- Kiểm tra các lỗi render hoặc frame bất thường.

Tạo `review_final_v5.md`.

---

## 9. ACCEPTANCE CRITERIA

V5 chỉ được coi là hoàn thành khi đáp ứng:

### Visual Environment

- [ ] Palette thống nhất toàn video.
- [ ] Sân đấu có thiết kế rõ ràng và chuyên nghiệp.
- [ ] Đường kẻ sân và lưới dễ nhận biết.
- [ ] Khán đài tạo được chiều sâu.
- [ ] Có không gian khán giả nhưng không gây nhiễu.
- [ ] Ánh sáng sân và background phân biệt hợp lý.
- [ ] Không có hiện tượng background biến dạng khi camera chuyển động.

### Gameplay

- [ ] Bốn người chơi có logic phối hợp.
- [ ] Nhân vật có chuyển động chuẩn bị và hồi phục.
- [ ] Vợt và cầu tương tác đúng.
- [ ] Cầu đổi hướng hợp lý sau khi đánh.
- [ ] Smash có cảm giác lực.
- [ ] Defensive save có trình tự và kết quả rõ ràng.

### Short-form

- [ ] Hook xuất hiện ngay đầu.
- [ ] Không có khoảng chết kéo dài.
- [ ] Có cao trào rõ ràng.
- [ ] Có kết quả rally.
- [ ] CTA ngắn và không làm gián đoạn câu chuyện.

### Audio

- [ ] Âm thanh đồng bộ.
- [ ] Không bị quá nhiều hiệu ứng.
- [ ] Crowd reaction có chọn lọc.
- [ ] Không có âm thanh gây khó chịu.

### Output

- [ ] 1080×1920.
- [ ] 9:16.
- [ ] 30 FPS.
- [ ] H.264.
- [ ] AAC Stereo.
- [ ] MP4.
- [ ] Thời lượng mục tiêu 30–35 giây.

---

## 10. DELIVERABLES

Cần cung cấp:

- `review_v5.md`
- `plan_v5.md`
- `visual_style_guide_v5.md`
- `storyboard_v5.md`
- `preview_v5.mp4`
- `final_v5.mp4`
- `review_final_v5.md`
- README cập nhật nếu có thay đổi cấu trúc hoặc cách chạy.

## NGUYÊN TẮC CUỐI CÙNG

Không đánh đổi tính rõ ràng của gameplay để lấy hiệu ứng hình ảnh.

Không làm background quá chi tiết khiến người xem mất tập trung.

Không thêm hiệu ứng chỉ để video trông phức tạp hơn.

Mục tiêu là tạo ra một trận cầu lông stickman có:

- Gameplay thuyết phục.
- Nhân vật chuyển động tự nhiên.
- Sân đấu và nhà thi đấu đẹp.
- Màu sắc chuyên nghiệp.
- Không gian khán giả có chiều sâu.
- Cao trào rõ ràng.
- Âm thanh đồng bộ.
- Khả năng giữ chân người xem tốt.

**Hãy ưu tiên chất lượng tổng thể và tính nhất quán của từng frame, thay vì chỉ tập trung làm đẹp một vài cảnh riêng lẻ.**