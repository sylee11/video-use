# STICKMAN BADMINTON V4 — TỐI ƯU CHO TIKTOK, YOUTUBE SHORTS VÀ FACEBOOK REELS

## 1. MỤC TIÊU DỰ ÁN

Nâng cấp project Stickman Badminton từ V3 lên V4.

Mục tiêu không đơn thuần là cải thiện chất lượng animation mà phải biến video thành một sản phẩm giải trí ngắn, có khả năng thu hút và giữ chân người xem trên các nền tảng:

- TikTok.
- YouTube Shorts.
- Facebook Reels.
 
Định hướng chính:

**Short Video Storytelling + High-quality Animation + Engaging Audio + Strong Visual Hooks.**

Các mục tiêu cần đạt:

1. Thu hút sự chú ý ngay trong 1–2 giây đầu tiên.
2. Khiến người xem muốn tiếp tục theo dõi diễn biến.
3. Có ít nhất một khoảnh khắc đáng nhớ trong mỗi video.
4. Tạo được cao trào rõ ràng.
5. Kết thúc có kết quả và cảm xúc.
6. Khuyến khích người xem bình luận, chia sẻ hoặc xem lại.
7. Duy trì phong cách stickman minimal hiện tại.

## 2. NGUYÊN TẮC TRIỂN KHAI

Đây là nhiệm vụ nâng cấp project hiện tại, không phải xây dựng lại từ đầu.

Trước khi thay đổi code:

- Kiểm tra toàn bộ cấu trúc project.
- Đọc README và tài liệu hiện có.
- Kiểm tra Animation Engine.
- Kiểm tra Character Rig.
- Kiểm tra Badminton Physics.
- Kiểm tra Camera System.
- Kiểm tra Audio Engine.
- Kiểm tra pipeline render video.
- Phân tích video V3 và xác định các hạn chế thực tế.

Không tự ý loại bỏ những phần đang hoạt động tốt.

Không viết lại các module hiện có nếu chỉ cần cải tiến một phần.

Tái sử dụng tối đa code, animation, assets và cấu trúc hiện tại.

Trước khi implement, tạo:

- `review_v4.md`: Đánh giá hiện trạng V3.
- `plan_v4.md`: Kế hoạch triển khai V4.
- `storyboard_v4.md`: Kịch bản và timeline video mới.

Sau khi hoàn thành phân tích, mới bắt đầu triển khai.

---

# 3. SHORT VIDEO STORYTELLING ENGINE

Đây là hạng mục có độ ưu tiên cao nhất.

Video hiện tại có nhiều hành động nhưng chưa có câu chuyện đủ hấp dẫn.

Cần xây dựng Storytelling Engine để mỗi video có:

- Hook.
- Setup.
- Build-up.
- Climax.
- Payoff.
- Ending.

## 3.1. Hook — 0 đến 2 giây

Không mở đầu bằng:

- Màn hình trắng.
- Logo tĩnh.
- Sân cầu không có hành động.
- Nhân vật đứng yên.
- Một đoạn giới thiệu quá dài.

Phải bắt đầu ngay bằng một hành động gây chú ý.

Các kiểu hook nên hỗ trợ:

### Hook A — Impossible Save

Mở đầu bằng một pha cứu cầu cực khó.

Text gợi ý:

"NO WAY HE SAVED THAT!"

### Hook B — Powerful Smash

Mở đầu bằng cú smash mạnh.

Text gợi ý:

"WHAT A SMASH!"

### Hook C — Unexpected Shot

Mở đầu bằng một pha đánh lừa đối thủ.

Text gợi ý:

"HE DIDN'T SEE THAT COMING!"

### Hook D — Near Miss

Mở đầu bằng tình huống cầu sắp chạm đất.

Text gợi ý:

"CAN HE SAVE IT?"

Yêu cầu:

- Hành động phải xuất hiện ngay từ frame đầu.
- Không có khoảng trắng đầu video.
- Không để logo làm chậm phần mở đầu.
- Text phải ngắn, dễ đọc.
- Có thể sử dụng replay ngắn để tạo tò mò nhưng không tiết lộ toàn bộ kết quả.

## 3.2. Setup — 2 đến 5 giây

Giúp người xem hiểu:

- Đây là trận đấu cầu lông đôi.
- Có bốn người chơi.
- Hai đội đang đối đầu.
- Tình huống hiện tại là gì.

Không giải thích quá nhiều bằng chữ.

Ưu tiên kể chuyện bằng hành động và bố cục.

## 3.3. Build-up — 5 đến 13 giây

Tạo nhịp độ tăng dần.

Các hành động có thể bao gồm:

- Đánh cầu qua lại.
- Di chuyển ngang.
- Thay đổi vị trí.
- Đánh sát lưới.
- Clear về cuối sân.
- Drive nhanh.
- Smash chuẩn bị.

Mỗi hành động phải có quan hệ nhân quả với hành động trước đó.

Không tạo chuyển động ngẫu nhiên chỉ để video trông bận rộn.

## 3.4. Climax — 13 đến 25 giây

Đây là phần quan trọng nhất.

Tập trung vào một tình huống nổi bật:

- Một cú smash cực mạnh.
- Một pha phòng thủ khó.
- Một pha dive save.
- Một pha đánh lừa.
- Một chuỗi rally dài.

Không nên nhồi quá nhiều cao trào trong cùng một video.

Mỗi video nên có một điểm nhấn chính và một điểm nhấn phụ.

## 3.5. Payoff — 25 đến 30 giây

Phải cho người xem thấy kết quả của tình huống.

Ví dụ:

- Cầu chạm đất.
- Đối thủ không cứu được.
- Người chơi trả cầu thành công.
- Một pha phản công kết thúc điểm.

Không để video kết thúc khi người xem chưa hiểu kết quả.

## 3.6. Ending — 30 đến 35 giây

- Hiển thị kết quả.
- Có phản ứng của người thắng.
- CTA ngắn.
- Không để màn hình tĩnh quá lâu.

CTA gợi ý:

"WOULD YOU SAVE THIS?"

"RATE THIS SHOT!"

"WHO WON THIS POINT?"

Chỉ sử dụng một thông điệp CTA trong mỗi video.

## 3.7. Thời lượng

Mục tiêu thử nghiệm ban đầu:

- Thời lượng video: 30–35 giây.
- Không bắt buộc mọi video phải có cùng thời lượng.
- Nếu câu chuyện cần ngắn hơn, hãy ưu tiên nhịp dựng thay vì kéo dài nội dung.
- Không cắt bỏ những hành động cần thiết khiến diễn biến trở nên khó hiểu.

---

# 4. ANIMATION ENGINE IMPROVEMENT

Không được hy sinh chất lượng animation để đổi lấy tốc độ dựng.

## 4.1. Character Movement

Cải thiện chuyển động nhân vật:

- Body lean.
- Hip rotation.
- Shoulder rotation.
- Arm acceleration.
- Foot planting.
- Weight transfer.
- Jump.
- Landing.
- Recovery.

Giảm tình trạng:

- Tay chân chuyển động cứng.
- Nhân vật di chuyển nhưng thân người không thay đổi.
- Nhân vật giữ nguyên tư thế quá lâu.
- Chuyển động nhảy giữa hai keyframe.
- Nhân vật chồng lên nhau không hợp lý.

Sử dụng interpolation hợp lý giữa các keyframe.

Ưu tiên chuyển động có anticipation, acceleration và follow-through.

## 4.2. Badminton Doubles Logic

Đây là phần cần cải thiện quan trọng.

Trận đấu đôi phải thể hiện được sự phối hợp của bốn người chơi.

Vai trò cơ bản:

- Người chơi phía trước: kiểm soát khu vực lưới.
- Người chơi phía sau: xử lý cầu cao và các cú smash.
- Hai người chơi phải di chuyển bù vị trí.
- Khi một người tiến lên, người còn lại cần điều chỉnh vị trí để bao quát sân.

Không để hai người cùng di chuyển vào một vị trí mà không có lý do.

Không để nhân vật đứng yên trong khi tình huống cầu yêu cầu phải phản ứng.

Cần xây dựng hệ thống trạng thái cho từng người chơi:

- READY.
- MOVE.
- PREPARE.
- HIT.
- RECOVER.
- DEFEND.
- ATTACK.

Các trạng thái phải được điều khiển bởi diễn biến của rally.

## 4.3. Smash Animation

Xây dựng đầy đủ các giai đoạn:

1. Preparation.
2. Takeoff.
3. Arm Acceleration.
4. Contact.
5. Follow-through.
6. Landing.
7. Recovery.

Yêu cầu:

- Contact point rõ ràng.
- Vợt phải đồng bộ với vị trí cầu.
- Có chuyển động vai và hông.
- Có phản ứng của đối thủ.
- Không để nhân vật giữ nguyên tư thế trên không quá lâu.

## 4.4. Defensive Save / Dive

Xây dựng đầy đủ:

1. Detect incoming shuttlecock.
2. Move toward shuttlecock.
3. Plant foot.
4. Launch.
5. Reach.
6. Contact.
7. Landing.
8. Recovery.

Điểm quan trọng:

Người xem phải nhận ra nhân vật thực sự đang cứu cầu.

Nếu pha cứu cầu thành công, phải thể hiện được cầu bay ngược trở lại sân đối phương.

Không chỉ tạo một tư thế nằm ngang trên sân rồi chuyển sang cảnh tiếp theo.

## 4.5. Racket & Shuttlecock

Cải thiện:

- Kích thước và hình dáng vợt.
- Handle.
- Shaft.
- Head/frame.
- String bed.

Cầu phải:

- Dễ nhìn trên màn hình điện thoại.
- Có quỹ đạo liên tục.
- Có hướng di chuyển rõ.
- Đồng bộ với contact point.
- Không biến mất hoặc thay đổi vị trí bất thường.

Không sử dụng quá nhiều motion trail khiến người xem không nhìn rõ cầu.

---

# 5. CAMERA & VISUAL STORYTELLING

Xây dựng hệ thống camera phục vụ kể chuyện.

Hỗ trợ ba loại góc nhìn:

## 5.1. Wide Shot

Sử dụng khi:

- Giới thiệu sân.
- Cho thấy vị trí bốn người chơi.
- Thể hiện chiến thuật đánh đôi.

## 5.2. Medium Shot

Sử dụng khi:

- Hai hoặc ba người chơi đang tương tác.
- Di chuyển và đánh cầu.
- Phòng thủ hoặc tấn công.

## 5.3. Action Close-up

Sử dụng khi:

- Smash.
- Contact point.
- Dive save.
- Cầu gần chạm đất.
- Tình huống quyết định.

Không zoom liên tục.

Chỉ chuyển camera khi có sự kiện quan trọng.

Camera phải hỗ trợ người xem hiểu diễn biến, không được làm mất khả năng theo dõi quả cầu.

## 5.4. Camera Transition

Có thể sử dụng:

- Smooth zoom.
- Pan.
- Short tracking.
- Quick cut.
- Brief slow-motion.
- Freeze-frame ngắn.

Tránh:

- Camera shake quá mạnh.
- Zoom không có mục đích.
- Chuyển góc quá liên tục.
- Làm cầu hoặc nhân vật ra khỏi khung hình.

---

# 6. VISUAL EFFECTS & TEXT OVERLAY

Giữ phong cách stickman minimal.

Không biến video thành hoạt hình 3D hoặc game animation.

## 6.1. Màu sắc nhân vật

