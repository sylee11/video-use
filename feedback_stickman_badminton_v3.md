# FEEDBACK & IMPROVEMENT SPECIFICATION --- STICKMAN BADMINTON V2

## 1. Mục tiêu

Nâng cấp project **Stickman Badminton V2** lên phiên bản V3 dựa trên
video `final_v2.mp4`.

Mục tiêu chính không phải thêm nhiều hiệu ứng trang trí, mà là cải thiện
chất lượng chuyển động và tính hợp lý của các pha cầu lông:

1.  Chuyển động hai người chơi phải có tương tác nhân quả.
2.  Quỹ đạo cầu phải liên tục và hợp lý.
3.  Vợt phải đồng bộ với tay và điểm tiếp xúc cầu.
4.  Các động tác smash, phòng thủ và tiếp đất phải có đủ các giai đoạn
    chuyển động.
5.  Giữ phong cách minimal/stickman hiện tại, không tự ý thay đổi toàn
    bộ art direction.

**Nguyên tắc:** Ưu tiên Motion Engine và Badminton Physics trước Visual
Effects.

------------------------------------------------------------------------

## 2. Đánh giá V2

V2 đã cải thiện so với V1 ở các điểm:

-   Thời lượng gọn hơn, khoảng 38 giây.
-   Có cấu trúc phân đoạn rõ hơn: Opening, Rally, Smash, Climax và
    Ending.
-   Có nhãn phân đoạn, motion trails và phần kết thúc rõ ràng hơn.
-   Hình ảnh tổng thể sạch, dễ nhận diện môn cầu lông.
-   Đã có audio stream.

Các điểm còn hạn chế:

-   Chuyển động giữa các keyframe đôi lúc vẫn cứng hoặc thiếu chuyển
    tiếp.
-   Hai người chơi chưa phản ứng nhất quán với cùng một quả cầu.
-   Quỹ đạo shuttlecock chưa tạo cảm giác liên tục và có nguyên nhân rõ
    ràng.
-   Racket chưa thể hiện rõ cán, thân, khung và mặt lưới.
-   Một số pha smash/phòng thủ chưa thể hiện đầy đủ cơ chế chuyển động.
-   Chuyển động thân, vai, hông, chân trụ và trọng lượng cơ thể còn hạn
    chế.
-   Kết quả điểm số ở ending chưa được giải thích hoàn toàn bằng diễn
    biến trước đó.

------------------------------------------------------------------------

## 3. Yêu cầu bắt buộc cho V3

### P0 --- Motion Engine: đồng bộ chuyển động hai người chơi

Đây là ưu tiên cao nhất.

Không tạo animation độc lập cho Player A và Player B. Cần có một luồng
trạng thái chung, trong đó chuyển động của mỗi người chơi phụ thuộc vào
trạng thái và vị trí của shuttlecock.

Ví dụ:

``` text
RALLY
  ├── Player A: Prepare
  ├── Player A: Hit
  ├── Shuttlecock: Travel to Player B
  ├── Player B: Track and Move
  ├── Player B: Hit
  └── Shuttlecock: Travel to Player A
```

Yêu cầu:

-   Xác định người chơi đang có quyền đánh cầu.
-   Xác định vị trí và hướng di chuyển của cầu.
-   Người nhận cầu phải quan sát/di chuyển/đưa vợt về vị trí phù hợp.
-   Người vừa đánh cầu phải có follow-through và recovery.
-   Tránh trường hợp một người chơi đứng yên không có lý do trong khi
    pha cầu vẫn tiếp diễn.
-   Tránh việc cầu thay đổi vị trí nhưng không có hành động đánh tương
    ứng.

Nên thiết kế state machine rõ ràng cho từng player, đồng thời dùng một
match/rally controller để điều phối trạng thái chung.

### P0 --- Badminton Physics: quỹ đạo cầu và điểm tiếp xúc

Yêu cầu:

-   Shuttlecock phải có quỹ đạo liên tục giữa các frame.
-   Quỹ đạo cần thể hiện được hướng, tốc độ và độ cao tương đối.
-   Mỗi lần đổi hướng đáng kể phải gắn với một hành động đánh hoặc một
    sự kiện hợp lý.
-   Xác định contact point giữa racket và shuttlecock.
-   Đồng bộ thời điểm vợt chạm cầu với thời điểm cầu đổi hướng.
-   Không để cầu tự dịch chuyển, biến mất hoặc đổi hướng không có nguyên
    nhân.
-   Có thể đơn giản hóa vật lý để phù hợp phong cách hoạt hình, nhưng
    phải nhất quán.

Tách dữ liệu chuyển động cầu khỏi code vẽ hình để có thể kiểm thử và
điều chỉnh độc lập.

### P1 --- Smash: hoàn thiện chuỗi chuyển động

Smash cần có đủ các giai đoạn:

1.  Preparation --- chuẩn bị tư thế.
2.  Takeoff --- bật nhảy.
3.  Arm acceleration --- tăng tốc tay và vợt.
4.  Contact --- vợt tiếp xúc cầu.
5.  Follow-through --- vung vợt theo quán tính.
6.  Landing --- tiếp đất.
7.  Recovery --- trở về tư thế sẵn sàng.

Yêu cầu:

-   Có chuyển động thân, vai và hông, không chỉ xoay cánh tay.
-   Có sự phối hợp giữa tay cầm vợt và vị trí racket.
-   Contact point phải nhìn thấy được.
-   Cầu phải đổi hướng/tốc độ sau contact.
-   Follow-through và landing không được bị cắt đột ngột.
-   Tư thế trên không cần tự nhiên và nhất quán về tỷ lệ cơ thể.

### P1 --- Defensive Dive / Save: hoàn thiện pha cứu cầu

Dùng chuỗi trạng thái:

``` text
Run
  → Plant Foot
  → Launch
  → Reach
  → Contact
  → Landing
  → Recovery
```

Yêu cầu:

-   Có bước di chuyển lấy đà.
-   Chân trụ phải được thể hiện trước khi lao người.
-   Thân người nghiêng và tay vươn theo hướng cầu.
-   Nếu cứu được cầu, phải có contact point rõ ràng.
-   Sau khi tiếp đất, cần có phản ứng cơ thể và recovery.
-   Không giữ nhân vật ở tư thế nằm ngang quá lâu nếu không có chủ đích.

### P1 --- Character Rig: cải thiện cơ chế cơ thể

Giữ thiết kế stickman hiện tại nhưng cải thiện sự phối hợp giữa các bộ
phận.

Cần xem xét:

-   Body lean.
-   Hip rotation.
-   Shoulder rotation.
-   Arm swing.
-   Wrist/racket orientation.
-   Foot planting.
-   Weight transfer.
-   Landing impact.
-   Recovery pose.

Không chỉ di chuyển các đoạn tay/chân độc lập. Cần có chuyển động toàn
thân để nhân vật có trọng lượng và động lượng.

### P2 --- Racket và Shuttlecock

**Racket:**

Thể hiện được tối thiểu bốn phần:

-   Handle --- cán vợt.
-   Shaft --- thân vợt.
-   Head/frame --- khung vợt.
-   String bed --- mặt lưới.

Không cần chi tiết hiện thực cao, nhưng phải nhận diện được là vợt cầu
lông thay vì một hình oval.

**Shuttlecock:**

-   Tăng kích thước vừa đủ để người xem dễ theo dõi trên video dọc.
-   Giữ hình dạng nhất quán.
-   Có thể dùng motion trail khi tốc độ cao.
-   Không để trail che mất cầu hoặc làm sai hướng di chuyển.
-   Đảm bảo cầu dễ nhìn ở cả nền sáng và khi có hiệu ứng.

### P2 --- Storytelling và Ending

Ending hiện thông báo `POINT • PLAYER A`, nhưng diễn biến trước đó cần
làm rõ hơn lý do Player A thắng điểm.

Hãy thể hiện rõ ít nhất một tình huống:

-   Cầu chạm đất trong sân đối phương.
-   Đối thủ không thể cứu được cầu.
-   Đối thủ đánh cầu ra ngoài.
-   Một sự kiện kết thúc rally có thể nhận biết trực quan.

Chỉ hiển thị kết quả điểm số sau khi tình huống kết thúc đã được thể
hiện.

### P3 --- Visual Effects và Audio

Chỉ thực hiện sau khi Motion Engine và Badminton Physics đạt yêu cầu.

Có thể bổ sung:

-   Âm thanh tiếp xúc vợt/cầu đúng thời điểm contact.
-   Tiếng bước chân.
-   Âm thanh tiếp đất.
-   Âm thanh không khí hoặc hiệu ứng tốc độ cho smash.
-   Motion trails có kiểm soát.
-   Hiệu ứng nhấn mạnh điểm kết thúc rally.

Không dùng hiệu ứng để che giấu chuyển động chưa hợp lý.

------------------------------------------------------------------------

## 4. Yêu cầu về kiến trúc và cách triển khai

Không viết lại toàn bộ project ngay từ đầu.

Trước khi sửa code:

1.  Đọc cấu trúc project hiện tại.
2.  Xác định các module tạo nhân vật, animation, shuttlecock, racket,
    camera, effects và audio.
3.  Xác định phần nào đang hoạt động tốt và cần được giữ lại.
4.  Tìm nguyên nhân cụ thể của các lỗi chuyển động trong V2.
5.  Đề xuất kế hoạch thay đổi theo module.
6.  Chỉ sau đó mới bắt đầu implement.

Kiến trúc mục tiêu có thể tham khảo:

``` text
Match / Rally Controller
        |
        +-- Player A State Machine
        |
        +-- Player B State Machine
        |
        +-- Shuttlecock Trajectory / Physics
        |
        +-- Hit / Contact Resolver
        |
        +-- Animation / Character Rig
        |
        +-- Racket Controller
        |
        +-- Camera / Effects / Audio
```

Đây là định hướng kiến trúc, không bắt buộc phải tạo đúng các class hoặc
file có tên như trên. Hãy tuân theo cấu trúc và convention hiện tại của
project nếu phù hợp.

Yêu cầu kỹ thuật:

-   Tách dữ liệu chuyển động khỏi logic render khi hợp lý.
-   Dùng timeline/keyframe có timestamp rõ ràng.
-   Có interpolation giữa các keyframe để tránh nhảy pose.
-   Dùng cùng một nguồn dữ liệu thời gian cho player, shuttlecock,
    racket, camera và audio.
-   Tránh hard-code các vị trí rời rạc khiến chuyển động không liên tục.
-   Giữ code có thể tái sử dụng cho các kiểu đánh khác nhau.

------------------------------------------------------------------------

## 5. Quy trình thực hiện bắt buộc

Thực hiện theo thứ tự:

### Phase 1 --- Audit

-   Đọc source code hiện tại.
-   Kiểm tra video V2 và các scene/timeline tương ứng.
-   Liệt kê vấn đề, nguyên nhân có khả năng và module liên quan.
-   Không sửa code trước khi hoàn thành audit.

Deliverable: `review_v3.md`

### Phase 2 --- Plan

-   Lập kế hoạch thay đổi theo P0/P1/P2/P3.
-   Nêu rõ file/module dự kiến sửa.
-   Xác định tiêu chí nghiệm thu cho từng hạng mục.
-   Ưu tiên tái sử dụng code tốt từ V2.

Deliverable: `plan_v3.md`

### Phase 3 --- Implement P0

Chỉ triển khai trước:

-   Đồng bộ state của hai người chơi.
-   Quỹ đạo shuttlecock liên tục.
-   Contact point và sự kiện đổi hướng cầu.
-   Interpolation giữa các trạng thái.

Không vội thêm nhiều hiệu ứng.

### Phase 4 --- Preview

Render một đoạn preview riêng dài khoảng **8--12 giây**, có ít nhất:

-   Một chuỗi rally qua lại giữa hai người chơi.
-   Một pha smash có contact point.
-   Một pha phòng thủ hoặc di chuyển cứu cầu.

Deliverable: `preview_v3.mp4`

### Phase 5 --- Review và sửa

Tự review preview theo checklist:

-   Hai người chơi có phản ứng với cùng một quả cầu không?
-   Cầu có di chuyển liên tục không?
-   Thời điểm racket chạm cầu có khớp không?
-   Sau khi đánh, nhân vật có follow-through không?
-   Chân trụ và trọng lượng cơ thể có hợp lý không?
-   Có frame nào bị nhảy pose, teleport hoặc đứng hình bất thường không?
-   Có lỗi clipping hoặc sai tỷ lệ cơ thể không?

Nếu chưa đạt, sửa và render preview lại. Không chuyển sang render toàn
bộ chỉ vì quá trình render thành công.

### Phase 6 --- Final Render

Sau khi preview đạt yêu cầu:

-   Render toàn bộ video.
-   Giữ phong cách minimal hiện tại.
-   Đảm bảo title và nhãn phân đoạn đồng bộ với timeline.
-   Đảm bảo audio đồng bộ với các sự kiện hành động.
-   Kiểm tra video đầu ra bằng cách xem nhiều frame ở các mốc khác nhau,
    không chỉ kiểm tra file có render thành công.

Deliverable: `final_v3.mp4`

------------------------------------------------------------------------

## 6. Tiêu chí nghiệm thu V3

V3 chỉ được xem là đạt khi:

-   [ ] Hai người chơi tương tác theo cùng một rally state.
-   [ ] Cầu có quỹ đạo liên tục và có nguyên nhân khi đổi hướng.
-   [ ] Contact point giữa vợt và cầu rõ ràng.
-   [ ] Smash có preparation, takeoff, contact, follow-through và
    landing.
-   [ ] Defensive save có run-up, plant, launch, reach, landing và
    recovery.
-   [ ] Chuyển động thân, vai, hông và chân phối hợp tự nhiên hơn.
-   [ ] Racket có cán, thân, khung và mặt lưới dễ nhận diện.
-   [ ] Shuttlecock đủ rõ để theo dõi trên màn hình điện thoại.
-   [ ] Không có các đoạn teleport, pose jump hoặc đứng hình không chủ
    đích.
-   [ ] Ending thể hiện được nguyên nhân kết thúc rally trước khi hiển
    thị điểm số.
-   [ ] Audio đồng bộ với các sự kiện chính.
-   [ ] Phong cách minimal của V2 được giữ nhất quán.

------------------------------------------------------------------------

## 7. Quy tắc ưu tiên

Nếu thời gian hoặc độ phức tạp có hạn, hãy ưu tiên theo thứ tự:

1.  **P0 --- Motion Engine và Badminton Physics.**
2.  **P1 --- Smash, Defensive Save và Character Rig.**
3.  **P2 --- Racket, Shuttlecock và Storytelling.**
4.  **P3 --- Visual Effects và Audio polish.**

Không hy sinh tính đúng đắn của chuyển động để đổi lấy hiệu ứng đẹp mắt.

## 8. Deliverables

Cần bàn giao:

``` text
review_v3.md
plan_v3.md
preview_v3.mp4
final_v3.mp4
README.md (cập nhật cách chạy/render nếu có thay đổi)
```

Trong báo cáo cuối cùng, ghi rõ:

-   Những vấn đề V2 đã được xử lý.
-   Những vấn đề chưa xử lý và lý do.
-   Các module/file đã thay đổi.
-   Cách chạy preview và final render.
-   Các giới hạn còn tồn tại.

**Yêu cầu cuối cùng:** Hãy xem V2 là nền tảng cần cải tiến, không phải
sản phẩm cần vứt bỏ. Giữ lại những phần đang hoạt động tốt và tập trung
giải quyết các vấn đề cốt lõi về chuyển động, tương tác và vật lý cầu
lông.
