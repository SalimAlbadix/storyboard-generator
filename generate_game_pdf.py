#!/usr/bin/env python3
"""Generate Robot Game Storyboard PDF - 6 scenes across 3 landscape pages."""

from fpdf import FPDF
import arabic_reshaper
from bidi.algorithm import get_display
import os

RED = (233, 69, 96)
PURPLE = (83, 52, 131)
BLUE = (15, 52, 96)
PANEL = (22, 33, 62)
GRAY = (90, 90, 90)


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
        self.set_text_color(*RED)
        self.set_xy(10, 8)
        self.cell(277, 12, "Robot Game Storyboard", align='C')
        self.set_font(self.ar_font, '', 11)
        self.set_text_color(150, 150, 150)
        self.set_xy(10, 20)
        self.cell(277, 8, text=ar("لوحة قصصية للعبة الروبوت والقلوب"), align='C')
        self.set_draw_color(*RED)
        self.set_line_width(0.5)
        self.line(30, 30, 267, 30)

    def draw_scene(self, x, y, num, title, frame_func, details):
        w = 125
        self.set_fill_color(25, 25, 25)
        self.set_draw_color(50, 50, 50)
        self.rect(x, y, w, 155, 'DF')

        self.set_fill_color(30, 30, 30)
        self.rect(x, y, w, 18, 'F')
        self.set_draw_color(50, 50, 50)
        self.line(x, y + 18, x + w, y + 18)

        self.set_font("Courier", 'B', 18)
        self.set_text_color(*RED)
        self.set_xy(x + w - 30, y + 2)
        self.cell(25, 14, num, align='C')

        self.set_font(self.ar_font, 'B', 11)
        self.set_text_color(220, 220, 220)
        self.set_xy(x + 5, y + 2)
        self.cell(w - 35, 14, text=ar(title), align='R')

        fx, fy, fw, fh = x + 5, y + 22, w - 10, 55
        self.set_fill_color(18, 18, 35)
        self.set_draw_color(40, 40, 60)
        self.rect(fx, fy, fw, fh, 'DF')
        frame_func(fx, fy, fw, fh)

        dy = y + 82
        for label, value in details:
            self.set_font(self.ar_font, 'B', 8)
            self.set_text_color(*RED)
            self.set_xy(x + 3, dy)
            self.cell(w - 6, 5, text=ar(label), align='R')

            self.set_font(self.ar_font, '', 7.5)
            self.set_text_color(180, 180, 180)
            self.set_xy(x + 3, dy + 5)
            self.multi_cell(w - 6, 4, text=ar(value), align='R')
            dy += 14

    # ----- drawing primitives -----
    def heart(self, cx, cy, s, full):
        """Draw a heart centred at (cx, cy), width ~s."""
        r = s * 0.27
        lobe_y = cy - s * 0.12
        if full:
            self.set_fill_color(*RED)
            self.set_draw_color(*RED)
            self.ellipse(cx - s * 0.25 - r, lobe_y - r, r * 2, r * 2, 'F')
            self.ellipse(cx + s * 0.25 - r, lobe_y - r, r * 2, r * 2, 'F')
            self.polygon(
                [(cx - s * 0.5, lobe_y), (cx + s * 0.5, lobe_y), (cx, cy + s * 0.55)],
                style='F')
        else:
            self.set_draw_color(*GRAY)
            self.set_line_width(0.3)
            self.ellipse(cx - s * 0.25 - r, lobe_y - r, r * 2, r * 2, 'D')
            self.ellipse(cx + s * 0.25 - r, lobe_y - r, r * 2, r * 2, 'D')
            self.polygon(
                [(cx - s * 0.5, lobe_y), (cx + s * 0.5, lobe_y), (cx, cy + s * 0.55)],
                style='D')

    def hearts_row(self, cx, cy, full, total=3, s=6, gap=9):
        start = cx - (total - 1) * gap / 2
        for i in range(total):
            self.heart(start + i * gap, cy, s, i < full)

    def robot(self, cx, cy, dead=False):
        """Draw a small robot centred horizontally at cx, head top near cy-20."""
        # antenna
        self.set_draw_color(*PURPLE)
        self.set_line_width(0.6)
        self.line(cx, cy - 20, cx, cy - 26)
        self.set_fill_color(*(RED if not dead else GRAY))
        self.ellipse(cx - 1.3, cy - 27.3, 2.6, 2.6, 'F')
        # head
        self.set_fill_color(*PANEL)
        self.set_draw_color(*(PURPLE if not dead else RED))
        self.set_line_width(0.7)
        self.rect(cx - 14, cy - 20, 28, 20, 'DF')
        if not dead:
            # eyes
            for ex in (cx - 6, cx + 6):
                self.set_fill_color(*BLUE)
                self.set_draw_color(*RED)
                self.set_line_width(0.4)
                self.ellipse(ex - 3, cy - 13, 6, 6, 'DF')
                self.set_fill_color(*RED)
                self.ellipse(ex - 1.3, cy - 11.3, 2.6, 2.6, 'F')
            # mouth
            self.set_fill_color(*PURPLE)
            self.rect(cx - 6, cy - 5, 12, 2.2, 'F')
        else:
            # X eyes
            self.set_draw_color(*RED)
            self.set_line_width(0.8)
            for ex in (cx - 6, cx + 6):
                self.line(ex - 3, cy - 15, ex + 3, cy - 9)
                self.line(ex + 3, cy - 15, ex - 3, cy - 9)
            self.line(cx - 5, cy - 4, cx + 5, cy - 4)
        # body
        self.set_fill_color(*BLUE)
        self.set_draw_color(*(PURPLE if not dead else RED))
        self.set_line_width(0.7)
        self.rect(cx - 13, cy + 2, 26, 16, 'DF')

    # ----- scene frames -----
    def frame_start(self, fx, fy, fw, fh):
        cx, cy = fx + fw / 2, fy + fh / 2 + 2
        self.set_font("Helvetica", 'B', 11)
        self.set_text_color(*RED)
        self.set_xy(fx, fy + 4)
        self.cell(fw, 6, "ROBOT GAME", align='C')
        for r, lw in ((14, 0.7), (18, 0.3)):
            self.set_draw_color(*RED)
            self.set_line_width(lw)
            self.ellipse(cx - r, cy - r, r * 2, r * 2, 'D')
        self.set_fill_color(*RED)
        self.polygon([(cx - 4, cy - 6), (cx - 4, cy + 6), (cx + 7, cy)], style='F')
        self.set_font("Helvetica", '', 7)
        self.set_text_color(200, 200, 200)
        self.set_xy(fx, fy + fh - 8)
        self.cell(fw, 5, "PLAY", align='C')

    def make_robot_frame(self, full):
        def _f(fx, fy, fw, fh):
            cx = fx + fw / 2
            self.hearts_row(cx, fy + 8, full, total=3)
            self.robot(cx, fy + fh / 2 + 8)
        return _f

    def frame_lose(self, fx, fy, fw, fh):
        cx = fx + fw / 2
        self.hearts_row(cx, fy + 8, 0, total=3)
        self.robot(cx, fy + fh / 2 + 6, dead=True)
        self.set_font("Helvetica", 'B', 11)
        self.set_text_color(*RED)
        self.set_xy(fx, fy + fh - 9)
        self.cell(fw, 6, "YOU LOSE", align='C')

    def frame_gameover(self, fx, fy, fw, fh):
        cx, cy = fx + fw / 2, fy + fh / 2
        self.set_fill_color(*PANEL)
        self.set_draw_color(*RED)
        self.set_line_width(0.7)
        self.rect(fx + 12, fy + 8, fw - 24, fh - 16, 'DF')
        self.set_font("Helvetica", 'B', 14)
        self.set_text_color(*RED)
        self.set_xy(fx, cy - 11)
        self.cell(fw, 7, "GAME OVER", align='C')
        # restart arc
        self.set_draw_color(220, 220, 220)
        self.set_line_width(0.8)
        for a in range(20, 320, 12):
            import math
            a2 = a + 12
            r = 6
            self.line(cx + r * math.cos(math.radians(a)), cy + 3 + r * math.sin(math.radians(a)),
                      cx + r * math.cos(math.radians(a2)), cy + 3 + r * math.sin(math.radians(a2)))
        self.set_fill_color(220, 220, 220)
        self.polygon([(cx + 4, cy - 5), (cx + 10, cy - 3), (cx + 4, cy + 1)], style='F')
        self.set_font("Helvetica", '', 7)
        self.set_text_color(200, 200, 200)
        self.set_xy(fx, fy + fh - 8)
        self.cell(fw, 5, "REPLAY", align='C')


