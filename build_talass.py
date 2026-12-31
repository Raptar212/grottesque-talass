"""Собирает index.html из notes/ (00 - История Таласса.md + заметки песен) и картин из images/.
Запуск из любой папки: python build_talass.py

Картины: файл, имя которого начинается с номера песни ("05.jpg", "05-2.png", "05 Сердце во льдах.webp"),
встаёт под видео этой песни; текст после номера — подпись. Остальные картины — в «Галерею» под «Голосами саги».
Ролики: videos/"20 Подпись.mp4" + обложка "20 Подпись.jpg" встают под видео песни 20.
Фанатские песни: notes/fan/"NN - Название.md" — карточки в листаемом разделе после саги.
Новогодний раздел перед «Ссылками»: песня — notes/new-year/, видео по годам — список RECURSIONS.
"""
import html, re
from pathlib import Path
from urllib.parse import quote
from PIL import Image

import letter_notes

ROOT = Path(__file__).resolve().parent
DIR, IMG = ROOT / "notes", ROOT / "images"
PICS = sorted((p for p in IMG.glob("*") if p.suffix.lower() in {".jpg", ".jpeg", ".png", ".webp", ".gif", ".avif"}),
              key=lambda p: p.stem)
pics_used = set()
# Порядок карт в «Галерее»: Демиурги, Сердце и Капитан, затем люди. Кого нет в списке — в конец по алфавиту
GALLERY = ["Природное", "Технологическое", "Стальное Сердце", "Капитан", "Властитель", "Трейт", "Виктор", "Антей"]
NO_MAXRES = {"XD_CEAqfbqY"}  # у этих видео нет обложки 1280px, берём 640px
# Оттенок акта: заменяет латунь в заголовках, ссылках и рамках. Остальные разделы — латунные
TINTS = {"Акт I.": "#7fbcd2", "Акт II.": "#e5814f", "Акт III.": "#b0a0ea", "Эпилог": "#74c2a5"}


def tint(head):
    c = next((c for k, c in TINTS.items() if head.startswith(k)), None)
    return f' style="--brass:{c}"' if c else ""


def pics(num=None):
    """Картины песни num (по префиксу имени) или, без num, все ещё не использованные."""
    sel = [p for p in PICS if p not in pics_used and (num is None or re.match(rf"{num}(\D|$)", p.stem))]
    pics_used.update(sel)
    if num is None:
        sel.sort(key=lambda p: next((i for i, n in enumerate(GALLERY) if n in p.stem), len(GALLERY)))
    out = []
    for p in sel:
        cap = html.escape(re.sub(r"^\d\d[-_ ]*\d*[-_ ]*", "", p.stem) if num else p.stem)
        src = "images/" + quote(p.name)
        w, h = Image.open(p).size
        # Плитки одной высоты в ряд: ширина плитки пропорциональна соотношению сторон картины (--r)
        out.append(f'<figure style="--r:{w / h:.3f}"><a class="pic" href="{src}" target="_blank" data-cap="{cap}">'
                   f'<img src="{src}" alt="{cap}" width="{w}" height="{h}" loading="lazy" decoding="async"></a>'
                   + (f"<figcaption>{cap}</figcaption>" if cap else "") + "</figure>")
    return f'<div class="pics">{"".join(out)}</div>' if out else ""
COLORS = {"🟣": "#b794f6", "🔴": "#f05252", "🔵": "#5b9cf5", "🟤": "#c08a4a", "⚫": "#9aa0a6",
          "🟠": "#f59e42", "🟢": "#4ade80", "🟡": "#facc15", "⚪": "#e8e0d4"}
LABEL = re.compile(r"^(Куплет|Припев|Предприпев|Проигрыш|Постхорус|Брейк|Финал|Вокализ|Пауза)[^:]*:\s*$")
SPEAKER = re.compile(r"^==([^\w\s]+)\s*(.+?):?==\s*$")
WIKI = re.compile(r"\[\[([^\]|\\]+)(?:\\?\|([^\]]+))?\]\]")


def inline(s):
    s = html.escape(s, quote=False)
    s = re.sub(r"\*\*(.+?)\*\*", r"<b>\1</b>", s)
    s = re.sub(r"\[([^\]]+)\]\((https?://[^)\s]+)\)", r'<a href="\2" target="_blank" rel="noopener">\1</a>', s)
    return WIKI.sub(lambda m: f'<a href="#s{m[1][:2]}">{m[2] or m[1][5:]}</a>', s)


def md_block(lines):
    """Мини-markdown: абзацы, списки '- ', цитаты '> '."""
    out, para, items = [], [], []
    def flush():
        if para: out.append(f"<p>{inline(' '.join(para))}</p>"); para.clear()
        if items: out.append("<ul>" + "".join(f"<li>{inline(i)}</li>" for i in items) + "</ul>"); items.clear()
    for l in lines:
        l = l.rstrip()
        if l.startswith("- "):
            if para: flush()
            items.append(l[2:])
        elif l.startswith("> "): flush(); out.append(f"<blockquote>{inline(l[2:])}</blockquote>")
        elif not l.strip() or l.strip() == "---": flush()
        else:
            if items: flush()
            para.append(l)
    flush()
    return "\n".join(out)


def videos(num):
    """Свои ролики песни num: videos/NN Подпись.mp4, обложка — .jpg с тем же именем."""
    out = []
    for p in sorted((ROOT / "videos").glob(f"{num}[ -]*.mp4")):
        cap, poster = html.escape(p.stem[2:].strip(" -")), p.with_suffix(".jpg")
        w, h = Image.open(poster).size
        out.append(f'<figure class="clip"><video controls playsinline preload="none" width="{w}" height="{h}" aria-label="{cap}" '
                   f'poster="videos/{quote(poster.name)}" src="videos/{quote(p.name)}"></video><figcaption>{cap}</figcaption></figure>')
    return "".join(out)


