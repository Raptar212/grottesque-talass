"""Собирает index.html из notes/ (00 - История Таласса.md + заметки песен) и картин из images/.
Запуск из любой папки: python build_talass.py

Картины: файл, имя которого начинается с номера песни ("05.jpg", "05-2.png", "05 Сердце во льдах.webp"),
встаёт в главу перед этой песней; текст после номера — подпись. Остальные картины — в «Галерею» в конце.
"""
import html, re
from pathlib import Path
from urllib.parse import quote

ROOT = Path(__file__).resolve().parent
DIR, IMG = ROOT / "notes", ROOT / "images"
PICS = sorted((p for p in IMG.glob("*") if p.suffix.lower() in {".jpg", ".jpeg", ".png", ".webp", ".gif", ".avif"}),
              key=lambda p: p.stem)
pics_used = set()


def pics(num=None):
    """Картины песни num (по префиксу имени) или, без num, все ещё не использованные."""
    sel = [p for p in PICS if p not in pics_used and (num is None or re.match(rf"{num}(\D|$)", p.stem))]
    pics_used.update(sel)
    out = []
    for p in sel:
        cap = re.sub(r"^\d\d[-_ ]*\d*[-_ ]*", "", p.stem) if num else p.stem
        src = "images/" + quote(p.name)
        out.append(f'<figure><a href="{src}" target="_blank"><img src="{src}" alt="{html.escape(cap)}" loading="lazy"></a>'
                   + (f"<figcaption>{html.escape(cap)}</figcaption>" if cap else "") + "</figure>")
    return "".join(out)
COLORS = {"🟣": "#b794f6", "🔴": "#f05252", "🔵": "#5b9cf5", "🟤": "#c08a4a", "⚫": "#9aa0a6",
          "🟠": "#f59e42", "🟢": "#4ade80", "🟡": "#facc15", "⚪": "#e8e0d4"}
LABEL = re.compile(r"^(Куплет|Припев|Предприпев|Проигрыш|Постхорус|Брейк|Финал|Вокализ|Пауза|Последнее письмо)[^:]*:\s*$")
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


def song(num):
    f = next(DIR.glob(f"{num} - *.md"))
    title = f.stem[5:]
    lines = f.read_text(encoding="utf-8").splitlines()
    vid = re.search(r"v=([\w-]{11})", lines[0])[1]
    body = lines[1:]
    cut = next((i for i, l in enumerate(body) if re.match(r"^(####\s*)?Текст:\s*$", l)), len(body))
    lyr, stanza, color = [], [], COLORS["⚪"]
    def end_stanza():
        if stanza: lyr.append(f'<div class="st" style="--c:{color}">' + "<br>".join(stanza) + "</div>"); stanza.clear()
    for l in body[cut + 1:]:
        l = l.strip()
        if m := SPEAKER.match(l):
            end_stanza(); color = COLORS.get(m[1], COLORS["⚪"])
            lyr.append(f'<div class="who" style="--c:{color}">{html.escape(m[1] + " " + m[2])}</div>')
        elif LABEL.match(l): end_stanza(); lyr.append(f'<div class="lbl">{html.escape(l.rstrip(":"))}</div>')
        elif not l: end_stanza()
        elif len(l) > 120: end_stanza(); lyr.append(f'<p class="spoken">{html.escape(l)}</p>')
        else: stanza.append(re.sub(r"==(.+?)==", r'<b class="acr">\1</b>', html.escape(l)))  # ==Н==айти: буквы шифра
    end_stanza()
    lyrics = (f'<details><summary>Текст песни</summary><div class="lyr">{"".join(lyr)}</div></details>'
              if lyr else '<p class="none">Текста песни в заметке нет.</p>')
    url = f"https://www.youtube.com/watch?v={vid}"
    t = html.escape(title)
    return f'''<div class="song" id="s{num}">
<div class="sh"><span class="n">{num}</span><h4>{t}</h4><a href="{url}" target="_blank" rel="noopener">YouTube ↗</a></div>
<a class="yt" href="{url}" target="_blank" rel="noopener" data-id="{vid}" style="background-image:url(https://i.ytimg.com/vi/{vid}/hqdefault.jpg)" aria-label="Воспроизвести «{t}»">▶</a>
{lyrics}</div>'''