SCENES = [
    ("01", "شاشة البداية", "frame_start", [
        ("الحركة:", "ظهور شاشة البداية مع زر التشغيل النابض"),
        ("المدة:", "٣ ثوانٍ"),
        ("الصوت:", "موسيقى مقدمة مرحة + نغمة جاهزية"),
        ("النص:", "يمكنك اللعب الآن — اضغط للبدء"),
        ("ملاحظات:", "إخبار اللاعب أنه يستطيع اللعب، زر PLAY واضح"),
    ]),
    ("02", "ظهور الروبوت", "robot3", [
        ("الحركة:", "دخول الروبوت وظهور عداد القلوب الثلاثة"),
        ("المدة:", "٢ ثانية"),
        ("الصوت:", "صوت تشغيل الروبوت + نغمة بدء الجولة"),
        ("النص:", "ابدأ اللعب!"),
        ("ملاحظات:", "يبدأ اللاعب برصيد ٣ قلوب ممتلئة"),
    ]),
    ("03", "لمس الروبوت — يتبقى قلبان", "robot2", [
        ("الحركة:", "لمس الروبوت فيهتز وينقص قلب"),
        ("المدة:", "١ ثانية"),
        ("الصوت:", "صوت لمسة + نغمة فقدان قلب"),
        ("النص:", "-١ قلب"),
        ("ملاحظات:", "عند اللمس الأول يصبح عدد القلوب ٢"),
    ]),
    ("04", "لمسة أخرى — يتبقى قلب", "robot1", [
        ("الحركة:", "لمسة ثانية فينقص قلب آخر"),
        ("المدة:", "١ ثانية"),
        ("الصوت:", "نغمة تحذير أعلى حدة"),
        ("النص:", "-١ قلب — احترس!"),
        ("ملاحظات:", "عند اللمس مرة أخرى يصبح العدد ١ ويومض"),
    ]),
    ("05", "لمسة أخيرة — الخسارة", "frame_lose", [
        ("الحركة:", "اللمسة الثالثة تنهي القلوب، يتوقف الروبوت"),
        ("المدة:", "٢ ثانية"),
        ("الصوت:", "نغمة خسارة هابطة + اهتزاز الشاشة"),
        ("النص:", "خسرت!"),
        ("ملاحظات:", "عند اللمس مرة أخرى تنفد القلوب فيخسر"),
    ]),
    ("06", "انتهت اللعبة", "frame_gameover", [
        ("الحركة:", "ظهور شاشة النهاية مع زر إعادة اللعب"),
        ("المدة:", "حتى تفاعل اللاعب"),
        ("الصوت:", "موسيقى نهاية + نقرة عند الإعادة"),
        ("النص:", "انتهت اللعبة — العب مرة أخرى؟"),
        ("ملاحظات:", "عند النقر مرة أخرى تظهر شاشة GAME OVER"),
    ]),
]


