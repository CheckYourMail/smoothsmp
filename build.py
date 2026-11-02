#!/usr/bin/env python3
"""Генератор сайта. Запуск:  python build.py
Читает news/*.md и content/*.md, создаёт index.html, news.html, rules.html, info.html и posts/*.html"""
import re, html, pathlib, datetime, shutil

# ======== НАСТРОЙКИ САЙТА (меняй здесь) ========
NAME     = "MyCraft"
TAGLINE  = "Спокойный выживач для своих. Без донатных преимуществ."
IP       = "play.mycraft.net"
VERSION  = "Java 1.21"
DISCORD  = "https://discord.gg/xxxxxx"
# ===============================================

ROOT = pathlib.Path(__file__).parent
MONTHS = "января февраля марта апреля мая июня июля августа сентября октября ноября декабря".split()

def inline(t):
    t = html.escape(t, quote=False)
    t = re.sub(r'!\[(.*?)\]\((.*?)\)', r'<img src="\2" alt="\1">', t)
    t = re.sub(r'\[(.*?)\]\((.*?)\)', r'<a href="\2">\1</a>', t)
    t = re.sub(r'\*\*(.+?)\*\*', r'<strong>\1</strong>', t)
    t = re.sub(r'\*(.+?)\*', r'<em>\1</em>', t)
    t = re.sub(r'`(.+?)`', r'<code>\1</code>', t)
    return t

def md(text):
    out, para, lst = [], [], None
    def flush():
        if para:
            out.append('<p>' + inline(' '.join(para)) + '</p>'); para.clear()
    def close():
        nonlocal lst
        if lst: out.append(f'</{lst}>'); lst = None
    for line in text.splitlines():
        s = line.strip()
        if not s: flush(); close(); continue
        m = re.match(r'(#{1,3}) (.+)', s)
        if m:
            flush(); close(); n = len(m[1]); out.append(f'<h{n}>{inline(m[2])}</h{n}>'); continue
        if s == '---': flush(); close(); out.append('<hr>'); continue
        if s.startswith('> '): flush(); close(); out.append(f'<blockquote>{inline(s[2:])}</blockquote>'); continue
        m = re.match(r'([-*]|\d+\.) (.+)', s)
        if m:
            flush(); tag = 'ol' if m[1][0].isdigit() else 'ul'
            if lst != tag: close(); out.append(f'<{tag}>'); lst = tag
            out.append(f'<li>{inline(m[2])}</li>'); continue
        close(); para.append(s)
    flush(); close()
    return '\n'.join(out)

def parse(path):
    raw = path.read_text(encoding='utf-8').lstrip('\ufeff')
    meta, body = {}, raw
    if raw.startswith('---'):
        _, fm, body = raw.split('---', 2)
        for l in fm.strip().splitlines():
            k, _, v = l.partition(':'); meta[k.strip().lower()] = v.strip()
    return meta, body.strip()

def fdate(s):
    try:
        d = datetime.date.fromisoformat(s); return f"{d.day} {MONTHS[d.month-1]} {d.year}"
    except Exception: return s

def page(title, body, active, base=""):
    nav = [("index.html", "Главная"), ("news.html", "Новости"), ("rules.html", "Правила"), ("info.html", "Информация")]
    links = ''.join(f'<a href="{base}{h}"{" class=on" if h == active else ""}>{t}</a>' for h, t in nav)
    return f'''<!doctype html>
<html lang="ru"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>{html.escape(title)} · {NAME}</title>
<link rel="stylesheet" href="{base}assets/style.css">
</head><body>
<header><div class="wrap bar"><a class="logo" href="{base}index.html"><i></i>{NAME}</a><nav>{links}</nav></div></header>
<main class="wrap">{body}</main>
<footer><div class="wrap">© {datetime.date.today().year} {NAME} · Не является продуктом Mojang или Microsoft</div></footer>
<script>
document.querySelectorAll('[data-copy]').forEach(b=>b.addEventListener('click',()=>{{
  navigator.clipboard.writeText(b.dataset.copy);const s=b.querySelector('span');const o=s.textContent;
  s.textContent='Скопировано';setTimeout(()=>s.textContent=o,1500);}}));
</script>
</body></html>'''

def card(p, base=""):
    return (f'<a class="post" href="{base}posts/{p["slug"]}.html"><time>{fdate(p["date"])}</time>'
            f'<h3>{html.escape(p["title"])}</h3><p>{html.escape(p["summary"])}</p></a>')

def build():
    # --- новости ---
    posts = []
    for f in sorted((ROOT / "news").glob("*.md")):
        if f.name.startswith("_"): continue
        meta, body = parse(f)
        posts.append(dict(slug=f.stem, title=meta.get("title", f.stem),
                          date=meta.get("date", f.stem[:10]), summary=meta.get("summary", ""), body=body))
    posts.sort(key=lambda p: p["date"], reverse=True)

    out_posts = ROOT / "posts"
    if out_posts.exists(): shutil.rmtree(out_posts)
    out_posts.mkdir()
    for p in posts:
        b = f'<article class="prose"><a class="back" href="../news.html">К новостям</a><time>{fdate(p["date"])}</time><h1>{html.escape(p["title"])}</h1>{md(p["body"])}</article>'
        (out_posts / f'{p["slug"]}.html').write_text(page(p["title"], b, "news.html", "../"), encoding="utf-8")

    empty = '<p class="muted">Пока нет новостей. Создай файл в папке news/.</p>'
    (ROOT / "news.html").write_text(page("Новости",
        '<h1>Новости</h1><div class="posts">' + (''.join(card(p) for p in posts) or empty) + '</div>', "news.html"), encoding="utf-8")

    # --- главная ---
    home = f'''<section class="hero">
<h1>{NAME}</h1><p class="lead">{TAGLINE}</p>
<button class="ip" data-copy="{IP}" title="Нажми, чтобы скопировать"><code>{IP}</code><span>Скопировать</span></button>
<p class="meta">{VERSION} · <a href="{DISCORD}">Discord</a></p></section>
<section><div class="head"><h2>Последние новости</h2><a href="news.html">Все новости</a></div>
<div class="posts">{''.join(card(p) for p in posts[:3]) or empty}</div></section>'''
    (ROOT / "index.html").write_text(page("Главная", home, "index.html"), encoding="utf-8")

    # --- страницы из content/ ---
    for name, active in (("rules", "rules.html"), ("info", "info.html")):
        meta, body = parse(ROOT / "content" / f"{name}.md")
        (ROOT / active).write_text(page(meta.get("title", name), f'<article class="prose">{md(body)}</article>', active), encoding="utf-8")
    print(f"Готово. Новостей: {len(posts)}")

if __name__ == "__main__":
    build()
