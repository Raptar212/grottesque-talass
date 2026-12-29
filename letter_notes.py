"""Пометки на полях письма (песня 04): попытки расшифровать его тремя шифрами.

Символы настоящие: «Pigpen», азбука Морзе и рисованный шифр, каждое слово можно прочесть по таблице.
Слова НАВОДНЕНИЕ здесь нет намеренно: это спойлер до главы «Властитель Концерна».
"""
import math
import random

MORSE = dict(zip("АБВГДЕЖЗИЙКЛМНОПРСТУФХЦЧШЩЪЫЬЭЮЯ",
    ".- -... .-- --. -.. . ...- --.. .. .--- -.- .-.. -- -. --- .--. .-. ... - ..- ..-. .... -.-. ---. ---- --.- .--.-. -.-- -..- ..-.. ..-- .-.-".split()))

SQ, RING, TRI = "M2 2H18V18H2Z", "M10 2a8 8 0 1 0 .1 0Z", "M10 4L16 15H4Z"
SIGNS = {  # рисованный шифр, клетка 20×20; только нужные буквы
    "А": SQ, "Д": "M2 3H18L10 18Z", "Й": SQ + "M2 2Q10 12 18 2M2 18Q10 8 18 18", "Н": RING + "M10 2V18", "О": RING + "M2 10H18",
    "Р": RING + TRI, "Т": "M3 3L17 18M3 18L12 8a3.5 3.5 0 1 1 3 3L8 12a3.5 3.5 0 1 0 1 3",
    "У": "M2 3H18M10 3L3 18M10 3L17 18", "Ы": SQ + "M10 2V18", "Ю": "M3 2Q8 8 13 9a5 5 0 1 1 -6 0Q12 8 17 2",
}


def pigpen(ch):
    """Контур буквы шифра «Pigpen» в клетке 20×20 (решётки 3×3: пустая, с точкой, с чертой; затем два креста)."""
    i = "АБВГДЕЁЖЗИЙКЛМНОПРСТУФХЦЧШЩ".find(ch)
    if i < 0:
        k = "ЪЫЬЭЮЯ".index(ch)
        return ("M5 2L15 10L5 18", "M2 5L10 15L18 5", "M15 2L5 10L15 18")[k % 3] + ("M10 8.8a1.2 1.2 0 1 0 .1 0Z" if k > 2 else "")
    grid, r, c = i // 9, i % 9 // 3, i % 3
    return (("M2 2V18" if c else "") + ("M18 2V18" if c < 2 else "") + ("M2 2H18" if r else "") + ("M2 18H18" if r < 2 else "")
            + ("", "M10 8.8a1.2 1.2 0 1 0 .1 0Z", "M10 7V13" if r == 1 else "M7 10H13")[grid])


class Margin:
    """Одно поле письма: рисует в координатах 160×500."""

    def __init__(self, seed):
        self.rnd, self.out = random.Random(seed), []

    def glyph(self, d, x, y, size=20):
        a = self.rnd.uniform(-5, 5)
        self.out.append(f'<path d="{d}" transform="translate({x} {y + self.rnd.uniform(-1.5, 1.5):.1f}) rotate({a:.1f} 10 10) scale({size / 20:.2f})"/>')

    def word(self, table, text, x, y, step=25, size=20):
        for i, ch in enumerate(text):
            self.glyph(table(ch), x + i * step, y, size)

    def text(self, s, x, y, size=22, cls="", rot=None):
        rot = self.rnd.uniform(-4, 4) if rot is None else rot
        self.out.append(f'<text x="{x}" y="{y}" font-size="{size}" class="{cls}" transform="rotate({rot:.1f} {x} {y})">{s}</text>')

    def under(self, s, x, y, step=25):
        """Догадка: буква под каждым символом."""
        for i, ch in enumerate(s):
            self.text(ch, x + 4 + i * step, y, 21)

    def strike(self, x, y, w, times=2):
        for _ in range(times):
            a, b, c = (self.rnd.uniform(-4, 4) for _ in range(3))
            self.out.append(f'<path class="cut" d="M{x} {y + a:.1f}Q{x + w / 2} {y + b:.1f} {x + w} {y + c:.1f}"/>')

    def morse(self, text, x, y):
        for ch in text:
            x0 = x
            for s in MORSE[ch]:
                w = 9 if s == "-" else .1
                self.out.append(f'<path class="mz" d="M{x} {y + self.rnd.uniform(-1, 1):.1f}h{w}"/>'); x += w + 6
            self.text(ch.lower(), (x0 + x) / 2 - 7, y + 19, 21)
            x += 9

    def blot(self, x, y, r):
        """Клякса с брызгами."""
        n = 14
        p = [(x + math.cos(t) * q, y + math.sin(t) * q) for t, q in ((i * math.tau / n, r * self.rnd.uniform(.78, 1.18)) for i in range(n))]
        mid = [((a[0] + b[0]) / 2, (a[1] + b[1]) / 2) for a, b in zip(p, p[1:] + p[:1])]
        d = f"M{mid[-1][0]:.1f} {mid[-1][1]:.1f}" + "".join(f"Q{a[0]:.1f} {a[1]:.1f} {m[0]:.1f} {m[1]:.1f}" for a, m in zip(p, mid))
        self.out.append(f'<path class="ink" d="{d}Z"/>')
        for _ in range(7):
            t, q = self.rnd.uniform(0, math.tau), r * self.rnd.uniform(1.4, 2.6)
            self.out.append(f'<circle class="ink" cx="{x + math.cos(t) * q:.1f}" cy="{y + math.sin(t) * q:.1f}" r="{r * self.rnd.uniform(.05, .17):.1f}"/>')

    def svg(self):
        return f'<svg class="notes" viewBox="0 0 160 500" aria-hidden="true">{"".join(self.out)}</svg>'


