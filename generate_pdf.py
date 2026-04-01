#!/usr/bin/env python3
"""Generate Xiaomi Storyboard PDF - first 2 scenes."""

from fpdf import FPDF
import arabic_reshaper
from bidi.algorithm import get_display
import os


def ar(text):
    """Reshape and reorder Arabic text for correct RTL display in PDF."""
    reshaped = arabic_reshaper.reshape(text)
    return get_display(reshaped)


class StoryboardPDF(FPDF):
    def __init__(self):
        super().__init__(orientation='L', unit='mm', format='A4')
        self.set_auto_page_break(auto=False)
        font_dir = os.path.dirname(os.path.abspath(__file__))
        font_path = os.path.join(font_dir, "fonts", "NotoSansArabic-Regular.ttf")
        bold_path = os.path.join(font_dir, "fonts", "NotoSansArabic-Bold.ttf")
        noto_path = os.path.join(font_dir, "fonts", "NotoSans-Regular.ttf")
        noto_bold = os.path.join(font_dir, "fonts", "NotoSans-Bold.ttf")
        if os.path.exists(font_path) and os.path.exists(noto_path):
            self.add_font("NotoSans", "", noto_path)
            self.add_font("NotoSans", "B", noto_bold)
            self.add_font("NotoArabic", "", font_path)
            self.add_font("NotoArabic", "B", bold_path)
            self.set_fallback_fonts(["NotoSans"])
            self.ar_font = "NotoArabic"
        else:
            self.ar_font = "Helvetica"

    def draw_bg(self):
        self.set_fill_color(15, 15, 15)
        self.rect(0, 0, 297, 210, 'F')

    def draw_header(self):
        self.set_font(self.ar_font, 'B', 22)
        self.set_text_color(233, 69, 96)
        self.set_xy(10, 8)
        self.cell(277, 12, "Xiaomi Storyboard", align='C')
        self.set_font(self.ar_font, '', 11)
        self.set_text_color(150, 150, 150)
        self.set_xy(10, 20)
        self.cell(277, 8, text=ar("إعلان منتج شاومي - تجربة أولية"), align='C')
        self.set_draw_color(233, 69, 96)
        self.set_line_width(0.5)
        self.line(30, 30, 267, 30)

    def draw_scene(self, x, y, num, title, frame_func, details):
        w = 125
        # Scene box
        self.set_fill_color(25, 25, 25)
        self.set_draw_color(50, 50, 50)
        self.rect(x, y, w, 155, 'DF')

        # Scene header bg
        self.set_fill_color(30, 30, 30)
        self.rect(x, y, w, 18, 'F')
        self.set_draw_color(50, 50, 50)
        self.line(x, y + 18, x + w, y + 18)

        # Scene number
        self.set_font("Courier", 'B', 18)
        self.set_text_color(233, 69, 96)
        self.set_xy(x + w - 30, y + 2)
        self.cell(25, 14, num, align='C')

        # Scene title
        self.set_font(self.ar_font, 'B', 11)
        self.set_text_color(220, 220, 220)
        self.set_xy(x + 5, y + 2)
        self.cell(w - 35, 14, text=ar(title), align='R')

        # Frame area
        fx, fy, fw, fh = x + 5, y + 22, w - 10, 55
        self.set_fill_color(18, 18, 35)
        self.set_draw_color(40, 40, 60)
        self.rect(fx, fy, fw, fh, 'DF')
        frame_func(fx, fy, fw, fh)

        # Details
        dy = y + 82
        for label, value in details:
            self.set_font(self.ar_font, 'B', 8)
            self.set_text_color(233, 69, 96)
            self.set_xy(x + 3, dy)
            self.cell(w - 6, 5, text=ar(label), align='R')

            self.set_font(self.ar_font, '', 7.5)
            self.set_text_color(180, 180, 180)
            self.set_xy(x + 3, dy + 5)
            self.multi_cell(w - 6, 4, text=ar(value), align='R')
            dy += 14

    def draw_frame_1(self, fx, fy, fw, fh):
        """Scene 1: Device intro with glow."""
        cx, cy = fx + fw / 2, fy + fh / 2
        for r in [30, 22, 15]:
            self.set_draw_color(233, 69, 96)
            self.set_line_width(0.3)
            self.ellipse(cx - r, cy - r, r * 2, r * 2, 'D')
        pw, ph = 22, 42
        self.set_fill_color(22, 33, 62)
        self.set_draw_color(233, 69, 96)
        self.set_line_width(0.6)
        self.rect(cx - pw / 2, cy - ph / 2, pw, ph, 'DF')
        self.set_fill_color(15, 52, 96)
        self.rect(cx - pw / 2 + 2, cy - ph / 2 + 5, pw - 4, ph - 12, 'F')
        self.set_font("Helvetica", 'B', 6)
        self.set_text_color(233, 69, 96)
        self.set_xy(cx - 10, cy - 3)
        self.cell(20, 6, "Xiaomi", align='C')

    def draw_frame_2(self, fx, fy, fw, fh):
        """Scene 2: Screen showcase with specs."""
        cx, cy = fx + fw / 2 - 10, fy + fh / 2
        pw, ph = 24, 44
        px, py = cx - pw / 2, cy - ph / 2
        self.set_fill_color(22, 33, 62)
        self.set_draw_color(83, 52, 131)
        self.set_line_width(0.6)
        self.rect(px, py, pw, ph, 'DF')
        self.set_fill_color(15, 52, 96)
        self.rect(px + 2, py + 4, pw - 4, ph - 10, 'F')
        self.set_fill_color(233, 69, 96)
        self.rect(px + 4, py + 7, 14, 2, 'F')
        self.set_fill_color(83, 52, 131)
        self.rect(px + 4, py + 11, 10, 1.5, 'F')
        self.rect(px + 4, py + 14, 12, 1.5, 'F')
        self.set_fill_color(40, 25, 60)
        self.rect(px + 4, py + 18, 14, 10, 'F')
        sx = cx + pw / 2 + 8
        self.set_font("Helvetica", 'B', 8)
        self.set_text_color(233, 69, 96)
        self.text(sx, cy - 10, "AMOLED")
        self.set_font("Helvetica", '', 7)
        self.set_text_color(180, 180, 180)
        self.text(sx, cy - 3, "120Hz")
        self.text(sx, cy + 4, "2K Display")
        self.set_draw_color(83, 52, 131)
        self.set_line_width(0.2)
        self.line(cx + pw / 2 + 1, cy - 5, sx - 1, cy - 11)
        self.line(cx + pw / 2 + 1, cy, sx - 1, cy - 4)
        self.line(cx + pw / 2 + 1, cy + 5, sx - 1, cy + 3)