STORIES = {  # прозаические рассказы: номер песни -> [(название, id видео)], встают перед песней
    "04": [("Первая история", "j8vpYgVakkw")],
    "05": [("Вторая история", "2UPkVz14DQE")],
    "06": [("Третья история", "xZtHya5HlIE"), ("На поиски (Часть первая)", "E4cvQS13_BQ")],
    "07": [("Кораблекрушение (Часть вторая)", "qGDDx9_7JGo")],
    "10": [("Техническая революция (Часть третья)", "5VVGbDmgpgY")],
    "22": [("Так началась война (Часть четвёртая)", "yw0WGEDHikU")],
}
STORIES_AFTER = {"01": [("Предисловие", "4-1CnEdvlS0")]}  # то же, но после песни


def cover(vid, title, size="maxresdefault"):
    """Обложка видео YouTube; клик меняет её на плеер (см. скрипт страницы)."""
    return (f'<a class="yt" href="https://www.youtube.com/watch?v={vid}" target="_blank" rel="noopener" data-id="{vid}" aria-label="Воспроизвести «{title}»">'
            f'<img src="https://i.ytimg.com/vi/{vid}/{size}.jpg" alt="" loading="lazy" decoding="async"><span>▶</span></a>')


def stories(items):
    return "".join(f'<div class="story">{cover(vid, html.escape(t), "hqdefault")}<div class="sth"><span class="tag">Рассказ</span><b>{html.escape(t)}</b>'
                   f'<a href="https://www.youtube.com/watch?v={vid}" target="_blank" rel="noopener">YouTube ↗</a></div></div>' for t, vid in items)


def song_title(num):
    return next(DIR.glob(f"{num} - *.md")).stem[5:]


def lyrics(body):
    """Строки заметки после «Текст:» -> html куплетов и реплик ("" если текста нет)."""
    cut = next((i for i, l in enumerate(body) if re.match(r"^(####\s*)?Текст:\s*$", l)), len(body))
    lyr, stanza, letter, color = [], [], [], COLORS["⚪"]
    def end_stanza():
        if stanza and letter:  # куплет-письмо: на мятом листе
            lyr.append(f'<div class="letter"><div class="lt"><b>{letter.pop()}</b>' + "<br>".join(stanza) + f"</div>{letter_notes.left()}{letter_notes.right()}</div>"); stanza.clear()
        if stanza: lyr.append(f'<div class="st" style="--c:{color}">' + "<br>".join(stanza) + "</div>"); stanza.clear()
    for l in body[cut + 1:]:
        l = l.strip()
        if m := SPEAKER.match(l):
            end_stanza(); color = COLORS.get(m[1], COLORS["⚪"])
            lyr.append(f'<div class="who" style="--c:{color}">{html.escape(m[1] + " " + m[2])}</div>')
        elif l.startswith("Последнее письмо"): end_stanza(); letter.append(html.escape(l.rstrip(":")))
        elif LABEL.match(l): end_stanza(); lyr.append(f'<div class="lbl">{html.escape(l.rstrip(":"))}</div>')
        elif not l: end_stanza()
        elif len(l) > 120: end_stanza(); lyr.append(f'<p class="spoken">{html.escape(l)}</p>')
        else: stanza.append(html.escape(l))
    end_stanza()
    return "".join(lyr)


def song(num, hl="h4"):
    """hl — уровень заголовка песни: h4 внутри главы с h3, h3 в главе без своего заголовка."""
    f = next(DIR.glob(f"{num} - *.md"))
    title = f.stem[5:]
    lines = f.read_text(encoding="utf-8").splitlines()
    vid, *orig = re.findall(r"v=([\w-]{11})", lines[0])  # первая ссылка — в плеер, вторая (если есть) — «Оригинал»
    lyr = lyrics(lines[1:])
    text = (f'<details><summary>Текст песни</summary><div class="lyr">{lyr}</div>'
              f'<button class="fold" type="button">Свернуть текст ↑</button></details>'
              if lyr else '<p class="none">Текста песни в заметке нет.</p>')
    url = f"https://www.youtube.com/watch?v={vid}"
    t = html.escape(title)
    orig = "".join(f'<a href="https://www.youtube.com/watch?v={o}" target="_blank" rel="noopener">Оригинал ↗</a>' for o in orig)
    return stories(STORIES.get(num, [])) + f'''<div class="song" id="s{num}">
<div class="sh"><span class="n">{num}</span><{hl} class="t">{t}</{hl}><a href="{url}" target="_blank" rel="noopener">YouTube ↗</a>{orig}</div>
{cover(vid, t, "sddefault" if vid in NO_MAXRES else "maxresdefault")}
{videos(num)}{pics(num)}{text}</div>''' + stories(STORIES_AFTER.get(num, []))


src = (DIR / "00 - История Таласса.md").read_text(encoding="utf-8")
parts = re.split(r"^## ", src, flags=re.M)
# В Obsidian названия глав — ссылки на заметки песен; на сайте песни стоят карточками прямо в главе
intro = md_block(parts[0].splitlines()[1:]).replace(" Названия глав — ссылки на записи песен.", "")
sections, used, toc = [], set(), []  # toc: [(id акта, название, [(id главы, номер песни, название)])]


def chapter(title, body_html, nums):
    """Глава: заголовок (если есть), текст, картины и песни. Попадает в оглавление акта."""
    cid = f"c{sum(len(t[2]) for t in toc)}"
    toc[-1][2].append((cid, nums[0] if nums else "", title or song_title(nums[0])))
    h3 = f"<h3>{html.escape(title)}</h3>" if title else ""
    songs = "".join(song(n, "h4" if title else "h3") for n in nums)
    return f'<div class="ch" id="{cid}">{h3}<div class="nar">{body_html}</div>{songs}</div>'


for p in parts[1:]:
    head, *rest = p.splitlines()
    if head.startswith(("Что исправлено", "Цветовые")):
        continue
    aid = f"a{len(toc)}"; toc.append((aid, head, []))
    chunks = re.split(r"^### ", "\n".join(rest), flags=re.M)
    out = []
    if head.startswith("Вне основной"):
        out.append(md_block([l for l in chunks[0].splitlines() if not l.startswith("- ")]))
        for l in chunks[0].splitlines():
            if l.startswith("- ") and (m := WIKI.search(l)):
                num = m[1][:2]; used.add(num)
                out.append(chapter(m[2], md_block([l.split("—", 1)[1].strip()]), [num]))
    else:
        for i, c in enumerate(chunks):
            ls = c.splitlines()
            title, body = (None, ls) if i == 0 else (ls[0], ls[1:])
            nums = [m[1][:2] for l in body[:3] if l.startswith("[[") for m in WIKI.finditer(l)]
            body = [l for l in body if not l.startswith("[[")]
            if not nums and not "".join(body).strip(): continue
            used.update(nums)
            if title or nums:
                out.append(chapter(title, md_block(body), nums))
            else:
                out.append(md_block(body))  # вступление акта без песен — не глава
    sections.append(f'<section class="act" id="{aid}"{tint(head)}><h2>{html.escape(head)}</h2>{"".join(out)}</section>')