def left():
    m, pig = Margin(4), pigpen
    m.word(pig, "НАЙТИ", 6, 6); m.under("найди", 6, 46); m.strike(80, 41, 14)
    m.text("найти!", 60, 72, 26); m.out.append('<path class="cut" d="M58 78Q90 74 122 77"/>')
    for i, ch in enumerate("АЙТ"):  # кусочек ключа
        m.glyph(pig(ch), 4 + i * 52, 92, 15); m.text(f"= {ch.lower()}", 22 + i * 52, 106, 18)
    m.morse("КОМ", 6, 136); m.morse("ПАС", 6, 176)
    m.text("компас", 40, 222, 26); m.out.append('<path class="cut" d="M34 214C36 194 112 192 114 213C115 234 40 236 33 212"/>')
    m.word(pig, "ТВОРЕЦ", 4, 250); m.under("тварец", 4, 290); m.strike(56, 285, 14); m.text("о", 60, 277, 17)
    m.text("царь?", 14, 316, 22); m.strike(12, 311, 42, 3); m.text("творец", 74, 318, 25)
    m.blot(112, 354, 20); m.blot(150, 226, 5)
    m.word(pig, "СЛОВАМ", 4, 392); m.under("славам", 4, 432); m.strike(4, 427, 146, 1)
    m.text("словам", 30, 458, 25); m.text("не верить…", 54, 484, 21)
    return m.svg()


def right():
    m, sign = Margin(11), SIGNS.__getitem__
    m.word(sign, "ДАРУЮ", 12, 6); m.under("дар?ю", 12, 46)
    m.text("дарю", 14, 72, 22); m.strike(12, 67, 40, 3); m.text("дарую", 74, 74, 26)
    for i, ch in enumerate("АОН"):
        m.glyph(sign(ch), 4 + i * 52, 92, 15); m.text(f"= {ch.lower()}", 22 + i * 52, 106, 18)
    m.word(sign, "ТАЙНЫ", 12, 124); m.under("тайны", 12, 164)
    m.text("стены", 16, 190, 22); m.strike(14, 185, 44, 3); m.text("тайны!", 78, 192, 25)
    m.blot(28, 230, 14); m.blot(146, 380, 5)
    m.morse("ХР", 62, 220); m.morse("АМ", 62, 260); m.text("храм", 8, 280, 25)
    m.word(sign, "ТРОН", 20, 304); m.under("тр?н", 20, 344)
    m.text("трап", 20, 370, 22); m.strike(18, 365, 36, 3); m.text("трон", 82, 372, 26)
    # не разгадано: подсказка для внимательных
    m.word(pigpen, "СМОТРИ", 4, 394, 23, 18); m.word(pigpen, "НАЧАЛО", 4, 420, 23, 18); m.word(pigpen, "СТРОК", 4, 446, 23, 18)
    m.text("???", 124, 464, 28); m.text("в чём ключ?", 30, 490, 22)
    return m.svg()


if __name__ == "__main__":  # проверка: все символы шифра различны, слова не выдают разгадку
    abc = "АБВГДЕЁЖЗИЙКЛМНОПРСТУФХЦЧШЩЪЫЬЭЮЯ"
    assert len({pigpen(c) for c in abc}) == 33 and len(MORSE) == 32 == len(set(MORSE.values()))
    assert pigpen("А") == "M18 2V18M2 18H18" and len(set(SIGNS.values())) == len(SIGNS)
    assert left() == left() and "наводнение" not in (left() + right()).lower()
    print("ok")
