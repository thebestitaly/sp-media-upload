"""Rende in 4:5 (1080x1350) i post singoli nati in 1:1, scalando la griglia verticale del layout."""
import re, os, sys, json
sys.path.insert(0, '/home/claude/work/build')
import render2027 as R7
import slides as SL
from design import page

H = 1350; K = H / 1080

def stretch(html):
    def fix(m):
        tag = m.group(0)
        if 'class="abs' not in tag and "class='abs" not in tag: return tag
        def st(sm):
            s = sm.group(1)
            s = re.sub(r'(?<![-\w])top:(\d+)px', lambda x: f"top:{round(int(x.group(1))*K)}px", s)
            s = re.sub(r'(?<![-\w])bottom:(\d+)px', lambda x: f"bottom:{round(int(x.group(1))*K)}px", s)
            if 'width:' not in s or 'height:1080px' in s:
                s = re.sub(r'(?<![-\w])height:(\d+)px', lambda x: f"height:{round(int(x.group(1))*K)}px", s)
            return f'style="{s}"'
        return re.sub(r'style="([^"]*)"', st, tag, count=1)
    return re.sub(r'<(div|img)\b[^>]*>', fix, html)

def build(post):
    sp = post["spec"]
    if "slides" in sp:            # post di dicembre (slides.py): html già pronto in 1:1
        return sp["slides"][0]
    return R7.build_post(sp)

def main(codes):
    from playwright.sync_api import sync_playwright
    allp = {p["code"]: p for p in R7.POSTS2}
    with sync_playwright() as p:
        b = p.chromium.launch(executable_path="/usr/bin/google-chrome", args=["--allow-file-access-from-files", "--no-sandbox"])
        for code, html, outdir in codes:
            html = stretch(html)
            # rigenera lo sfondo decorativo e le stelle alla nuova altezza
            pg = b.new_page(viewport={"width": 1080, "height": H})
            open("/tmp/_p45.html", "w").write(page(1080, H, html)); pg.goto("file:///tmp/_p45.html"); pg.wait_for_timeout(400)
            os.makedirs(outdir, exist_ok=True)
            pg.screenshot(path=f"{outdir}/post_1080x1350.png"); pg.close(); print("ok", code, flush=True)
        b.close()

def html_for(post):
    sp = post.get("spec", {}); w = 1080; h = H
    if post["n"] == 11:
        return SL.post_photo(w, h, "k4253", "40% 50%", "Buon Natale, piccoli <span class='a'>astronauti.</span>", "Che la notte porti sogni grandi.", 111, star=True)
    if post["n"] == 13:
        return SL.metro(w, h, 131)
    t = sp["t"]; s = sp.get("seed", 1)
    if t == "question": return R7.L_question(w, h, sp["eyebrow"], sp["title"], sp["options"], s)
    if t == "size": return R7.L_size(w, h, sp["img"], sp["pos"], sp["size"], sp["age"], sp["color"], sp["text"], s)
    if t == "gift": return R7.L_gift(w, h, sp["icon"], sp["eyebrow"], sp["title"], sp["text"], s)
    if t == "quote": return R7.L_quote(w, h, sp["quote"], sp["img"], sp["pos"], s)
    if t == "photo": return SL.post_photo(w, h, sp["img"], sp["pos"], sp["title"], sp.get("sub"), seed=s).replace(SL.photo(sp["img"]), R7.img(sp["img"]))
    if t == "textpost": return R7.L_text(w, h, sp["eyebrow"], sp["title"], sp["text"], s)
    if t == "product": return R7.L_product(w, h, sp["img"], sp["title"], sp["text"], s)
    if t == "kitrow": return R7.L_kitrow(w, h, s)
    raise ValueError(t)

if __name__ == "__main__":
    import json
    from content import POSTS as DEC
    todo = []
    for p in list(DEC) + list(R7.POSTS2):
        fmt = p.get("fmt") or p.get("format")
        if str(p.get("date")) <= "2026-12-15" or fmt != "post": continue
        code = p.get("code") or f'{p["n"]:02d}'
        todo.append((code, html_for(p), f'/home/claude/work/out/post45/{code}'))
    print(len(todo), [c for c,_,_ in todo])
    main(todo)
