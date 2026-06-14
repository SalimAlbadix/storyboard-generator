#!/usr/bin/env python3
"""Generate the ROBO RUN game storyboard PDF (6 scenes, 2 per landscape page)."""

from fpdf import FPDF
import arabic_reshaper
from bidi.algorithm import get_display
import os

# Palette
DARK = (26, 26, 46)
RED = (233, 69, 96)
COIN = (255, 215, 0)
COIN_EDGE = (202, 164, 0)
HEART = (255, 71, 87)
HEART_OFF = (68, 68, 68)
CHAR = (78, 204, 163)
ROBOT = (138, 160, 181)
GROUND = (15, 52, 96)
GROUND_LINE = (83, 52, 131)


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

    # --- page chrome ---
    def draw_bg(self):
        self.set_fill_color(15, 15, 15)
        self.rect(0, 0, 297, 210, 'F')

    def draw_header(self):
        self.set_font("Helvetica", 'B', 24)
        self.set_text_color(*RED)
        self.set_xy(10, 8)
        self.cell(277, 12, "ROBO RUN", align='C')
        self.set_font(self.ar_font, '', 11)
        self.set_text_color(150, 150, 150)
        self.set_xy(10, 20)
        self.cell(277, 8, text=ar("لعبة قفز وتفادي الروبوتات وجمع النقود - ستوري بورد"), align='C')
        self.set_draw_color(*RED)
        self.set_line_width(0.5)
        self.line(30, 30, 267, 30)

    def draw_footer(self, page, total):
        self.set_font("Helvetica", '', 8)
        self.set_text_color(80, 80, 80)
        self.set_xy(10, 198)
        self.cell(277, 8, f"ROBO RUN Storyboard  |  6 Scenes  |  Page {page}/{total}", align='C')

    # --- scene layout ---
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
        self.set_fill_color(*DARK)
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

    # --- reusable sprites ---
    def ground(self, fx, fy, fw, fh, gap=None):
        gy = fy + fh - 12
        self.set_fill_color(*GROUND)
        self.set_draw_color(*GROUND_LINE)
        self.set_line_width(0.4)
        if gap is None:
            self.rect(fx, gy, fw, 12, 'F')
            self.line(fx, gy, fx + fw, gy)
        else:
            g0, g1 = gap
            self.rect(fx, gy, g0 - fx, 12, 'F')
            self.line(fx, gy, g0, gy)
            self.rect(g1, gy, fx + fw - g1, 12, 'F')
            self.line(g1, gy, fx + fw, gy)
        return gy

    def character(self, cx, foot_y):
        # body + head, centered at cx, standing on foot_y
        bw, bh = 6, 7
        self.set_fill_color(*CHAR)
        self.rect(cx - bw / 2, foot_y - bh, bw, bh, 'F')
        r = 3
        self.ellipse(cx - r, foot_y - bh - 2 * r + 0.5, 2 * r, 2 * r, 'F')
        self.set_fill_color(*DARK)
        self.ellipse(cx - 1.8, foot_y - bh - 4.5, 1.2, 1.2, 'F')
        self.ellipse(cx + 0.6, foot_y - bh - 4.5, 1.2, 1.2, 'F')

    def heart(self, cx, cy, s, filled=True):
        self.set_fill_color(*(HEART if filled else HEART_OFF))
        rr = s * 0.30
        lx, rx = cx - s * 0.22, cx + s * 0.22
        ty = cy - s * 0.18
        self.ellipse(lx - rr, ty - rr, 2 * rr, 2 * rr, 'F')
        self.ellipse(rx - rr, ty - rr, 2 * rr, 2 * rr, 'F')
        self.polygon([
            (cx - s * 0.5, cy - s * 0.05),
            (cx + s * 0.5, cy - s * 0.05),
            (cx, cy + s * 0.55),
        ], style='F')

    def coin(self, cx, cy, r):
        self.set_fill_color(*COIN_EDGE)
        self.ellipse(cx - r, cy - r, 2 * r, 2 * r, 'F')
        self.set_fill_color(*COIN)
        ir = r * 0.72
        self.ellipse(cx - ir, cy - ir, 2 * ir, 2 * ir, 'F')

    def robot(self, cx, foot_y):
        w, h = 9, 9
        x, y = cx - w / 2, foot_y - h
        self.set_fill_color(*ROBOT)
        self.rect(x, y, w, h, 'F')
        # antenna
        self.rect(cx - 0.6, y - 2.5, 1.2, 2.5, 'F')
        self.set_fill_color(*RED)
        self.ellipse(cx - 1, y - 4, 2, 2, 'F')
        # visor + eyes
        self.set_fill_color(*DARK)
        self.rect(x + 1.5, y + 2, w - 3, 3, 'F')
        self.set_fill_color(*RED)
        self.ellipse(x + 2.2, y + 2.7, 1.4, 1.4, 'F')
        self.ellipse(x + 5.2, y + 2.7, 1.4, 1.4, 'F')
        # legs
        self.set_fill_color(*GROUND_LINE)
        self.rect(x + 1, foot_y, 2, 2, 'F')
        self.rect(x + w - 3, foot_y, 2, 2, 'F')

    def hud_hearts(self, fx, fy, count_full, total=3):
        for i in range(total):
            self.heart(fx + 6 + i * 8, fy + 6, 4.5, filled=(i < count_full))

    def hud_coins(self, fx, fw, fy, value):
        cx = fx + fw - 8
        self.coin(cx, fy + 6, 3.2)
        self.set_font("Helvetica", 'B', 9)
        self.set_text_color(*COIN)
        self.set_xy(fx + fw - 30, fy + 2.5)
        self.cell(18, 6, value, align='R')

    # --- per-scene frames ---
    def frame_start(self, fx, fy, fw, fh):
        cx, cy = fx + fw / 2, fy + fh / 2
        self.set_font("Helvetica", 'B', 20)
        self.set_text_color(*RED)
        self.set_xy(fx, cy - 18)
        self.cell(fw, 8, "ROBO RUN", align='C')
        self.set_font("Helvetica", '', 6)
        self.set_text_color(140, 140, 140)
        self.set_xy(fx, cy - 8)
        self.cell(fw, 4, "JUMP  DODGE  COLLECT", align='C')
        # start button
        bw, bh = 34, 11
        bx, by = cx - bw / 2, cy + 3
        self.set_fill_color(*RED)
        self.rect(bx, by, bw, bh, 'F')
        self.set_fill_color(*DARK)
        self.polygon([(bx + 7, by + 3), (bx + 7, by + 8), (bx + 12, by + 5.5)], style='F')
        self.set_font("Helvetica", 'B', 9)
        self.set_text_color(*DARK)
        self.set_xy(bx + 12, by + 1.5)
        self.cell(bw - 14, 8, "START", align='C')

    def frame_gameplay(self, fx, fy, fw, fh):
        gy = self.ground(fx, fy, fw, fh)
        self.character(fx + 22, gy)
        self.hud_hearts(fx, fy, 3)
        self.hud_coins(fx, fw, fy, "0")
        self.set_font("Helvetica", '', 7)
        self.set_text_color(220, 220, 220)
        self.set_xy(fx, fy + 2.5)
        self.cell(fw, 5, "ROUND 1/3", align='C')

    def frame_jump(self, fx, fy, fw, fh):
        gy = fy + fh - 12
        g0, g1 = fx + fw * 0.38, fx + fw * 0.62
        self.ground(fx, fy, fw, fh, gap=(g0, g1))
        # dashed-ish arc via short segments
        self.set_draw_color(*RED)
        self.set_line_width(0.4)
        import math
        mid = (g0 + g1) / 2
        prev = None
        for i in range(0, 21):
            t = i / 20
            px = g0 + (g1 - g0) * t
            py = gy - math.sin(t * math.pi) * 22
            if prev and i % 2 == 0:
                self.line(prev[0], prev[1], px, py)
            prev = (px, py)
        self.character(mid, gy - 22)
        self.set_font("Helvetica", 'B', 9)
        self.set_text_color(*RED)
        self.set_xy(fx, fy + 4)
        self.cell(fw, 6, "JUMP!", align='C')

    def frame_robot(self, fx, fy, fw, fh):
        gy = self.ground(fx, fy, fw, fh)
        self.character(fx + fw * 0.34, gy)
        self.robot(fx + fw * 0.52, gy)
        # impact marks
        self.set_draw_color(*RED)
        self.set_line_width(0.6)
        ix = fx + fw * 0.43
        self.line(ix, gy - 16, ix + 4, gy - 19)
        self.line(ix, gy - 11, ix + 5, gy - 11)
        self.line(ix, gy - 6, ix + 4, gy - 3)
        self.hud_hearts(fx, fy, 2)  # one lost
        self.set_font("Helvetica", 'B', 6)
        self.set_text_color(*RED)
        self.set_xy(fx + fw * 0.45, fy + fh - 9)
        self.cell(30, 4, "-1", align='L')

    def frame_coins(self, fx, fy, fw, fh):
        gy = self.ground(fx, fy, fw, fh)
        self.character(fx + 18, gy)
        for i, (dx, dy) in enumerate([(0.42, 0.55), (0.58, 0.40), (0.74, 0.55)]):
            self.coin(fx + fw * dx, fy + fh * dy, 4)
        self.hud_coins(fx, fw, fy, "12")
        self.set_font("Helvetica", 'B', 6)
        self.set_text_color(*COIN)
        self.set_xy(fx + fw * 0.30, fy + fh * 0.4)
        self.cell(10, 4, "+1", align='L')

    def frame_results(self, fx, fy, fw, fh):
        px, py, pw, ph = fx + 8, fy + 5, fw - 16, fh - 10
        self.set_fill_color(22, 33, 62)
        self.set_draw_color(*RED)
        self.set_line_width(0.5)
        self.rect(px, py, pw, ph, 'DF')
        self.set_font("Helvetica", 'B', 8)
        self.set_text_color(*RED)
        self.set_xy(px, py + 4)
        self.cell(pw, 5, "ROUND COMPLETE", align='C')
        # coin + total
        self.coin(px + pw * 0.38, py + ph * 0.45, 5)
        self.set_font("Helvetica", 'B', 16)
        self.set_text_color(*COIN)
        self.set_xy(px + pw * 0.45, py + ph * 0.30)
        self.cell(pw * 0.4, 8, "34", align='L')
        # replay button
        bw, bh = 38, 9
        bx, by = px + (pw - bw) / 2, py + ph - 13
        self.set_fill_color(*RED)
        self.rect(bx, by, bw, bh, 'F')
        self.set_font("Helvetica", 'B', 8)
        self.set_text_color(*DARK)
        self.set_xy(bx, by + 1)
        self.cell(bw, 6, "REPLAY", align='C')


