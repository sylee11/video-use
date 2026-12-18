# AUDIO DESIGN V3 — STYLIZED REALISTIC AUDIO

## Mục tiêu

Thiết kế lại hệ thống âm thanh cho Stickman Badminton theo phong cách:

**Stylized Realistic Audio — Âm thanh chân thực có chọn lọc, được thiết kế riêng cho animation.**

Không cố gắng tái tạo toàn bộ âm thanh của một trận cầu lông thực tế.

Không sử dụng nguyên bản audio của trận đấu thực tế làm nền chính vì âm thanh có thể không đồng bộ với chuyển động trong animation, gây cảm giác hỗn loạn và khó chịu.

Ưu tiên sự đồng bộ giữa âm thanh và hình ảnh, sau đó mới tối ưu cảm giác chân thực.

## 1. Chỉ sử dụng 4 lớp âm thanh chính

### Layer 1 — Ambient Background

- Âm thanh không gian nhà thi đấu rất nhẹ.
- Tiếng khán giả xì xào ở mức nhỏ.
- Room reverb nhẹ.
- Duy trì ổn định xuyên suốt video.
- Không sử dụng quá nhiều âm thanh nền khác nhau.

### Layer 2 — Main Action Sound

Đây là lớp âm thanh quan trọng nhất.

Thiết kế riêng cho các hành động:

- Racket hit.
- Smash.
- Drop shot.
- Drive.
- Shuttlecock landing.

Mỗi loại hành động cần có sound effect riêng.

Tiếng đánh cầu phải rõ, gọn, tự nhiên và đồng bộ chính xác với contact frame.

### Layer 3 — Movement Foley

Chỉ sử dụng những âm thanh thực sự cần thiết:

- Footsteps.
- Jump takeoff.
- Landing.

Không tạo tiếng bước chân cho mọi chuyển động nhỏ.

Không phát âm thanh nếu animation không thể hiện rõ hành động tương ứng.

### Layer 4 — Crowd & Emotion

- Crowd ambience rất nhẹ.
- Phản ứng ồ ngắn sau những pha cầu đẹp.
- Tiếng vỗ tay khi kết thúc điểm.
- Có thể tăng nhẹ cường độ theo mức độ kịch tính.

Không sử dụng tiếng cổ vũ liên tục.

## 2. Event-driven Audio

Toàn bộ âm thanh hành động phải được kích hoạt bởi animation events.

Ví dụ:

- PLAYER_STEP → Footstep.
- PLAYER_JUMP → Jump sound.
- PLAYER_LAND → Landing sound.
- SHUTTLECOCK_CONTACT → Racket impact.
- SMASH → Smash impact.
- RALLY_END → Crowd reaction.

Không tự động phát âm thanh cho mọi keyframe.

Không phát nhiều sound effect chồng lên nhau nếu không có lý do.

## 3. Ưu tiên sự tự nhiên

- Không dùng cùng một sound effect cho mọi cú đánh.
- Sử dụng một số biến thể âm thanh có kiểm soát.
- Không lạm dụng whoosh.
- Không sử dụng tiếng va chạm kiểu game.
- Không sử dụng bass quá mạnh.
- Không sử dụng tiếng khán giả quá lớn.
- Hạn chế reverb và echo.
- Cho phép những khoảng lặng ngắn giữa các hành động.

Đặc biệt, không cần tạo âm thanh cho chuyển động của shuttlecock nếu âm thanh đó không thực sự cải thiện trải nghiệm.

## 4. Audio Mixing

Ưu tiên theo thứ tự:

1. Racket / Shuttlecock.
2. Footsteps / Landing.
3. Ambient Background.
4. Crowd Reaction.
5. Cinematic Enhancement.

Sử dụng các mức âm lượng tương đối phù hợp.

Không để âm thanh nền cạnh tranh với tiếng đánh cầu.

Tránh clipping, giữ true peak không vượt quá -1 dBTP.

## 5. Audio Preview

Trước khi render toàn bộ video:

- Tạo preview dài 8–12 giây.
- Có rally bình thường.
- Có một cú smash.
- Có một pha cứu cầu.
- Có ambience và crowd reaction.

Kiểm tra:

- Âm thanh có khớp animation không?
- Có âm thanh nào xuất hiện không đúng hành động không?
- Có quá nhiều âm thanh cùng lúc không?
- Tiếng đánh cầu có tự nhiên không?
- Crowd reaction có gây khó chịu không?
- Khi nghe trên loa điện thoại, âm thanh có rõ và cân bằng không?

Nếu preview nghe hỗn loạn, hãy giảm số lượng sound effect trước khi tăng âm lượng hoặc thêm hiệu ứng.

## 6. Nguyên tắc cuối cùng

Không cần mô phỏng một trận cầu lông thật với tất cả âm thanh thực tế.

Hãy tạo ra một hệ thống âm thanh tối giản nhưng chất lượng cao, trong đó mỗi âm thanh đều có mục đích rõ ràng.

**Sound synchronization > Naturalness > Immersion > Cinematic Effects.**

Âm thanh phải hỗ trợ chuyển động, làm nổi bật những khoảnh khắc quan trọng và giúp người xem muốn tiếp tục theo dõi video.

Không hy sinh sự dễ chịu khi nghe để đổi lấy quá nhiều hiệu ứng.