all_nums = {f.name[:2] for f in DIR.glob("[0-9][0-9] - *.md")} - {"00"}
assert used == all_nums, f"песни без главы: {sorted(all_nums - used)}"

if gallery := pics():  # картины без номера — сразу под «Голосами саги», перед первым актом
    sections.insert(0, f'<section class="act" id="gallery"><h2>Галерея</h2>{gallery}</section>')
    toc.insert(0, ("gallery", "Галерея", []))

slides = []
for f in sorted((DIR / "fan").glob("[0-9][0-9] - *.md")):
    about, *body = f.read_text(encoding="utf-8").splitlines()  # первая строка — пояснение, может быть пустой
    slides.append(f'<article class="song slide"><h3>{html.escape(f.stem[5:])}</h3>'
                  + (f'<p class="about">{inline(about)}</p>' if about.strip() else "") + f'<div class="lyr">{lyrics(body)}</div></article>')
if slides:
    sections.append(f'''<section class="act fan" id="a{len(toc)}"><h2>Фанатские перепевы</h2><p>Песни по вселенной саги, написанные фанатами.</p>
<div class="fnav"><button type="button" aria-label="Предыдущая песня">‹</button><span aria-live="polite">1 / {len(slides)}</span><button type="button" aria-label="Следующая песня">›</button></div>
<div class="track" tabindex="0" role="region" aria-label="Фанатские песни, листаются вбок">{"".join(slides)}</div></section>''')
    toc.append((f"a{len(toc)}", "Фанатские перепевы", []))

# Новый год: песня и ежегодные видео, от старых к новым. Следующий год — строка в конец списка
RECURSIONS = [(2023, "ep4jCS2vdII"), (2024, "qmmUIhbRJ6g"), (2025, "1ffpAmAFUUo"), (2026, "PRerSJ42yhw"), (2027, "JhpYFLAhyQY")]
ny = next((DIR / "new-year").glob("*.md"))
ny_lines, ny_title = ny.read_text(encoding="utf-8").splitlines(), html.escape(ny.stem)
ny_vid = re.search(r"v=([\w-]{11})", ny_lines[0])[1]
tiles = "".join(f'<div class="rec">{cover(v, f"Новогодняя рекурсия #{i}, {y}")}<a href="https://www.youtube.com/watch?v={v}" target="_blank" rel="noopener">{y} · Рекурсия #{i} ↗</a></div>'
                for i, (y, v) in enumerate(RECURSIONS, 1))
sections.append(f'''<section class="act" id="a{len(toc)}"><h2>{ny_title}</h2><p>Новогоднее поздравление группы. К сюжету саги песня не относится.</p>
<div class="song"><div class="sh"><h3 class="t">Песня</h3><a href="https://www.youtube.com/watch?v={ny_vid}" target="_blank" rel="noopener">YouTube ↗</a></div>
{cover(ny_vid, ny_title)}<details><summary>Текст песни</summary><div class="lyr">{lyrics(ny_lines[1:])}</div>
<button class="fold" type="button">Свернуть текст ↑</button></details></div>
<h3>Новогодняя рекурсия</h3><p>Каждый год группа смотрит на то, как она смотрит новогоднее поздравление.</p><div class="recs">{tiles}</div></section>''')
toc.append((f"a{len(toc)}", ny_title, []))

LINKS = [  # (название, адрес) — блок «Ссылки» в конце страницы
    ("Плейлист саги на YouTube", "https://www.youtube.com/watch?v=QHpOfRYAWlM&list=PLZDij8LsVmKh4p9rK9o4f7qxWw3FL9GYT"),
    ("GroTTesque на YouTube", "https://www.youtube.com/@GroTTesque"),
    ("GroTTesque (VK)", "https://vk.com/industrialsteamoff"),
    ("Telegram GroTTesque", "https://t.me/GroTTesque_official"),
    ("GroTTesque Wiki-энциклопедия", "https://arhiv-talassa.fandom.com/ru/wiki/Архив_Таласса_Вики"),
    ("Яндекс Музыка", "https://music.yandex.ru/artist/4588682"),
    ("Boosty", "https://boosty.to/grottesque"),
    ("Donationalerts", "https://donationalerts.com/r/grottesque"),
    ("GroTTesque (Instagram)", "https://instagram.com/grottesque_band"),
]
items = "".join(f'<li><a href="{html.escape(u)}" target="_blank" rel="noopener"><b>{t}</b><span>{html.escape(re.sub(r"^https://(www\.)?", "", u).split("&")[0])}</span></a></li>' for t, u in LINKS)
sections.append(f'<section class="act" id="a{len(toc)}"><h2>Ссылки</h2><p>Слушайте и поддерживайте оригинал:</p><ul class="links">{items}</ul></section>')
toc.append((f"a{len(toc)}", "Ссылки", []))

cast = re.findall(r"^\| (\S+) \| \*\*(.+?)\*\* \| (.+?) \|", src, flags=re.M)
legend = "".join(f'<li><span class="dot" style="--c:{COLORS.get(e, "#fff")}"></span><b>{html.escape(n)}</b> — {html.escape(d)}</li>' for e, n, d in cast)
nav = "".join(
    f'<div class="grp"{tint(head)}><a class="gh" href="#{aid}">{html.escape(head)}</a>'
    + "".join(f'<a class="it" href="#{cid}"><span class="num">{num}</span>{html.escape(t)}</a>' for cid, num, t in items)
    + "</div>" for aid, head, items in toc)
SITE = "https://raptar212.github.io/grottesque-talass/"
DESC = ("Пересказ концептуальной саги группы GroTTesque по главам: история Таласса, "
        "Концерна и Антарсии — с песнями, текстами и артами.")