SCENES = [
    ("01", "شاشة البداية", "frame_start", [
        ("الحركة:", "شعار اللعبة يظهر وزر ابدأ ينبض في المنتصف، واللاعب يضغط للبدء"),
        ("المدة:", "حتى يضغط اللاعب"),
        ("الصوت:", "موسيقى افتتاحية مرحة + صوت نقرة"),
        ("النص:", "ROBO RUN - اضغط ابدأ للعب"),
        ("ملاحظات:", "خلفية داكنة والزر بارز بلون أحمر مع توهج"),
    ]),
    ("02", "انطلاق اللعبة", "frame_gameplay", [
        ("الحركة:", "الشخصية تظهر على الأرض وتبدأ بالجري، وتظهر واجهة اللعب"),
        ("المدة:", "مستمر طوال الجولة"),
        ("الصوت:", "موسيقى حماسية + صوت خطوات"),
        ("النص:", "الجولة ١ / ٣"),
        ("ملاحظات:", "يبدأ اللاعب بـ ٣ قلوب وعداد نقود = ٠"),
    ]),
    ("03", "القفز فوق العوائق", "frame_jump", [
        ("الحركة:", "بضغطة زر تقفز الشخصية في قوس فوق الفجوات والعوائق"),
        ("المدة:", "حوالي ١ ثانية لكل قفزة"),
        ("الصوت:", "صوت قفزة قصير"),
        ("النص:", "اقفز!"),
        ("ملاحظات:", "القفز يتجنب السقوط في الفجوة أو الاصطدام"),
    ]),
    ("04", "الاصطدام بالروبوت", "frame_robot", [
        ("الحركة:", "روبوت عدو يقترب، الاصطدام به يفقد قلباً مع وميض أحمر واهتزاز"),
        ("المدة:", "لحظي"),
        ("الصوت:", "صوت اصطدام/خطأ منخفض"),
        ("النص:", "احذر الروبوت! القلوب من ٣ إلى ٢"),
        ("ملاحظات:", "عند فقدان كل القلوب تنتهي الجولة"),
    ]),
    ("05", "جمع النقود", "frame_coins", [
        ("الحركة:", "عملات ذهبية تطفو في المسار، الشخصية تمر بها فتُجمع ويزداد العداد"),
        ("المدة:", "مستمر طوال الجولة"),
        ("الصوت:", "صوت رنين عملة عند كل جمع"),
        ("النص:", "النقود: ١٢"),
        ("ملاحظات:", "الهدف جمع أكبر عدد ممكن من النقود"),
    ]),
    ("06", "النتيجة وإعادة اللعب", "frame_results", [
        ("الحركة:", "بعد ٣ جولات تظهر لوحة النتيجة بإجمالي النقود مع زر إعادة"),
        ("المدة:", "حتى يضغط اللاعب"),
        ("الصوت:", "موسيقى نهاية + جلجلة عدّ النقاط"),
        ("النص:", "جمعت ٣٤ نقطة - إعادة؟"),
        ("ملاحظات:", "الضغط على إعادة يعيد اللعبة وتتكرر الدورة"),
    ]),
]


def main():
    pdf = StoryboardPDF()
    positions = [(160, 35), (15, 35)]  # right then left (RTL reading order)
    total_pages = (len(SCENES) + 1) // 2

    for i, (num, title, frame_name, details) in enumerate(SCENES):
        if i % 2 == 0:
            pdf.add_page()
            pdf.draw_bg()
            pdf.draw_header()
        x, y = positions[i % 2]
        pdf.draw_scene(x, y, num, title, getattr(pdf, frame_name), details)
        if i % 2 == 1 or i == len(SCENES) - 1:
            pdf.draw_footer(pdf.page_no(), total_pages)

    out_path = os.path.join(os.path.dirname(os.path.abspath(__file__)), "robo_run_storyboard.pdf")
    pdf.output(out_path)
    print(f"PDF generated: {out_path}")


if __name__ == "__main__":
    main()