src = (DIR / "00 - История Таласса.md").read_text(encoding="utf-8")
parts = re.split(r"^## ", src, flags=re.M)
intro = md_block(parts[0].splitlines()[1:])
sections, used, toc = [], set(), []

for p in parts[1:]:
    head, *rest = p.splitlines()
    if head.startswith(("Что исправлено", "Цветовые")):
        continue
    aid = f"a{len(toc)}"; toc.append(head)
    if head.startswith("Открытые"):
        sections.append(f'<section class="act" id="{aid}"><h2>{html.escape(head)}</h2>{md_block(rest)}</section>')
        continue
    chunks = re.split(r"^### ", "\n".join(rest), flags=re.M)
    out = []
    if head.startswith("Вне основной"):
        out.append(md_block([l for l in chunks[0].splitlines() if not l.startswith("- ")]))
        for l in chunks[0].splitlines():
            if l.startswith("- ") and (m := WIKI.search(l)):
                num = m[1][:2]; used.add(num)
                out.append(f'<div class="ch"><h3>{m[2]}</h3><div class="nar">{md_block([l.split("—", 1)[1].strip()])}</div>{pics(num)}{song(num)}</div>')
    else:
        for i, c in enumerate(chunks):
            ls = c.splitlines()
            title, body = (None, ls) if i == 0 else (ls[0], ls[1:])
            nums = [m[1][:2] for l in body[:3] if l.startswith("[[") for m in WIKI.finditer(l)]
            body = [l for l in body if not l.startswith("[[")]
            if not nums and not "".join(body).strip(): continue
            used.update(nums)
            h3 = f"<h3>{html.escape(title)}</h3>" if title else ""
            out.append(f'<div class="ch">{h3}<div class="nar">{md_block(body)}</div>{"".join(pics(n) + song(n) for n in nums)}</div>')
    sections.append(f'<section class="act" id="{aid}"><h2>{html.escape(head)}</h2>{"".join(out)}</section>')

all_nums = {f.name[:2] for f in DIR.glob("[0-9][0-9] - *.md")} - {"00"}
assert used == all_nums, f"песни без главы: {sorted(all_nums - used)}"

if gallery := pics():
    sections.append(f'<section class="act" id="a{len(toc)}"><h2>Галерея</h2><div class="gal">{gallery}</div></section>')
    toc.append("Галерея")

cast = re.findall(r"^\| (\S+) \| \*\*(.+?)\*\* \| (.+?) \|", src, flags=re.M)
legend = "".join(f'<li><span class="dot" style="--c:{COLORS.get(e, "#fff")}"></span><b>{html.escape(n)}</b> — {html.escape(d)}</li>' for e, n, d in cast)
nav = "".join(f'<a href="#a{i}">{html.escape(t)}</a>' for i, t in enumerate(toc))

