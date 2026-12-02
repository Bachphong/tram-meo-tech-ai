#!/usr/bin/env python3
"""Xuất đợt 2 gồm 5 video ngắn 9:16 (video_06..video_10) chủ đề tìm kiếm cao (Buyer-Intent + Hot Trend)
có khung Hook vàng/đỏ nổi bật 2.5 giây đầu + câu hỏi kích bình luận cuối video.
"""

from __future__ import annotations

from pathlib import Path
from make_short_video import build_video

BATCH2_SPECS = [
    {
        "filename": "video_06_aula_f75_review.mp4",
        "cover": "cover-desk-setup.jpg",
        "cta": "Bạn đang gõ bàn phím nào? Comment tên + xem link AULA F75 ở Bình luận!",
        "scenes": [
            {
                "badge": "REVIEW THẬT • 60S",
                "headline": "AULA F75 hơn 1 triệu — Có đáng tiền như lời đồn?",
                "subtext": "Hơn 2.000 lượt bán/tháng, nhưng xem hết 2 nhược điểm này trước khi mua!",
                "voice": "Bàn phím cơ AULA F75 tầm giá hơn một triệu đang cực hot với hơn hai nghìn lượt bán mỗi tháng. Nhưng có thật sự đáng mua không? Xem hết ưu và nhược điểm trong bốn mươi giây nhé!",
            },
            {
                "badge": "ĐIỂM ĂN TIỀN #1",
                "headline": "Gõ êm & trầm ngay khi mở hộp",
                "subtext": "Có sẵn Gasket Mount + foam lót đầy đủ, không cần tháo ra tự mod lại.",
                "voice": "Điểm ăn tiền nhất là hãng đã lót sẵn foam và cấu trúc Gasket Mount. Mở hộp ra là gõ êm, tiếng trầm cực sướng tay, không cần biết mod phím vẫn dùng ngon.",
            },
            {
                "badge": "ĐIỂM ĂN TIỀN #2",
                "headline": "3 Mode kết nối + Pin 4000mAh",
                "subtext": "Cắm dây, không dây 2.4GHz, Bluetooth 3 máy + núm xoay chỉnh âm lượng.",
                "voice": "Thứ hai là đủ ba chế độ kết nối dây, không dây hai chấm bốn và Bluetooth chuyển nhanh giữa laptop, PC và iPad. Pin bốn nghìn dùng nhiều tuần mới phải sạc.",
            },
            {
                "badge": "NHƯỢC ĐIỂM CẦN BIẾT",
                "headline": "Không có cụm phím số Numpad",
                "subtext": "Ai làm kế toán nhập số cả ngày nên cân nhắc; làm đêm nên kèm đèn màn hình.",
                "voice": "Nhược điểm là layout bảy mươi lăm phần trăm nên không có cụm phím số bên phải. Nếu bạn làm kế toán nhập số liên tục thì nên cân nhắc kỹ nhé.",
            },
            {
                "badge": "KẾT LUẬN",
                "headline": "Ngân sách ~1.1 triệu rất khó chê!",
                "subtext": "Bạn đang dùng bàn phím nào? Comment bên dưới! Link shop uy tín mình để ở Bình luận/Bio.",
                "voice": "Tóm lại tầm một triệu mốt mà thích gọn đẹp, gõ êm thì AULA F75 cực kỳ đáng tiền. Bạn đang dùng bàn phím nào? Bình luận bên dưới cho mọi người cùng tham khảo nhé!",
            },
        ],
    },
    {
        "filename": "video_07_den_lymax_chong_moi_mat.mp4",
        "cover": "cover-desk-setup.jpg",
        "cta": "Bạn hay ngồi máy tính tới mấy giờ đêm? Comment + xem link LYMAX Mall ở Bình luận!",
        "scenes": [
            {
                "badge": "CỨU MẮT DÂN CÀY ĐÊM",
                "headline": "Tắt đèn phòng ngồi máy tính? Mắt hỏng cực nhanh!",
                "subtext": "Đèn bàn thường thì chói lóa màn hình — thử giải pháp chỉ ~500K này.",
                "voice": "Anh em đi làm tối về hay tắt đèn phòng ngồi máy tính cho đỡ ảnh hưởng gia đình, nhưng nhìn màn hình sáng trong phòng tối cực kỳ hại mắt. Thứ năm trăm nghìn này giải quyết gọn luôn!",
            },
            {
                "badge": "CÔNG NGHỆ BẤT ĐỐI XỨNG",
                "headline": "Chỉ rọi bàn phím — KHÔNG hắt lên màn hình",
                "subtext": "Đèn treo màn hình LYMAX chiếu sáng góc nghiêng chống chói hoàn toàn.",
                "voice": "Đèn treo màn hình LYMAX dùng thấu kính chiếu sáng bất đối xứng. Ánh sáng chỉ rọi xuống đúng khu vực bàn phím và sổ tay, tuyệt đối không hắt vào mặt kính màn hình và không chiếu vào mắt.",
            },
            {
                "badge": "3 MÀU ÁNH SÁNG",
                "headline": "Trắng làm việc — Vàng ấm đọc đêm",
                "subtext": "Tùy chỉnh độ sáng mượt mà, kẹp thẳng lên màn hình không tốn chỗ trên bàn.",
                "voice": "Có đủ ba màu ánh sáng từ trắng tập trung đến vàng ấm dịu mắt trước khi ngủ. Kẹp gọn lên cạnh trên màn hình, cắm nguồn USB máy tính là tự bật tắt cực tiện.",
            },
            {
                "badge": "MẸO CHỌN MUA",
                "headline": "Chọn bản Shopee Mall để tránh LED nhấp nháy",
                "subtext": "Bạn hay thức làm máy tính tới mấy giờ? Comment bên dưới nhé! Link Mall ở Bình luận/Bio.",
                "voice": "Lưu ý nhỏ là nên chọn đúng hàng chính hãng Shopee Mall để đèn không bị nhấp nháy gây nhức đầu. Bạn hay ngồi máy tới mấy giờ đêm? Bình luận bên dưới nhé!",
            },
        ],
    },
    {
        "filename": "video_08_don_o_c_20gb.mp4",
        "cover": "cover-windows-speed.jpg",
        "cta": "Ổ C máy bạn đang trống mấy GB? Comment bên dưới! Link SSD 1TB Mall ở Bình luận.",
        "scenes": [
            {
                "badge": "CẤP CỨU Ổ C ĐỎ",
                "headline": "Ổ C báo đỏ làm Windows 11 giật lag?",
                "subtext": "Làm ngay 3 bước chuẩn Microsoft này trống tức thì 10–20GB không mất dữ liệu!",
                "voice": "Ổ C trên máy Windows 11 báo đỏ lòm làm máy mở gì cũng đơ? Làm ngay ba bước có sẵn này, trống tức thì mười đến hai mươi ghi mà không sợ xóa nhầm dữ liệu!",
            },
            {
                "badge": "BƯỚC 1 / 3",
                "headline": "Xóa file rác Windows Update cũ",
                "subtext": "Gõ Disk Cleanup -> chọn ổ C -> Clean up system files -> tích Windows Update Cleanup.",
                "voice": "Bước một, mở Disk Cleanup chọn ổ C, bấm Clean up system files rồi tích vào Windows Update Cleanup. Riêng mục này thường giải phóng ngay từ năm đến mười lăm ghi.",
            },
            {
                "badge": "BƯỚC 2 / 3",
                "headline": "Dọn sạch thư mục %temp%",
                "subtext": "Bấm Windows + R -> gõ %temp% -> Ctrl + A -> Shift + Delete (file đang chạy bấm Skip).",
                "voice": "Bước hai, bấm Windows R, gõ phần trăm temp phần trăm, bấm Control A rồi Shift Delete để xóa sạch rác tạm do phần mềm để lại.",
            },
            {
                "badge": "BƯỚC 3 / 3",
                "headline": "Ổ 128–256GB hay bị đầy lại liên tục?",
                "subtext": "Lên SSD NVMe 1TB (KIOXIA Gen 4 BH 5 năm) giải quyết triệt để. Ổ C bạn còn trống mấy GB?",
                "voice": "Còn nếu ổ C của bạn chỉ một trăm hai tám hay hai năm sáu ghi thì vài tháng lại đầy. Nâng cấp SSD NVMe một tê ra bai sẽ mượt bền nhiều năm. Ổ C máy bạn đang trống bao nhiêu ghi? Comment bên dưới nhé!",
            },
        ],
    },
    {
        "filename": "video_09_hub_ugreen_7in1.mp4",
        "cover": "cover-desk-setup.jpg",
        "cta": "Laptop bạn có mấy cổng USB? Comment + xem link Hub UGREEN Mall ở Bình luận!",
        "scenes": [
            {
                "badge": "CẢNH BÁO PHỤ KIỆN",
                "headline": "Laptop 20 triệu — Đừng cắm Hub Type-C 50K!",
                "subtext": "3 lỗi cực nguy hiểm khi dùng Hub rẻ tiền ít người để ý.",
                "voice": "Laptop mỏng nhẹ mua hai ba chục triệu nhưng lại tiếc tiền mua chiếc Hub Type C năm chục nghìn? Cẩn thận ba rủi ro cực khó chịu sau đây!",
            },
            {
                "badge": "RỦI RO THỰC TẾ",
                "headline": "Rớt HDMI giữa buổi họp & nóng ran cổng sạc",
                "subtext": "Hub vỏ nhựa không tản nhiệt, không có mạch bảo vệ sạc PD rất dễ hại cổng Type-C.",
                "voice": "Hub giá rẻ dùng vỏ nhựa kém tản nhiệt nên cắm chuột, xuất máy chiếu và sạc cùng lúc sẽ nóng ran, mất tín hiệu giữa buổi họp, nặng hơn còn làm chập cổng sạc trên main.",
            },
            {
                "badge": "GIẢI PHÁP AN TOÀN",
                "headline": "Hub UGREEN 7-in-1 — Vỏ nhôm + Sạc PD 100W",
                "subtext": "Đủ HDMI, USB 3.0, khe thẻ SD/TF, hỗ trợ OTG, Shopee Mall bảo hành 18 tháng.",
                "voice": "Thay vào đó hãy chọn Hub vỏ nhôm có mạch bảo vệ như UGREEN bảy trong một: hỗ trợ sạc PD một trăm oát, đủ cổng HDMI, USB ba chấm không, đọc thẻ nhớ và bảo hành chính hãng mười tám tháng.",
            },
            {
                "badge": "LƯU Ý NHỎ",
                "headline": "Đầu tư 1 lần dùng yên tâm nhiều năm",
                "subtext": "Laptop bạn có mấy cổng USB? Comment bên dưới! Link UGREEN Mall ở Bình luận/Bio.",
                "voice": "Một cục nhỏ gọn bỏ balo đi họp cực yên tâm. Laptop của bạn hiện có mấy cổng USB? Bình luận bên dưới cho mình biết nhé!",
            },
        ],
    },
    {
        "filename": "video_10_tin_ai_bao_mat_2026.mp4",
        "cover": "cover-ai-tools.jpg",
        "cta": "Bạn dùng AI nào nhiều nhất (ChatGPT, Gemini hay Claude)? Comment bên dưới nhé!",
        "scenes": [
            {
                "badge": "TIN NÓNG AI 2026",
                "headline": "Các ông lớn kiện nhau vì dữ liệu AI — Bạn cần làm gì?",
                "subtext": "3 thói quen giúp bạn dùng AI làm việc nhanh gấp đôi mà không lo lộ thông tin.",
                "voice": "Cuối năm hai nghìn không trăm hai sáu, các ông lớn công nghệ liên tục tranh chấp về dữ liệu huấn luyện AI. Vậy người đi làm dùng AI hàng ngày cần chú ý ba việc gì để an toàn?",
            },
            {
                "badge": "VIỆC 1 / 3",
                "headline": "Tắt quyền lấy lịch sử chat đi huấn luyện AI",
                "subtext": "Mở Settings -> Data Controls (ChatGPT) hoặc Gemini Activity để tắt ngay.",
                "voice": "Thứ nhất, vào phần cài đặt dữ liệu trên ChatGPT, Gemini hoặc Google để tắt tùy chọn dùng lịch sử tìm kiếm và đoạn chat cho mục đích huấn luyện.",
            },
            {
                "badge": "VIỆC 2 / 3",
                "headline": "Ẩn danh số liệu trước khi dán vào AI",
                "subtext": "Đổi tên khách hàng, SĐT, mã số thuế thành [Khách A] trước khi nhờ AI sửa văn bản.",
                "voice": "Thứ hai, trước khi nhờ AI sửa hợp đồng hay báo cáo, chỉ cần đổi tên thật và số điện thoại thành Khách A, Số X. AI vẫn sửa mượt mà dữ liệu gốc an toàn tuyệt đối.",
            },
            {
                "badge": "VIỆC 3 / 3",
                "headline": "Dùng Chat tạm thời cho việc nội bộ",
                "subtext": "Bạn đang dùng ChatGPT, Gemini hay Claude nhiều nhất? Comment bên dưới nhé!",
                "voice": "Thứ ba, luôn mở chế độ đoạn chat tạm thời khi xử lý việc công ty. Hiện bạn đang dùng AI nào nhiều nhất trong công việc? Bình luận tên bên dưới nhé!",
            },
        ],
    },
]


def main() -> None:
    for spec in BATCH2_SPECS:
        build_video(spec)
    print(f"[DONE] Đã xuất đợt 2 gồm {len(BATCH2_SPECS)} video viral-hook mới!")


if __name__ == "__main__":
    main()