Có thể phân biệt hai đội bằng màu nhấn:

- Đội A: đỏ.
- Đội B: xanh.

Không thay đổi màu sắc tùy tiện giữa các cảnh.

Màu sắc cần nhất quán xuyên suốt video.

## 6.2. Visual Effects

Cải thiện:

- Motion trail.
- Impact flash.
- Speed lines.
- Subtle blur.
- Short slow-motion.
- Contact emphasis.

Nguyên tắc:

- Hiệu ứng ngắn.
- Có mục đích.
- Không che mất cầu.
- Không lạm dụng màu sắc.
- Không sử dụng hiệu ứng kiểu game quá cường điệu.

## 6.3. Text Overlay

Text phải ngắn, dễ đọc và tạo cảm xúc.

Ví dụ:

- WATCH THIS!
- WHAT A SMASH!
- STILL ALIVE!
- IMPOSSIBLE SAVE!
- HOW DID HE GET THAT?
- POINT WON!
- WOULD YOU SAVE THIS?

Không hiển thị quá nhiều chữ cùng lúc.

Không để text che khuất nhân vật hoặc quả cầu.

Đảm bảo chữ nằm trong vùng an toàn của giao diện TikTok, Shorts và Reels.

---

# 7. AUDIO ENGINE

Giữ định hướng âm thanh V3:

**Stylized Realistic Audio.**

Không sử dụng toàn bộ âm thanh thật của một trận đấu làm nền.

Không cố gắng tạo âm thanh cho mọi chuyển động.

Chỉ sử dụng âm thanh có mục đích rõ ràng.

Các lớp âm thanh:

1. Ambient Background.
2. Racket / Shuttlecock.
3. Movement Foley.
4. Crowd Reaction.
5. Optional Background Music.

Yêu cầu:

- Tiếng đánh cầu rõ và tự nhiên.
- Tiếng smash nổi bật.
- Tiếng bước chân chỉ phát khi cần thiết.
- Crowd ambience ở mức nhỏ.
- Crowd reaction chỉ xuất hiện ở điểm nhấn.
- Whoosh sử dụng có chọn lọc.
- Không để âm thanh chồng lấn gây khó chịu.

Tất cả âm thanh hành động phải đồng bộ với animation events.

Ưu tiên:

**Audio Synchronization > Naturalness > Immersion > Cinematic Effects.**

Không hy sinh sự dễ chịu khi nghe để đổi lấy nhiều sound effect.

---

# 8. SHORT VIDEO RETENTION OPTIMIZATION

Đây là hạng mục mới cần được chú trọng.

Mục tiêu là tối ưu trải nghiệm xem trên điện thoại.

## 8.1. First-frame Optimization

Frame đầu tiên phải có hành động hoặc hình ảnh đủ gây chú ý.

Không có frame trắng.

Không fade-in quá lâu.

Không dành thời gian đầu video cho logo.

## 8.2. Visual Changes

Trong quá trình video:

- Có sự thay đổi hành động.
- Có sự thay đổi góc nhìn hợp lý.
- Có những điểm nhấn thị giác.
- Có sự tăng dần về nhịp độ.
- Tránh các đoạn giữ nguyên hình ảnh quá lâu.

Không tạo chuyển cảnh ngẫu nhiên chỉ để tăng tốc độ.

## 8.3. Curiosity Gap

Tạo câu hỏi trong đầu người xem.

Ví dụ:

- Liệu có cứu được quả cầu này không?
- Cú đánh tiếp theo sẽ đi đâu?
- Đội nào sẽ giành điểm?
- Người chơi có thể phản công sau cú smash không?

Không tiết lộ toàn bộ kết quả ngay đầu video nếu điều đó làm mất sự tò mò.

## 8.4. Replay Potential

Tạo một khoảnh khắc khiến người xem muốn xem lại.

Có thể sử dụng:

- Pha cứu cầu cực khó.
- Một cú smash bất ngờ.
- Một pha đánh lừa.
- Một tình huống hài hước.
- Một pha phản công không tưởng.

Không cần tạo replay cho mọi video.

---

# 9. CONTENT FORMAT SYSTEM

Không chỉ tạo một loại video.

Thiết kế hệ thống có thể tái sử dụng Animation Engine cho nhiều format.

Các format cần hỗ trợ:

### Format 1 — Impossible Saves

Các pha cứu cầu không tưởng.

Hook: NO WAY HE SAVED THAT!

### Format 2 — Epic Smash

Các cú smash mạnh và bất ngờ.

Hook: WHAT A SMASH!

### Format 3 — Crazy Rally

Các pha rally dài và liên tục.

Hook: THIS RALLY NEVER ENDS!

### Format 4 — Funny Badminton

Các tình huống hài hước.

Hook: BRO WHAT WAS THAT?

### Format 5 — Trick Shots

Các pha đánh lừa đối thủ.

Hook: HE DIDN'T SEE THAT COMING!

Kiến trúc cần cho phép tạo video mới bằng cách thay đổi:

- Storyboard.
- Match Timeline.
- Action Sequence.
- Camera Plan.
- Audio Plan.
- Text Overlay.

Không cần xây dựng lại toàn bộ Animation Engine cho từng format.

---

# 10. VIDEO SPECIFICATIONS

Cấu hình xuất video:

- Resolution: 1080 × 1920.
- Aspect Ratio: 9:16.
- Frame Rate: 30 FPS.
- Video Codec: H.264.
- Audio Codec: AAC.
- Audio: Stereo.
- Format: MP4.

Thời lượng mục tiêu ban đầu:

30–35 giây.

Có thể thay đổi nếu nội dung thực sự cần thiết.

Yêu cầu:

- Không có frame trắng ở đầu.
- Không có frame đen bất thường.
- Không có âm thanh clipping.
- Không có lỗi đồng bộ âm thanh và hình ảnh.
- Không có text bị cắt.
- Không có vật thể quan trọng nằm ngoài khung hình.
- Không để CTA kéo dài.

---

# 11. WORKFLOW TRIỂN KHAI BẮT BUỘC

Thực hiện theo các giai đoạn:

## Phase 1 — Audit

- Phân tích project V3.
- Kiểm tra kiến trúc.
- Kiểm tra animation.
- Kiểm tra camera.
- Kiểm tra audio.
- Xác định các vấn đề cần sửa.

Output:

`review_v4.md`

## Phase 2 — Planning

- Xây dựng storytelling.
- Viết storyboard.
- Lập timeline.
- Xác định hook.
- Xác định climax.
- Lập camera plan.
- Lập audio plan.

Output:

`plan_v4.md`

`storyboard_v4.md`

## Phase 3 — Implementation

Triển khai theo thứ tự:

1. Short Video Storytelling.
2. Animation Quality.
3. Doubles Movement Logic.
4. Camera System.
5. Visual Effects.
6. Audio Optimization.
7. CTA and Ending.

Không bắt đầu bằng việc thêm nhiều hiệu ứng.

## Phase 4 — Preview

Không render toàn bộ video ngay lập tức.

Tạo preview từ 8–12 giây, bao gồm:

- Hook.
- Rally.
- Smash.
- Defensive Save.

Kiểm tra:

- Hook có đủ thu hút không?
- Chuyển động có tự nhiên không?
- Camera có hợp lý không?
- Cầu có dễ nhìn không?
- Âm thanh có khớp không?
- Có khoảnh khắc đáng nhớ không?

Nếu preview chưa đạt, tiếp tục sửa trước khi render toàn bộ.

Output:

`preview_v4.mp4`

## Phase 5 — Full Render

Sau khi preview đạt yêu cầu:

- Render toàn bộ video.
- Kiểm tra toàn bộ timeline.
- Kiểm tra audio.
- Kiểm tra frame đầu và frame cuối.
- Kiểm tra trên tỷ lệ màn hình điện thoại.

Output:

`final_v4.mp4`

## Phase 6 — Final Review

Tạo:

`review_final_v4.md`

Đánh giá:

- Hook.
- Storytelling.
- Animation.
- Camera.
- Audio.
- Visual Effects.
- Retention Potential.
- Ending.
- Technical Quality.

Không tự đánh giá video là viral hoặc chắc chắn thành công.

Phân biệt rõ đánh giá sáng tạo với hiệu suất thực tế trên nền tảng.

---

# 12. ACCEPTANCE CRITERIA

V4 chỉ được xem là hoàn thành khi đáp ứng các yêu cầu:

## Storytelling

- [ ] Hook xuất hiện ngay từ frame đầu.
- [ ] Không có khoảng trắng mở đầu.
- [ ] Có câu chuyện rõ ràng.
- [ ] Có một climax nổi bật.
- [ ] Có kết quả rõ ràng.
- [ ] CTA ngắn gọn.

## Animation

- [ ] Chuyển động không bị giật.
- [ ] Bốn người chơi có tương tác hợp lý.
- [ ] Không chồng nhân vật bất thường.
- [ ] Vợt và cầu đồng bộ.
- [ ] Smash có đầy đủ các giai đoạn.
- [ ] Defensive Save thể hiện được quá trình cứu cầu.

## Camera & Visual

- [ ] Camera hỗ trợ diễn biến.
- [ ] Không zoom tùy tiện.
- [ ] Nhân vật đủ lớn trên màn hình điện thoại.
- [ ] Cầu dễ nhìn.
- [ ] Text dễ đọc.
- [ ] Không che nội dung quan trọng.

## Audio

- [ ] Tiếng đánh cầu tự nhiên.
- [ ] Âm thanh khớp animation.
- [ ] Không có âm thanh thừa.
- [ ] Crowd không gây khó chịu.
- [ ] Không clipping.
- [ ] Nhạc nền không lấn át tiếng đánh cầu.

## Export

- [ ] 1080 × 1920.
- [ ] 30 FPS.
- [ ] H.264.
- [ ] AAC Stereo.
- [ ] MP4.
- [ ] Không có lỗi đầu/cuối video.

---

# 13. DELIVERABLES

Bắt buộc bàn giao:

1. `review_v4.md`
2. `plan_v4.md`
3. `storyboard_v4.md`
4. `preview_v4.mp4`
5. `final_v4.mp4`
6. `review_final_v4.md`
7. README cập nhật.

Giữ nguyên video V3 và các tài nguyên cũ.

Không ghi đè file gốc.

---

# 14. NGUYÊN TẮC QUAN TRỌNG NHẤT

Không chạy theo hiệu ứng đẹp mà quên mất trải nghiệm người xem.

Không cần làm video phức tạp hơn nếu điều đó khiến hành động khó hiểu.

Không thêm âm thanh chỉ vì animation có chuyển động.

Không kéo dài video chỉ để đủ thời lượng.

Không để logo, CTA hoặc text chiếm quá nhiều thời gian.

Không hy sinh tính tự nhiên của animation.

**Thứ tự ưu tiên cuối cùng:**

1. Hook — khiến người xem dừng lướt.
2. Storytelling — khiến người xem muốn theo dõi.
3. Animation — khiến hành động thuyết phục.
4. Climax — tạo khoảnh khắc đáng nhớ.
5. Audio — tăng cảm xúc.
6. Ending — tạo động lực tương tác và xem lại.

Hãy xây dựng V4 như một video giải trí ngắn chuyên nghiệp, không chỉ là một bản trình diễn kỹ thuật của Animation Engine.

Mục tiêu cuối cùng:

**Người xem phải muốn dừng lại, xem hết video và có lý do để xem lại hoặc chia sẻ.**