def main():
    pdf = StoryboardPDF()
    pdf.add_page()
    pdf.draw_bg()
    pdf.draw_header()

    scene1_details = [
        ("الحركة:", "زووم بطيء على الجهاز مع إضاءة خافتة تتصاعد"),
        ("المدة:", "٣ ثوانٍ"),
        ("الصوت:", "موسيقى هادئة إلكترونية + صوت تشغيل"),
        ("النص:", "—"),
        ("ملاحظات:", "خلفية داكنة، توهج أحمر حول الحواف"),
    ]
    pdf.draw_scene(160, 35, "01", "المشهد الافتتاحي", pdf.draw_frame_1, scene1_details)

    scene2_details = [
        ("الحركة:", "دوران الجهاز ٤٥ درجة مع تكبير على الشاشة"),
        ("المدة:", "٤ ثوانٍ"),
        ("الصوت:", "استمرار الموسيقى + صوت سووش"),
        ("النص:", "شاشة AMOLED بدقة 2K ومعدل تحديث 120Hz"),
        ("ملاحظات:", "التركيز على جودة الشاشة وألوانها"),
    ]
    pdf.draw_scene(15, 35, "02", "عرض الشاشة", pdf.draw_frame_2, scene2_details)

    pdf.set_font("Helvetica", '', 8)
    pdf.set_text_color(80, 80, 80)
    pdf.set_xy(10, 195)
    pdf.cell(277, 8, "Xiaomi Storyboard  |  2 Scenes Test  |  Page 1/1", align='C')

    out_path = os.path.join(os.path.dirname(os.path.abspath(__file__)), "xiaomi_storyboard.pdf")
    pdf.output(out_path)
    print(f"PDF generated: {out_path}")


if __name__ == "__main__":
    main()
