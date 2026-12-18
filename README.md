# Stickman Badminton — Biến video cầu lông thật thành hoạt hình người que 9:16

Chuyển một trận cầu lông thực tế (đánh đơn **1v1** hoặc đánh đôi **2v2**) thành video hoạt hình người que dọc **1080 × 1920 @ 30 FPS** cho **TikTok, YouTube Shorts và Facebook Reels**. Dự án dựng hình bằng **Manim Community Edition**, còn âm thanh (tiếng đánh cầu, nhạc nền, khán giả) đều được tổng hợp bằng code.

Mỗi video đầu vào cho ra một thư mục `output/<tên>/` gồm video hoàn chỉnh, thumbnail dọc và tiêu đề đăng bài song ngữ Việt – Anh.

---

## Phiên bản V5 có gì

**Hình ảnh — nhà thi đấu BWF tối giản (`v5/`)**
- Nền nhà thi đấu xanh hoàng gia (`#094A8A`) với khán đài 3 tầng, khán giả phản ứng theo diễn biến và đèn trần chiếu xuống sân.
- Sân xanh lá 2 sắc độ (`#179B50` / `#1BA657`), vạch trắng, logo chìm `STICKMAN BADMINTON`, cột lưới vàng và ghế trọng tài.
- Bảng quảng cáo LED quanh sân vẽ theo phối cảnh, kèm băng rôn trên khán đài và bảng tỉ số.
- Người que nét trắng: đội sân gần nhấn **đỏ san hô** (`#FF4D5A`), đội sân xa nhấn **xanh trời** (`#38BDF8`). Cầu trắng cổ vàng (`#FACC15`).

**Chuyển động và vật lý**
- Động tác toàn thân: di chuyển chân mượt, xoay hông và vai, nhảy đập, lunge, bay người cứu cầu, ăn mừng và gục khi thua.
- Đánh đôi có xoay đội hình thật: đứng trước–sau khi tấn công, dàn ngang khi phòng thủ. Đánh đơn dùng chung engine, chỉ vẽ 2 người.
- Cầu bay 2.5D có bóng đổ trên sân, nên phân biệt rõ 4 kiểu đánh: bỏ nhỏ, tạt phẳng, phông cao và jump smash.
- Mỗi lần chạm cầu có tia sáng tại điểm tiếp xúc. Cú smash có vệt sáng và rung camera. Điểm kết thúc có gợn sóng vàng và chữ `IN`.

**Dựng video để giữ chân người xem**
- **Intro ~7.5s (4 ô nhịp nhạc):** vào thẳng pha smash → bay người cứu cầu (slow-mo) → cầu bay lên, đối thủ bật nhảy → **dừng hình `WHAT HAPPENS NEXT?`** → vào rally. Intro không lộ người thắng.
- **Rally đầy đủ** theo đúng thứ tự cú đánh trong trận thật, có slow-mo ở các pha cao trào và pill chú thích (`MONSTER SMASH!`, `STILL ALIVE!`, `POINT: TEAM RED!`).
- **Kết thúc:** đội thắng ăn mừng, đội thua gục bên quả cầu, kèm câu hỏi kéo bình luận và `LIKE & FOLLOW`. Cuối cùng camera zoom về đúng khung hình đầu để video **lặp liền mạch**.

**Âm thanh (`v5/audio_v5.py`)**
- Tiếng đánh cầu riêng cho từng kiểu đánh, khớp đúng frame chạm cầu, cùng tiếng bật nhảy, tiếp đất, "ồ" và vỗ tay của khán giả.
- **Nhạc nền thể thao ~128 BPM tự tổng hợp** (không dùng file nhạc ngoài). Nhạc tự hạ nhỏ mỗi khi có tiếng đánh cầu và chạy theo diễn biến trận:
  - dâng lên trước pha cao trào, rồi lặng một nhịp ngay trước cú smash;
  - có tiếng tích tắc lúc dừng hình;
  - có đoạn nhạc chiến thắng khi ăn điểm.