og_img = SITE + "images/" + quote(PICS[0].name) if PICS else ""

hero = Image.open(ROOT / "hero.webp")  # эмблема группы на первом экране

page = f'''<!DOCTYPE html>
<html lang="ru"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>GroTTesque — История Таласса</title>
<meta name="description" content="{DESC}">
<meta property="og:type" content="website"><meta property="og:url" content="{SITE}">
<meta property="og:title" content="GroTTesque — История Таласса"><meta property="og:description" content="{DESC}">
<meta property="og:image" content="{og_img}"><meta name="twitter:card" content="summary_large_image">
<link rel="icon" href="data:image/svg+xml,<svg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 100 100'><text y='.9em' font-size='90'>⚙️</text></svg>">
<link rel="preload" as="image" href="hero.webp">
<style>
@font-face{{font-family:Disp;src:url(fonts/display-cyrillic.woff2) format("woff2");font-display:swap;unicode-range:U+0301,U+0400-045F,U+0490-0491,U+04B0-04B1,U+2116}}
@font-face{{font-family:Disp;src:url(fonts/display-latin.woff2) format("woff2");font-display:swap;unicode-range:U+0000-00FF,U+2000-206F}}
@font-face{{font-family:Hand;src:url(fonts/hand.woff2) format("woff2");font-display:swap}}
@font-face{{font-family:Logo;src:url(fonts/logo-latin.woff2) format("woff2");font-display:swap}}
:root{{--disp:Disp,Georgia,serif;--bg:#14110f;--card:#1e1a16;--ink:#e8e0d4;--mute:#9b8f80;--brass:#c9a227;--line:#3a3128}}
*{{box-sizing:border-box}}
html{{scroll-padding-top:20px}}
@media (prefers-reduced-motion:no-preference){{html{{scroll-behavior:smooth}}}}
body{{margin:0;background:var(--bg);color:var(--ink);font:17px/1.65 Georgia,"Times New Roman",serif}}
body:has(dialog[open]){{overflow:hidden}}
a{{color:var(--brass)}}
:focus-visible{{outline:2px solid var(--brass);outline-offset:2px}}
.skip{{position:absolute;left:-999px;top:8px;z-index:9;background:var(--brass);color:var(--bg);padding:8px 12px;border-radius:6px}} .skip:focus{{left:8px}}

/* Каркас: оглавление слева, текст по центру */
.wrap{{display:grid;grid-template-columns:270px minmax(0,780px);justify-content:center;gap:48px}}
main{{min-width:0;padding:24px 0 80px}}
#toc{{position:sticky;top:0;height:100vh;overflow-y:auto;padding:24px 10px 40px 14px;border-right:1px solid var(--line);font:14px/1.4 system-ui,sans-serif;scrollbar-width:thin;scrollbar-color:var(--line) transparent}}
.home{{display:block;margin:0 0 18px 10px;color:var(--brass);font:24px Logo,Georgia,serif;letter-spacing:.03em;text-decoration:none}}
.grp{{margin-bottom:14px}}
.gh{{display:block;padding:5px 10px;border-radius:6px;color:var(--ink);font-weight:600;font-size:13px;text-decoration:none}}
.it{{display:flex;gap:10px;padding:6px 10px;border-radius:6px;color:var(--mute);text-decoration:none}}
.num{{min-width:1.5em;color:var(--brass);opacity:.75;font-variant-numeric:tabular-nums}}
.gh:hover,.it:hover{{color:var(--ink);background:#ffffff0a}}
#toc a[aria-current]{{color:var(--ink);background:var(--card);box-shadow:inset 2px 0 var(--brass)}}
.bar,.scrim{{display:none}}
@media (max-width:1000px){{
  html{{scroll-padding-top:72px}}
  .wrap{{display:block}}
  main{{max-width:780px;margin:auto;padding:16px 18px 80px}}
  .bar{{display:flex;align-items:center;gap:12px;position:sticky;top:0;z-index:3;padding:8px 12px;background:#14110fee;backdrop-filter:blur(6px);border-bottom:1px solid var(--line);font:14px system-ui,sans-serif}}
  .menu{{flex:none;min-height:44px;padding:6px 14px;border:1px solid var(--line);border-radius:6px;background:var(--card);color:var(--brass);font:inherit;cursor:pointer}}
  .cur{{overflow:hidden;white-space:nowrap;text-overflow:ellipsis;color:var(--mute)}}
  #toc{{position:fixed;inset:0 auto 0 0;z-index:5;width:min(85vw,320px);height:auto;background:var(--bg);transform:translateX(-100%);visibility:hidden;transition:transform .2s,visibility 0s .2s}}
  body.open #toc{{transform:none;visibility:visible;transition:transform .2s}}
  body.open .scrim{{display:block;position:fixed;inset:0;z-index:4;background:#000a}}
  body.open{{overflow:hidden}}
}}
.up{{position:fixed;right:18px;bottom:18px;z-index:2;display:grid;place-items:center;width:44px;height:44px;border-radius:50%;background:var(--card);border:1px solid var(--line);font:20px system-ui;text-decoration:none;opacity:0;pointer-events:none;transition:opacity .2s}}
.up.show{{opacity:1;pointer-events:auto}}
/* Шестерня вместо полосы прокрутки: класс geared ставит скрипт, без него остаётся обычная полоса */
.gear{{display:none}}
.geared{{scrollbar-width:none}} .geared::-webkit-scrollbar{{display:none}}
.geared .gear{{display:block;position:fixed;right:12px;top:8px;z-index:2;width:56px;height:56px;border-radius:50%;background:#14110fd9;cursor:grab;touch-action:none;user-select:none}}
.gear img{{display:block;width:100%;height:100%;pointer-events:none}}
.geared .gear:hover,.geared .gear.drag{{background:#3a2d12}} .geared .gear.drag{{cursor:grabbing}}
@media (min-width:1001px) and (max-width:1260px){{.geared .wrap{{padding-right:76px}}}}
@media (max-width:1000px){{
  .geared .gear{{right:6px;top:69px;width:48px;height:48px;opacity:0;pointer-events:none;transition:opacity .3s}}
  .geared .gear.on,.geared .gear.drag{{opacity:1;pointer-events:auto}}
}}

/* Текст */
h1,h2,h3,h4{{font-family:var(--disp);font-weight:400;line-height:1.2;text-wrap:balance}}
.hero{{display:flex;flex-direction:column;align-items:center;justify-content:center;min-height:min(86vh,820px);padding:32px 18px 40px;text-align:center;background:radial-gradient(ellipse 60% 60% at 50% 42%,#4a351a 0,transparent 100%);border-bottom:1px solid var(--line)}}
h1{{margin:0;line-height:0}}
.hero img{{width:auto;height:auto;max-width:min(100%,640px);max-height:58vh;mix-blend-mode:screen}}
.sub{{font-size:clamp(1.05rem,2vw,1.35rem);margin:1.2em 0}}
.go{{display:inline-flex;align-items:center;min-height:48px;padding:0 22px;border-radius:6px;background:var(--brass);color:var(--bg);font:600 16px system-ui,sans-serif;text-decoration:none}}
.go:hover{{background:var(--ink)}}
.act{{--line:color-mix(in srgb,var(--brass) 24%,#2a241e)}}
h2{{font-size:clamp(1.9rem,4vw,2.6rem);color:var(--brass);border-bottom:1px solid var(--line);padding-bottom:.3em;margin-top:2.2em}}
h2.small{{color:var(--ink);border:0;font-size:1.3em;margin-top:1.5em}}
h3{{font-size:1.5em;margin:1.6em 0 .4em}}
blockquote{{margin:1em 0;padding:.2em 1em;border-left:3px solid var(--brass);color:var(--mute);font-style:italic}}
.cast{{list-style:none;padding:0;margin:0;font:14px/1.5 system-ui,sans-serif;columns:2 300px}}
.cast li{{break-inside:avoid;margin:0 0 .5em}}
.dot{{display:inline-block;width:.8em;height:.8em;border-radius:50%;background:var(--c);margin-right:.4em}}

/* Песня */
.song{{background:var(--card);border:1px solid var(--line);border-radius:10px;padding:14px;margin:1.2em 0 2em;font-family:system-ui,sans-serif}}
.sh{{display:flex;flex-wrap:wrap;align-items:center;gap:4px 10px}} .sh .t{{margin:0;flex:1 1 9em;font-size:1.35em}} .sh a{{white-space:nowrap}}
.n{{color:var(--bg);background:var(--brass);border-radius:4px;padding:0 6px;font-size:.8em}}
.yt{{position:relative;display:grid;place-items:center;width:100%;aspect-ratio:16/9;margin:12px 0;border-radius:6px;overflow:hidden;background:#000;text-decoration:none}}
.yt img{{position:absolute;inset:0;width:100%;height:100%;object-fit:cover}}
.yt span{{position:relative;display:grid;place-items:center;width:68px;height:48px;border-radius:12px;background:#000b;color:#fff;font-size:22px;transition:background .2s}}
.yt:hover span,.yt:focus-visible span{{background:var(--brass);color:var(--bg)}}
iframe{{width:100%;aspect-ratio:16/9;border:0;border-radius:6px;margin:12px 0}}
.clip{{margin:12px 0}} .clip video{{display:block;width:100%;height:auto;max-height:80vh;border-radius:6px;background:#000}}
summary{{cursor:pointer;color:var(--brass);padding:6px 0}}
.lyr{{font:15px/1.55 Georgia,serif;padding-top:8px}}
.who{{color:var(--c);font:600 13px system-ui,sans-serif;margin-top:1em}}
.st{{border-left:3px solid var(--c);padding-left:10px;margin:.4em 0 .9em}}
.lbl{{color:var(--mute);font:italic 12px system-ui,sans-serif;margin-top:.8em}}
.letter{{display:grid;grid-template-columns:1fr auto 1fr;align-items:center;gap:14px;max-width:700px;margin:1.6em auto;padding:58px 46px 62px;background:url(letter.webp) center/100% 100% no-repeat;color:#33210f;font:italic 17px/1.75 Georgia,serif;text-align:center;transform:rotate(-1.2deg);filter:drop-shadow(0 6px 14px #000a)}} .letter b{{display:block;margin-bottom:.8em;font:22px/1.2 var(--disp)}}
.lt{{grid-area:1/2}} .notes{{width:100%;color:#2c2a4a;opacity:.88}} .notes path{{fill:none;stroke:currentColor;stroke-width:2;stroke-linecap:round;stroke-linejoin:round}} .notes text{{fill:currentColor;font-family:Hand,cursive;font-style:normal}}
.notes .cut{{stroke:#7a1f16;stroke-width:1.5}} .notes .mz{{stroke-width:3}} .notes .ink{{fill:#1d1a2e;stroke:none}}
@media (max-width:760px){{.letter{{grid-template-columns:1fr 1fr;margin:1.4em -8px;padding:48px 28px 96px;font-size:15px}} .lt{{grid-area:1/1/auto/span 2}}}}
.spoken{{font-style:italic;color:var(--mute)}} .none{{color:var(--mute);font-style:italic}}
.fold{{display:block;margin:8px 0 2px;padding:6px 12px;border:1px solid var(--line);border-radius:6px;background:none;color:var(--brass);font:14px system-ui,sans-serif;cursor:pointer}}
.fold:hover{{background:#ffffff0a}}
@media (pointer:coarse){{.sh a,.sth a{{display:inline-flex;align-items:center;min-height:44px}} .fold{{min-height:44px}} summary{{padding:10px 0}}}}

/* Рассказ: узкая карточка, после клика плеер во всю ширину */
.story{{display:flex;flex-wrap:wrap;align-items:center;gap:14px;margin:1.2em 0;padding:10px;background:var(--card);border:1px solid var(--line);border-left:3px solid var(--brass);border-radius:10px;font-family:system-ui,sans-serif;cursor:pointer}}
.story:hover{{border-color:var(--brass)}}
.story .yt{{flex:none;width:min(128px,40%);margin:0}} .story .yt span{{width:40px;height:30px;border-radius:8px;font-size:14px}}
.story iframe{{margin:0}}
.sth{{flex:1;min-width:0;display:flex;flex-direction:column;align-items:flex-start;line-height:1.4}} .sth a{{font-size:14px}}
.tag{{color:var(--mute);font-size:12px;letter-spacing:.06em;text-transform:uppercase}}

/* Новогодние видео: по два в ряд, на телефоне по одному, неполный ряд по центру */
.recs{{display:flex;flex-wrap:wrap;justify-content:center;gap:14px;font:14px system-ui,sans-serif;text-align:center}}
.rec{{flex:0 1 calc(50% - 7px)}} .rec .yt,.rec iframe{{margin:0}} .rec>a:last-child{{display:inline-block;padding:13px 10px}}
@media (max-width:640px){{.rec{{flex-basis:100%}}}}

/* Фанатские перепевы: листаются свайпом, стрелками и кнопками */
.track{{display:flex;align-items:flex-start;gap:16px;overflow-x:auto;overflow-y:hidden;scroll-snap-type:x mandatory;scrollbar-width:none;transition:height .25s}}
.track::-webkit-scrollbar{{display:none}}
.slide{{flex:0 0 100%;min-width:0;margin:0;scroll-snap-align:start;scroll-snap-stop:always}} .slide h3{{margin:0}} .about{{margin:.2em 0;color:var(--mute);font-size:14px}}
.fnav{{position:sticky;top:0;z-index:1;display:flex;align-items:center;justify-content:center;gap:16px;padding:8px 0;background:var(--bg);font:14px system-ui,sans-serif;color:var(--mute)}}
.fnav button{{width:44px;height:44px;border:1px solid var(--line);border-radius:50%;background:var(--card);color:var(--brass);font:24px system-ui;cursor:pointer}}
.fnav button:hover:enabled{{border-color:var(--brass)}} .fnav button:disabled{{opacity:.35;cursor:default}}
@media (max-width:1000px){{.fnav{{top:61px}}}}

/* Картины: ряд плиток одной высоты, ширина пропорциональна --r = ширина/высота */
.pics{{display:flex;flex-wrap:wrap;justify-content:center;gap:10px;margin:1.4em 0}}
.pics figure{{margin:0;flex:var(--r) 1 calc(var(--r) * 170px);max-width:calc(var(--r) * 380px)}}
#gallery .pics{{display:grid;grid-template-columns:repeat(auto-fill,minmax(160px,1fr));gap:16px 10px}}
@media (max-width:480px){{#gallery .pics{{grid-template-columns:repeat(2,minmax(0,1fr))}}}}
.pic{{position:relative;display:block;cursor:zoom-in}}
.pic::after{{content:"🔍";position:absolute;top:8px;right:8px;display:grid;place-items:center;width:30px;height:30px;border-radius:50%;background:#000a;font-size:14px;opacity:0;transition:opacity .2s}}
.pic:hover::after,.pic:focus-visible::after{{opacity:1}} @media (hover:none){{.pic::after{{opacity:.85}}}}
.pics img{{display:block;width:100%;height:auto;border-radius:8px;border:1px solid var(--line);transition:border-color .2s}}
.pic:hover img{{border-color:var(--brass)}}
figcaption{{color:var(--mute);font:italic 13px/1.35 system-ui,sans-serif;text-align:center;margin-top:6px}}

/* Просмотр картины */
#lb{{width:100vw;height:100vh;height:100dvh;max-width:none;max-height:none;margin:0;padding:0;border:0;background:#0b0908;color:var(--ink)}}
#lb::backdrop{{background:#000c}}
#lb figure{{position:relative;overflow:hidden;height:100%;margin:0;padding:56px 72px 16px;display:flex;flex-direction:column;align-items:center;justify-content:center}}
#lb img{{max-width:100%;max-height:calc(100% - 2.5em);object-fit:contain;border-radius:6px;cursor:zoom-in;transition:transform .2s}}
#lb.zoomed img{{cursor:zoom-out;border-radius:0;touch-action:none}}
#lb figcaption{{position:relative;z-index:1;padding:2px 10px;border-radius:6px;background:#000a}}
#lb figcaption{{font-size:14px;margin-top:10px}}
#lb button{{position:absolute;display:grid;place-items:center;width:48px;height:48px;border:0;border-radius:50%;background:#ffffff14;color:var(--ink);font:26px system-ui;cursor:pointer}}
#lb button:hover{{background:#ffffff2a}}
.lb-x{{top:10px;right:10px}} .lb-z{{top:10px;right:68px;font-size:20px!important}} #lb .lb-z[aria-pressed=true]{{background:var(--brass)}} .lb-p{{left:12px;top:calc(50% - 24px)}} .lb-n{{right:12px;top:calc(50% - 24px)}}
@media (max-width:640px){{#lb figure{{padding:56px 8px 72px}} .lb-p,.lb-n{{top:auto!important;bottom:12px}}}}

.links{{list-style:none;padding:0;display:grid;grid-template-columns:repeat(auto-fill,minmax(240px,1fr));gap:10px;font-family:system-ui,sans-serif}}
.links a{{display:block;height:100%;box-sizing:border-box;line-height:1.4;padding:12px 14px;background:var(--card);border:1px solid var(--line);border-radius:8px;text-decoration:none}} .links a:hover{{border-color:var(--brass)}}
.links b,.links span{{display:block;white-space:nowrap;overflow:hidden;text-overflow:ellipsis}} .links b{{color:var(--ink)}} .links span{{font-size:13px;line-height:1.6;color:var(--mute)}}
footer{{color:var(--mute);font:13px/1.5 system-ui,sans-serif;text-align:center;border-top:1px solid var(--line);margin-top:3em;padding-top:1.2em}}
</style></head><body>
<a class="skip" href="#main">К тексту</a>
<div class="bar"><button class="menu" type="button" aria-controls="toc" aria-expanded="false">☰ Содержание</button><span class="cur"></span></div>
<header class="hero"><h1><img src="hero.webp" alt="GroTTesque" width="{hero.width}" height="{hero.height}" fetchpriority="high"></h1>
<p class="sub">История Таласса — повествование и песни</p><a class="go" href="#s01">Начать с Увертюры</a></header>
<div class="wrap">
<nav id="toc" aria-label="Оглавление"><a class="home" href="#top">GroTTesque</a>{nav}</nav>
<main id="main">
{intro}
<h2 class="small">Голоса саги</h2><ul class="cast">{legend}</ul>
{"".join(sections)}
<footer>Неофициальная фан-страница. Музыка, тексты песен, описания и арт принадлежат их авторам — группе GroTTesque.</footer>
</main>
</div>
<div class="scrim"></div>
<a class="up" href="#top" aria-label="Наверх">↑</a>
<div class="gear" aria-hidden="true"><img src="gear.webp" alt="" width="56" height="56"></div>
<dialog id="lb" aria-label="Просмотр картины"><figure><img alt=""><figcaption></figcaption></figure>
<button class="lb-x" type="button" aria-label="Закрыть">✕</button><button class="lb-z" type="button" aria-pressed="false" aria-label="Лупа" title="Лупа: клик по картине, колесо мыши или + / −">🔍</button><button class="lb-p" type="button" aria-label="Предыдущая">‹</button><button class="lb-n" type="button" aria-label="Следующая">›</button></dialog>
<script>
const $ = s => document.querySelector(s), $$ = s => [...document.querySelectorAll(s)];

// Видео: обложка → плеер; играет только один, прежний снова становится обложкой
const players = new Map();
function stopPlayers() {{
  for (const [f, cover] of players) f.replaceWith(cover);
  players.clear();
}}
$$("video").forEach(v => v.addEventListener("play", stopPlayers));
document.addEventListener("click", e => {{
  // у рассказа кликается вся карточка, кроме ссылки на YouTube
  const b = e.target.closest(".yt") || (!e.target.closest("a") && e.target.closest(".story")?.querySelector(".yt"));
  if (!b) return;
  // Встраивание YouTube работает только с http(s)-страниц; с диска, в Obsidian и в
  // мобильных просмотрщиках даёт ошибку 153 — там обложка остаётся обычной ссылкой на YouTube
  if (!location.protocol.startsWith("http")) return;
  e.preventDefault();
  stopPlayers(); $$("video").forEach(v => v.pause());
  const f = document.createElement("iframe");
  f.src = "https://www.youtube-nocookie.com/embed/" + b.dataset.id + "?autoplay=1";
  f.allow = "autoplay; encrypted-media; fullscreen"; f.allowFullscreen = true;
  f.title = b.getAttribute("aria-label");
  b.replaceWith(f); players.set(f, b);
}});

// «Свернуть текст» внизу длинной песни
document.addEventListener("click", e => {{
  const b = e.target.closest(".fold"); if (!b) return;
  const d = b.closest("details"); d.open = false;
  d.scrollIntoView({{block: "nearest"}}); d.querySelector("summary").focus({{preventScroll: true}});
}});

// Фанатские перепевы: высота ленты — по текущей песне, чтобы под короткой не было пустоты
const track = $(".track");
if (track) {{
  const slides = [...track.children], [prev, next] = $$(".fnav button"), count = $(".fnav span");
  let n = 0;
  const step = () => slides.length > 1 ? slides[1].offsetLeft - slides[0].offsetLeft : 1;
  const sync = () => {{
    n = Math.min(slides.length - 1, Math.max(0, Math.round(track.scrollLeft / step())));
    track.style.height = slides[n].offsetHeight + "px";
    const label = (n + 1) + " / " + slides.length;
    if (count.textContent !== label) count.textContent = label;
    prev.disabled = n === 0; next.disabled = n === slides.length - 1;
    slides.forEach((s, i) => s.inert = i !== n);
  }};
  const go = d => {{
    const to = Math.min(slides.length - 1, Math.max(0, n + d));
    // из середины длинного текста — к началу следующей песни
    const sec = track.closest("section");
    if (track.getBoundingClientRect().top < 0) sec.scrollIntoView({{behavior: "instant"}});
    track.scrollTo({{left: to * step(), behavior: matchMedia("(prefers-reduced-motion:reduce)").matches ? "instant" : "smooth"}});
  }};
  prev.onclick = () => go(-1); next.onclick = () => go(1);
  track.addEventListener("keydown", e => {{
    const d = {{ArrowLeft: -1, ArrowRight: 1}}[e.key];
    if (d) {{ e.preventDefault(); go(d); }}
  }});
  track.addEventListener("scroll", sync, {{passive: true}});
  new ResizeObserver(sync).observe(slides[0]);
  sync();
}}

// Оглавление: подсветка текущей главы, панель на телефоне
const toc = $("#toc"), menu = $(".menu"), cur = $(".cur"), up = $(".up");
const links = new Map($$("#toc a[href^='#']").map(a => [a.hash.slice(1), a]));
const targets = $$(".act, .ch[id]");
let active, ticking;
function spy() {{
  ticking = false;
  let act = null, ch = null;
  for (const t of targets) {{
    if (t.getBoundingClientRect().top > innerHeight * .3) break;
    if (t.classList.contains("act")) {{ act = t; ch = null; }} else ch = t;
  }}
  up.classList.toggle("show", scrollY > 800);
  const a = links.get((ch || act)?.id);
  if (a === active) return;
  active?.removeAttribute("aria-current"); active = a;
  cur.textContent = act ? act.querySelector("h2").textContent + (ch ? " · " + ch.querySelector("h3,.t").textContent : "") : "";
  if (!a) return;
  a.setAttribute("aria-current", "true");
  const r = a.getBoundingClientRect(), tr = toc.getBoundingClientRect();
  if (r.top < tr.top + 60 || r.bottom > tr.bottom - 60) toc.scrollTop += r.top - tr.top - tr.height / 2;
}}
addEventListener("scroll", () => {{ if (!ticking) {{ ticking = true; requestAnimationFrame(spy); }} }}, {{passive: true}});
spy();

// Шестерня вместо полосы прокрутки: едет по краю, крутится в сторону прокрутки, её можно тянуть
const gear = $(".gear"), gearImg = gear.firstElementChild, still = matchMedia("(prefers-reduced-motion:reduce)");
let lastY = scrollY, angle = 0, grab = null, idle, turning;
const room = () => document.documentElement.scrollHeight - innerHeight;
const rail = () => innerHeight - gear.offsetTop - gear.offsetHeight - 70; // снизу место кнопке «Наверх»
function turn() {{
  turning = false;
  const y = scrollY;
  gear.style.transform = `translateY(${{rail() * Math.min(1, Math.max(0, y / (room() || 1)))}}px)`;
  // не больше 8° за кадр, иначе при быстрых прыжках зубцы рябят
  if (!still.matches) gearImg.style.transform = `rotate(${{angle += Math.max(-8, Math.min(8, (y - lastY) * .25))}}deg)`;
  if (y !== lastY) {{
    gear.classList.add("on"); clearTimeout(idle);
    idle = setTimeout(() => gear.classList.remove("on"), 1500);
  }}
  lastY = y;
}}
const askTurn = () => {{ if (!turning) {{ turning = true; requestAnimationFrame(turn); }} }};
addEventListener("scroll", askTurn, {{passive: true}});
addEventListener("resize", askTurn);
new ResizeObserver(askTurn).observe(document.body);
gear.onpointerdown = e => {{
  if (e.button) return;
  e.preventDefault(); gear.setPointerCapture(e.pointerId); gear.classList.add("drag");
  grab = e.clientY - gear.getBoundingClientRect().top;
}};
gear.onpointermove = e => {{
  if (grab !== null) scrollTo({{top: (e.clientY - grab - gear.offsetTop) / rail() * room(), behavior: "instant"}});
}};
gear.onlostpointercapture = () => {{ grab = null; gear.classList.remove("drag"); }};
document.documentElement.classList.add("geared");
turn();

const setOpen = o => {{
  document.body.classList.toggle("open", o); menu.setAttribute("aria-expanded", o);
  if (o) {{ spy(); (active || toc.querySelector("a")).focus(); }}
}};
menu.onclick = () => setOpen(!document.body.classList.contains("open"));
$(".scrim").onclick = () => setOpen(false);
toc.addEventListener("click", e => {{ if (e.target.closest("a")) setOpen(false); }});
addEventListener("keydown", e => {{
  if (e.key === "Escape" && document.body.classList.contains("open")) {{ setOpen(false); menu.focus(); }}
}});

// Просмотр картин: стрелки, свайп, Esc
const lb = $("#lb"), pics = $$(".pic"), lbImg = lb.querySelector("img"), lbCap = lb.querySelector("figcaption");
let k = 0;
function show(i) {{
  k = (i + pics.length) % pics.length;
  const p = pics[k];
  lbImg.src = p.href; lbImg.alt = p.dataset.cap;
  lbCap.textContent = (p.dataset.cap ? p.dataset.cap + " · " : "") + (k + 1) + " / " + pics.length;
  zoom(1);
}}

// Лупа: клик/тап — приблизить в этой точке, мышь водит лупой, колесо — сила, на телефоне — тянуть пальцем.
// Увеличение через transform: scale(z) с transform-origin в точке (ox, oy) — доли ширины и высоты картины.
const zoomBtn = $(".lb-z"), clamp = v => Math.min(1, Math.max(0, v));
let z = 1, ox = .5, oy = .5;
function apply() {{
  lbImg.style.transformOrigin = (ox * 100) + "% " + (oy * 100) + "%";
  lbImg.style.transform = z > 1 ? "scale(" + z + ")" : "";
  lb.classList.toggle("zoomed", z > 1); zoomBtn.setAttribute("aria-pressed", z > 1);
}}
function aim(e) {{
  // offset* не учитывают transform — считаем от неувеличенной картины
  const f = lbImg.parentElement.getBoundingClientRect();
  ox = clamp((e.clientX - f.left - lbImg.offsetLeft) / lbImg.offsetWidth);
  oy = clamp((e.clientY - f.top - lbImg.offsetTop) / lbImg.offsetHeight);
}}
function zoom(nz, e) {{
  z = Math.min(6, Math.max(1, nz));
  if (e) aim(e); else if (z === 1) ox = oy = .5;
  apply();
}}
lbImg.addEventListener("click", e => zoom(z > 1 ? 1 : 2.5, e));
lbImg.addEventListener("mousemove", e => {{ if (z > 1) {{ aim(e); apply(); }} }});
lbImg.addEventListener("wheel", e => {{ e.preventDefault(); zoom(z * (e.deltaY < 0 ? 1.25 : .8), e); }}, {{passive: false}});
zoomBtn.onclick = () => zoom(z > 1 ? 1 : 2.5);
lb.addEventListener("close", () => zoom(1));
let tx, ty;
lbImg.addEventListener("touchstart", e => {{ tx = e.touches[0].clientX; ty = e.touches[0].clientY; }}, {{passive: true}});
lbImg.addEventListener("touchmove", e => {{
  if (z === 1 || e.touches.length > 1) return;
  e.preventDefault();
  // сдвиг точки увеличения на d сдвигает картину на -(z-1)·d: тянем картину вслед за пальцем
  const t = e.touches[0];
  ox = clamp(ox - (t.clientX - tx) / (lbImg.offsetWidth * (z - 1)));
  oy = clamp(oy - (t.clientY - ty) / (lbImg.offsetHeight * (z - 1)));
  tx = t.clientX; ty = t.clientY; apply();
}}, {{passive: false}});
document.addEventListener("click", e => {{
  const p = e.target.closest(".pic"); if (!p) return;
  e.preventDefault(); show(pics.indexOf(p)); lb.showModal();
}});
$(".lb-p").onclick = () => show(k - 1); $(".lb-n").onclick = () => show(k + 1); $(".lb-x").onclick = () => lb.close();
lb.addEventListener("click", e => {{ if (e.target === lb || e.target.tagName === "FIGURE") lb.close(); }});
lb.addEventListener("keydown", e => {{
  if (e.key === "ArrowLeft") show(k - 1);
  if (e.key === "ArrowRight") show(k + 1);
  if (e.key === "+" || e.key === "=") zoom(z * 1.25);
  if (e.key === "-") zoom(z * .8);
}});
let x0;
lb.addEventListener("touchstart", e => x0 = e.touches[0].clientX, {{passive: true}});
lb.addEventListener("touchend", e => {{
  if (z > 1) return;  // в лупе палец двигает картину, а не листает
  const dx = e.changedTouches[0].clientX - x0;
  if (Math.abs(dx) > 50) show(k + (dx < 0 ? 1 : -1));
}});
</script>
</body></html>'''

(ROOT / "index.html").write_text(page, encoding="utf-8")
print("ok", len(page), "bytes,", len(used), "songs,", len(PICS), "pictures")