page = f'''<!DOCTYPE html>
<html lang="ru"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>GroTTesque — История Таласса</title>
<style>
:root{{--bg:#14110f;--card:#1e1a16;--ink:#e8e0d4;--mute:#9b8f80;--brass:#c9a227}}
*{{box-sizing:border-box}}
html{{scroll-padding-top:60px}}
body{{margin:0;background:var(--bg);color:var(--ink);font:17px/1.65 Georgia,"Times New Roman",serif}}
main{{max-width:780px;margin:auto;padding:24px 18px 80px}}
h1{{font-size:2.4em;letter-spacing:.06em;color:var(--brass);margin:.4em 0 0;text-align:center}}
.sub{{text-align:center;color:var(--mute);margin-bottom:1.5em}}
nav{{position:sticky;top:0;z-index:2;background:#14110fee;display:flex;flex-wrap:wrap;gap:6px 14px;justify-content:center;padding:10px;border-bottom:1px solid #3a3128;font:14px system-ui,sans-serif}}
@media (max-width:640px){{nav{{flex-wrap:nowrap;overflow-x:auto;justify-content:flex-start;white-space:nowrap;padding:8px 12px}}}}
a{{color:var(--brass)}}
h2{{color:var(--brass);border-bottom:1px solid #3a3128;padding-bottom:.3em;margin-top:2.2em}}
h3{{margin:1.6em 0 .4em}}
blockquote{{margin:1em 0;padding:.2em 1em;border-left:3px solid var(--brass);color:var(--mute);font-style:italic}}
.cast{{list-style:none;padding:0;font:14px/1.5 system-ui,sans-serif;columns:2 300px}}
.cast li{{break-inside:avoid;margin:.25em 0}}
.dot{{display:inline-block;width:.8em;height:.8em;border-radius:50%;background:var(--c);margin-right:.4em}}
.song{{background:var(--card);border:1px solid #3a3128;border-radius:10px;padding:14px;margin:1.2em 0 2em;font-family:system-ui,sans-serif}}
.sh{{display:flex;align-items:center;gap:10px}} .sh h4{{margin:0;flex:1;font-size:1.05em}}
.n{{color:var(--bg);background:var(--brass);border-radius:4px;padding:0 6px;font-size:.8em}}
.yt{{display:grid;place-items:center;text-decoration:none;width:100%;aspect-ratio:16/9;margin:12px 0;border:0;border-radius:6px;background:#000 center/cover;color:#fff;font-size:48px;cursor:pointer;text-shadow:0 0 12px #000}}
iframe{{width:100%;aspect-ratio:16/9;border:0;border-radius:6px;margin:12px 0}}
summary{{cursor:pointer;color:var(--brass)}}
.lyr{{font:15px/1.55 Georgia,serif;padding-top:8px}}
.who{{color:var(--c);font:600 13px system-ui,sans-serif;margin-top:1em}}
.st{{border-left:3px solid var(--c);padding-left:10px;margin:.4em 0 .9em}}
.lbl{{color:var(--mute);font:italic 12px system-ui,sans-serif;margin-top:.8em}}
.acr{{color:#f05252;font-size:1.15em}}
.spoken{{font-style:italic;color:var(--mute)}} .none{{color:var(--mute);font-style:italic}}
figure{{margin:1.2em 0}} figure img{{display:block;width:100%;height:auto;border-radius:8px;border:1px solid #3a3128}}
figcaption{{color:var(--mute);font:italic 13px system-ui,sans-serif;text-align:center;margin-top:6px}}
.gal{{display:grid;grid-template-columns:repeat(auto-fill,minmax(220px,1fr));gap:12px}} .gal figure{{margin:0}}
footer{{color:var(--mute);font:13px/1.5 system-ui,sans-serif;text-align:center;border-top:1px solid #3a3128;margin-top:3em;padding-top:1.2em}}
</style></head><body>
<nav>{nav}</nav>
<main>
<h1>GroTTesque</h1><div class="sub">История Таласса — повествование и песни</div>
{intro}
<h3>Голоса саги</h3><ul class="cast">{legend}</ul>
{"".join(sections)}
<footer>Неофициальная фан-страница. Музыка, тексты песен, описания и арт принадлежат их авторам — группе GroTTesque.<br>
Слушайте и поддерживайте оригинал: <a href="https://www.youtube.com/watch?v=QHpOfRYAWlM&amp;list=PLZDij8LsVmKh4p9rK9o4f7qxWw3FL9GYT" target="_blank" rel="noopener">плейлист на YouTube</a> · <a href="https://vk.ru/industrialsteamoff" target="_blank" rel="noopener">группа GroTTesque во ВКонтакте</a>.</footer>
</main>
<script>
document.addEventListener("click", e => {{
  const b = e.target.closest(".yt"); if (!b) return;
  // Встраивание YouTube работает только с http(s)-страниц; с диска, в Obsidian и в
  // мобильных просмотрщиках даёт ошибку 153 — там обложка остаётся обычной ссылкой на YouTube
  if (!location.protocol.startsWith("http")) return;
  e.preventDefault();
  const f = document.createElement("iframe");
  f.src = "https://www.youtube-nocookie.com/embed/" + b.dataset.id + "?autoplay=1";
  f.allow = "autoplay; encrypted-media; fullscreen"; f.allowFullscreen = true;
  b.replaceWith(f);
}});
</script>
</body></html>'''

(ROOT / "index.html").write_text(page, encoding="utf-8")
print("ok", len(page), "bytes,", len(used), "songs,", len(PICS), "pictures")