- Chuẩn hóa độ to về **~−14 LUFS**, true peak **≤ −1 dBTP**.

---

## Cấu trúc thư mục

```text
.
├── v5/                         # Phiên bản hiện tại
│   ├── theme.py                # Bảng màu & font dùng chung
│   ├── environment.py          # Nhà thi đấu, khán đài, khán giả, sân
│   ├── advertising.py          # Bảng quảng cáo theo phối cảnh, bảng tỉ số
│   ├── rig_v5.py               # Người que, vợt, cầu, controller đánh đôi + hiệu ứng
│   ├── scenes_v5.py            # Hàm dựng scene dùng chung + trận mẫu V5
│   ├── audio_v5.py             # Âm thanh V5: SFX + nhạc nền + khán giả (MusicPlan)
│   ├── render_test6_v5.py      # Trận test6 (đôi, 2 rally)
│   ├── render_test6claude_v5.py# Trận test6, bản phân tích lại bằng skill Claude
│   ├── render_test55_v5.py     # Trận test55 (đôi, 1 rally 35s)
│   └── render_test7_v5.py      # Trận test7 (đơn) — mẫu cho intro 7.5s & âm thanh mới
├── v4/                         # Bản V4: story engine + CLI ./stickman-v4
├── v3/                         # Engine lõi: rig, vật lý cầu, controller đơn/đôi, SFX 4 lớp
├── v2/                         # Camera (safe-area, rung) & DSP âm thanh nền tảng
├── stickman-v4                 # Lệnh CLI của V4
├── stickman_badminton.py       # Bản V1 gốc (để tham khảo)
├── manim.cfg                   # Cấu hình render mặc định 1080x1920 @ 30 FPS
├── .claude/skills/stickman-badminton-v5/   # Skill cho Claude Code
├── .agents/skills/stickman-badminton-v4|v5/ # Skill cho Antigravity
├── prompt*.md, feedback_*.md   # Yêu cầu & góp ý thiết kế qua từng phiên bản
├── input/                      # Video nguồn (KHÔNG đưa lên Git)
└── output/                     # Kết quả, 1 video = 1 thư mục (KHÔNG đưa lên Git)
```

---

## Cài đặt (không cần Docker hay `sudo`)

Dùng `micromamba` để cài Manim, Cairo/Pango, OpenCV, SciPy và ffmpeg vào thư mục cục bộ `.manim-env/`.

```bash
# 1. Tải micromamba vào .tools/
mkdir -p .tools
curl -Ls https://micro.mamba.pm/api/micromamba/linux-64/latest | tar -xvj -C .tools --strip-components=1 bin/micromamba

# 2. Tạo môi trường Manim cục bộ
./.tools/micromamba create -y -p ./.manim-env -c conda-forge python=3.11 manim opencv scipy

# 3. Cho các script dùng ffmpeg/ffprobe trong .manim-env
#    (bỏ qua nếu máy đã có sẵn ffmpeg)
export PATH="$PWD/.manim-env/bin:$PATH"
```

Lưu ý:
- **Font:** chữ trên video dùng `DejaVu Sans Mono`. Nếu máy chưa có, cài gói `fonts-dejavu` (Ubuntu/Debian), nếu không chữ sẽ bị thay bằng font khác.
- **Video nguồn** không có trong repo. Đặt video của bạn vào `input/<tên>.mp4`.
- **Tiếng vỗ tay thật** lấy từ một đoạn trong `input/test2.mp4`. Nếu không có file này, phần vỗ tay được bỏ qua, các phần âm thanh khác vẫn chạy bình thường.

---

## Cách dùng

### Cách 1 — Dùng Claude Code (khuyên dùng cho V5)

Skill [.claude/skills/stickman-badminton-v5/SKILL.md](.claude/skills/stickman-badminton-v5/SKILL.md) được Claude Code tự nhận khi mở repo. Đặt video vào `input/` rồi yêu cầu:

> *"Tạo video v5 cho input/<tên>.mp4"*