def main():
    pdf = StoryboardPDF()
    frame_map = {
        "frame_start": pdf.frame_start,
        "robot3": pdf.make_robot_frame(3),
        "robot2": pdf.make_robot_frame(2),
        "robot1": pdf.make_robot_frame(1),
        "frame_lose": pdf.frame_lose,
        "frame_gameover": pdf.frame_gameover,
    }

    total_pages = (len(SCENES) + 1) // 2
    for page in range(total_pages):
        pdf.add_page()
        pdf.draw_bg()
        pdf.draw_header()
        # right scene (first), then left scene (second) for RTL reading
        positions = [160, 15]
        for slot in range(2):
            idx = page * 2 + slot
            if idx >= len(SCENES):
                break
            num, title, fkey, details = SCENES[idx]
            pdf.draw_scene(positions[slot], 35, num, title, frame_map[fkey], details)

        pdf.set_font("Helvetica", '', 8)
        pdf.set_text_color(80, 80, 80)
        pdf.set_xy(10, 195)
        pdf.cell(277, 8,
                 f"Robot Game Storyboard  |  6 Scenes  |  Page {page + 1}/{total_pages}",
                 align='C')

    out_path = os.path.join(os.path.dirname(os.path.abspath(__file__)),
                            "robot_game_storyboard.pdf")
    pdf.output(out_path)
    print(f"PDF generated: {out_path}")


if __name__ == "__main__":
    main()