Claude sẽ:
1. phân tích video thật (đơn/đôi, các rally, cú đánh, người thắng);
2. viết `v5/render_<tên>_v5.py` theo mẫu;
3. render, kiểm tra độ to, true peak, vòng lặp và các khung hình;
4. viết tiêu đề song ngữ.

Antigravity dùng skill tương ứng trong [.agents/skills/](.agents/skills/).

### Cách 2 — Tự viết script cho một trận mới

1. Copy mẫu gần nhất:
   - [v5/render_test7_v5.py](v5/render_test7_v5.py) cho đánh đơn (mẫu mới nhất, có intro 7.5s và âm thanh mới);
   - [v5/render_test6_v5.py](v5/render_test6_v5.py) cho đánh đôi nhiều rally.
2. Sửa danh sách `DoublesShot` (thời điểm, người đánh, vị trí, kiểu đánh), các pill chữ, keyframe camera, `HOOK_SEGMENTS` và `build_music_plan`.
3. Chạy từ thư mục gốc của repo:

```bash
./.manim-env/bin/python -m v5.render_<tên>_v5
```

Kết quả nằm trong `output/<tên>/`:

| File | Nội dung |
|---|---|
| `final_v5.mp4` | Video 1080×1920, 30 FPS, H.264 + AAC stereo |
| `thumbnail_v5.png` | Thumbnail dọc 1080×1920 |
| `final_v5_review.jpg` | Lưới 24 khung hình để soát nhanh |
| `titles_v5.md` | Tiêu đề, caption, hashtag, bình luận ghim (VI + EN) |
| `analysis.md` | Phân tích trận: đội, cú đánh, người thắng |

Kiểm tra độ to và true peak:

```bash
ffmpeg -i output/<tên>/final_v5.mp4 -af "ebur128=peak=true" -f null - 2>&1 | tail -n 14
```

### Render lại các trận mẫu

```bash
./.manim-env/bin/python -m v5.render_test7_v5        # Đơn nam, 1 rally 52s     -> output/test7/
./.manim-env/bin/python -m v5.render_test6_v5        # Đôi nam nữ, 2 rally      -> output/test6/
./.manim-env/bin/python -m v5.render_test6claude_v5  # test6 bản phân tích lại -> output/test6-claude/
./.manim-env/bin/python -m v5.render_test55_v5       # Đôi nam, 1 rally 35s     -> output/test55/
./.manim-env/bin/python -m v5.scenes_v5 all          # Trận mẫu V5 gốc          -> output/v5/
```

Các trận này cần đúng file nguồn tương ứng trong `input/`. Mỗi lần render đầy đủ mất vài phút. Manim lưu cache trong `media/`, nên các scene không đổi sẽ không phải render lại.

### Bản cũ (V4 / V3)

```bash
# V4: CLI phân tích -> render -> tiêu đề (nền sáng tối giản)
./stickman-v4 analyze input/<tên>.mp4 --name <tên>
./stickman-v4 render --name <tên> --mode all --format impossible_saves   # hoặc epic_smash, crazy_rally
./stickman-v4 titles <tên> --format impossible_saves

./.manim-env/bin/python -m v4.story_engine all    # Trận mẫu V4   -> output/v4/
./.manim-env/bin/python -m v3.match_test2 full    # Đơn nam V3    -> output/test2/
./.manim-env/bin/python -m v3.match_test33 all    # Đôi nam V3    -> output/test33/
```

---

## Nguồn gốc & giấy phép

Repo này được fork từ [browser-use/video-use](https://github.com/browser-use/video-use) (giấy phép MIT, xem [LICENSE](LICENSE)). Các phần `helpers/`, `skills/`, `install.md`, `SKILL.md` và `tests/` thuộc dự án gốc và được giữ nguyên. Pipeline Stickman Badminton nằm trong `v2/`–`v5/`.

Toàn bộ nhạc và hiệu ứng âm thanh trong video đều được tổng hợp bằng code. Ngoại lệ duy nhất là đoạn vỗ tay tùy chọn, lấy từ video nguồn của chính bạn.
