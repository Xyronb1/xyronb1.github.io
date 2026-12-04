"""Siteyi projects.json'dan uretir: index.html (TR), en/index.html (EN), 404.html, sitemap.xml, robots.txt.

Kullanim: python build.py
Proje eklemek/degistirmek icin projects.json'u duzenle, gorseli assets/projects/ altina koy, tekrar calistir.
"""
from __future__ import annotations

import datetime
import html
import json
import pathlib
import re
import sys

ROOT = pathlib.Path(__file__).resolve().parent
IMG_DIR = ROOT / "assets" / "projects"

TEXT = {
    "tr": {
        "html_lang": "tr",
        "title": "Xyron (Xyronb1) | Açık kaynak projeler: ses değiştirici, XR Net, Xchess",
        "desc": ("Xyron'un (GitHub: Xyronb1) açık kaynak projeleri: Xyron Voice Changer, XR Net, Xchess, "
                 "XyronCenter, XR Osint, XR Steam Idle ve Flag Judge. Windows, Linux ve Android için ücretsiz araçlar."),
        "handle": "GitHub'da @Xyronb1",
        "lead": "Windows, Linux ve Android için kendi araçlarımı yazıyorum: ses, ağ, satranç, sistem ve otomasyon. Hepsi açık kaynak ve ücretsiz.",
        "facts": ["<b>{n}</b> açık kaynak proje", "Windows", "Linux", "Android"],
        "github": "GitHub profilim",
        "see": "Projelere göz at",
        "projects": "Projeler",
        "projects_sub": "Her birinin kaynak kodu GitHub'da; hazır sürümü olanlar tek tıkla indirilir.",
        "download": "İndir",
        "source": "Kaynak kod",
        "page": "Tanıtım sayfası",
        "about": "Hakkımda",
        "about_p": ("Merhaba, ben Xyron. GitHub'da <b>Xyronb1</b> adıyla paylaşıyorum. Günlük işlerimi kolaylaştıran "
                    "programları kendim yazıyor, hazır olanları açık kaynak olarak yayınlıyorum. Bir hata bulursan ya da "
                    "fikrin varsa ilgili projenin GitHub sayfasında issue açman yeterli."),
        "footer": "Bu site GitHub Pages'te yayınlanıyor.",
        "site_src": "Sitenin kaynağı",
        "nf_title": "Sayfa bulunamadı",
        "nf_p": "Aradığın sayfa burada yok. Projelerin listesi ana sayfada.",
        "nf_home": "Ana sayfaya dön",
        "img_alt": "{} ekran görüntüsü",
    },
    "en": {
        "html_lang": "en",
        "title": "Xyron (Xyronb1) | Open-source projects: voice changer, XR Net, Xchess",
        "desc": ("Open-source projects by Xyron (GitHub: Xyronb1): Xyron Voice Changer, XR Net, Xchess, XyronCenter, "
                 "XR Osint, XR Steam Idle and Flag Judge. Free tools for Windows, Linux and Android."),
        "handle": "@Xyronb1 on GitHub",
        "lead": "I build my own tools for Windows, Linux and Android: audio, networking, chess, system and automation. All open source and free.",
        "facts": ["<b>{n}</b> open-source projects", "Windows", "Linux", "Android"],
        "github": "My GitHub profile",
        "see": "Browse projects",
        "projects": "Projects",
        "projects_sub": "Source code for each is on GitHub; the ones with a release download in one click.",
        "download": "Download",
        "source": "Source code",
        "page": "Project page",
        "about": "About",
        "about_p": ("Hi, I'm Xyron. I publish on GitHub as <b>Xyronb1</b>. I write the programs that make my everyday work "
                    "easier and release the finished ones as open source. Found a bug or have an idea? Open an issue on "
                    "the project's GitHub page."),
        "footer": "This site is hosted on GitHub Pages.",
        "site_src": "Site source",
        "nf_title": "Page not found",
        "nf_p": "The page you are looking for is not here. All projects are on the home page.",
        "nf_home": "Back to home",
        "img_alt": "{} screenshot",
    },
}

ICON_GH = ('<svg viewBox="0 0 16 16" aria-hidden="true"><path d="M8 0C3.58 0 0 3.58 0 8c0 3.54 2.29 6.53 5.47 7.59.4.07.55-.17.55-.38'
           ' 0-.19-.01-.82-.01-1.49-2.01.37-2.53-.49-2.69-.94-.09-.23-.48-.94-.82-1.13-.28-.15-.68-.52-.01-.53.63-.01 1.08.58 1.23.82'
           '.72 1.21 1.87.87 2.33.66.07-.52.28-.87.51-1.07-1.78-.2-3.64-.89-3.64-3.95 0-.87.31-1.59.82-2.15-.08-.2-.36-1.02.08-2.12 0 0'
           ' .67-.21 2.2.82.64-.18 1.32-.27 2-.27.68 0 1.36.09 2 .27 1.53-1.04 2.2-.82 2.2-.82.44 1.1.16 1.92.08 2.12.51.56.82 1.27.82'
           ' 2.15 0 3.07-1.87 3.75-3.65 3.95.29.25.54.73.54 1.48 0 1.07-.01 1.93-.01 2.2 0 .21.15.46.55.38A8.013 8.013 0 0016 8c0-4.42'
           '-3.58-8-8-8z"/></svg>')
ICON_DL = '<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M11 3h2v9.6l3.3-3.3 1.4 1.4L12 16.4 6.3 10.7l1.4-1.4L11 12.6zM5 19h14v2H5z"/></svg>'
ICON_LINK = ('<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M14 3h7v7h-2V6.4l-8.3 8.3-1.4-1.4L17.6 5H14zM5 5h6v2H7v10h10v-4h2v6H5z"/>'
             '</svg>')

e = html.escape


def image_size(path: pathlib.Path) -> tuple[int, int]:
    """Gorselin piksel boyutu (yerlesim kaymasini onlemek icin width/height)."""
    if path.suffix == ".svg":
        m = re.search(r'viewBox="0 0 ([\d.]+) ([\d.]+)"', path.read_text(encoding="utf-8"))
        if not m:
            raise ValueError("SVG'de viewBox yok: %s" % path.name)
        return int(float(m.group(1))), int(float(m.group(2)))
    from PIL import Image  # sadece raster gorsel varsa gerekir
    with Image.open(path) as im:
        return im.size


def platform_label(p: str, lang: str) -> str:
    """'Tarayıcı|Browser' gibi iki dilli etiketten dogru dili secer."""
    parts = p.split("|")
    return parts[1] if lang == "en" and len(parts) > 1 else parts[0]


def head(data: dict, lang: str, path: str, title: str, desc: str, extra: str = "", noindex: bool = False) -> str:
    site = data["site"]
    t = TEXT[lang]
    alt = "" if noindex else (
        '<link rel="canonical" href="{s}{p}">\n'
        '<link rel="alternate" hreflang="tr" href="{s}/">\n'
        '<link rel="alternate" hreflang="en" href="{s}/en/">\n'
        '<link rel="alternate" hreflang="x-default" href="{s}/">\n').format(s=site, p=path)
    robots = '<meta name="robots" content="noindex">\n' if noindex else ""
    return (
        '<!DOCTYPE html>\n<html lang="{hl}">\n<head>\n<meta charset="utf-8">\n'
        '<meta name="viewport" content="width=device-width, initial-scale=1">\n'
        "<title>{title}</title>\n"
        '<meta name="description" content="{desc}">\n{robots}{alt}'
        '<meta name="author" content="Xyron">\n'
        '<meta name="theme-color" content="#0b0c14">\n'
        '<meta property="og:type" content="website">\n'
        '<meta property="og:title" content="{title}">\n'
        '<meta property="og:description" content="{desc}">\n'
        '<meta property="og:url" content="{site}{path}">\n'
        '<meta property="og:image" content="{site}/assets/og.png">\n'
        '<meta property="og:locale" content="{loc}">\n'
        '<meta name="twitter:card" content="summary_large_image">\n'
        '<link rel="icon" href="/assets/favicon.svg" type="image/svg+xml">\n'
        '<link rel="stylesheet" href="/assets/style.css">\n{extra}</head>\n'
    ).format(hl=t["html_lang"], title=e(title), desc=e(desc), robots=robots, alt=alt, site=site, path=path,
             loc="tr_TR" if lang == "tr" else "en_US", extra=extra)


def topbar(lang: str) -> str:
    tr_cur = ' aria-current="page"' if lang == "tr" else ""
    en_cur = ' aria-current="page"' if lang == "en" else ""
    home = "/" if lang == "tr" else "/en/"
    return ('<header class="wrap top"><a class="brand" href="{h}"><img src="/assets/favicon.svg" alt="" width="26" height="26">Xyron</a>'
            '<nav class="lang" aria-label="Dil / Language"><a href="/" hreflang="tr" lang="tr"{t}>TR</a>'
            '<a href="/en/" hreflang="en" lang="en"{n}>EN</a></nav></header>\n').format(h=home, t=tr_cur, n=en_cur)


def footer(data: dict, lang: str) -> str:
    t = TEXT[lang]
    year = datetime.date.today().year
    return ('<footer class="wrap"><span>© {y} Xyron · {f}</span><span><a href="https://github.com/{o}">GitHub</a> · '
            '<a href="https://github.com/{o}/{lo}.github.io">{s}</a></span></footer>\n').format(
        y=year, f=e(t["footer"]), o=data["owner"], lo=data["owner"].lower(), s=e(t["site_src"]))


def card(data: dict, p: dict, lang: str) -> str:
    t = TEXT[lang]
    owner = data["owner"]
    repo_url = "https://github.com/%s/%s" % (owner, p["repo"])
    img = IMG_DIR / p["image"]
    if not img.is_file():
        raise FileNotFoundError("Gorsel yok: %s" % img)
    w, h = image_size(img)
    pos = ' style="object-position:%s"' % e(p["image_pos"]) if p.get("image_pos") else ""
    chips = "".join('<span class="chip">%s</span>' % e(platform_label(x, lang)) for x in p["platforms"])
    chips += '<span class="chip lang-chip">%s</span>' % e(p["language"])
    actions = []
    if p.get("release"):
        actions.append('<a class="btn primary" href="%s/releases/latest">%s%s</a>' % (repo_url, ICON_DL, e(t["download"])))
    actions.append('<a class="btn" href="%s">%s%s</a>' % (repo_url, ICON_GH, e(t["source"])))
    if p.get("page"):
        actions.append('<a class="btn" href="%s">%s%s</a>' % (e(p["page"]), ICON_LINK, e(t["page"])))
    return (
        '<article class="card" id="{id}">\n'
        '  <a class="shot" href="{url}" tabindex="-1" aria-hidden="true"><img src="/assets/projects/{img}" width="{w}" height="{h}"'
        ' alt="{alt}" loading="lazy" decoding="async"{pos}></a>\n'
        '  <div class="body"><h3><a href="{url}">{title}</a></h3><div class="chips">{chips}</div>\n'
        "  <p>{desc}</p>\n  <div class=\"actions\">{actions}</div></div>\n</article>\n"
    ).format(id=e(p["repo"].lower()), url=repo_url, img=e(p["image"]), w=w, h=h, alt=e(t["img_alt"].format(p["title"])),
             pos=pos, title=e(p["title"]), chips=chips, desc=e(p[lang]), actions="".join(actions))


def json_ld(data: dict, lang: str) -> str:
    owner, site = data["owner"], data["site"]
    person = {"@type": "Person", "@id": site + "/#person", "name": data["name"], "alternateName": owner,
              "url": site + "/", "image": site + "/assets/avatar.png", "sameAs": ["https://github.com/" + owner]}
    items = []
    for i, p in enumerate(data["projects"], 1):
        items.append({"@type": "ListItem", "position": i, "item": {
            "@type": "SoftwareSourceCode", "name": p["title"], "description": p[lang],
            "codeRepository": "https://github.com/%s/%s" % (owner, p["repo"]),
            "programmingLanguage": [x.strip() for x in p["language"].split("·")],
            "author": {"@id": site + "/#person"}}})
    doc = {"@context": "https://schema.org", "@graph": [
        person,
        {"@type": "WebSite", "@id": site + "/#site", "url": site + "/", "name": "Xyron", "inLanguage": lang,
         "author": {"@id": site + "/#person"}},
        {"@type": "ItemList", "name": TEXT[lang]["projects"], "itemListElement": items}]}
    # </script> kacisi: JSON icinde "<" kalmasin
    body = json.dumps(doc, ensure_ascii=False, indent=1).replace("<", "\\u003c")
    return '<script type="application/ld+json">\n%s\n</script>\n' % body


def page(data: dict, lang: str) -> str:
    t = TEXT[lang]
    path = "/" if lang == "tr" else "/en/"
    n = len(data["projects"])
    facts = "".join("<span>%s</span>" % f.format(n=n) for f in t["facts"])
    cards = "".join(card(data, p, lang) for p in data["projects"])
    top = head(data, lang, path, t["title"], t["desc"], extra=json_ld(data, lang)) + "<body>\n" + topbar(lang)
    return top + (
        '<main>\n<section class="wrap hero">\n'
        '<img class="avatar" src="/assets/avatar.png" width="132" height="132" alt="Xyron">\n'
        '<div><h1><span class="grad">Xyron</span></h1><div class="handle">{handle}</div>\n'
        '<p class="lead">{lead}</p>\n<div class="facts">{facts}</div>\n'
        '<div class="cta"><a class="btn primary" href="#projeler">{see}</a>'
        '<a class="btn" href="https://github.com/{o}" rel="me">{gh}{github}</a></div></div>\n</section>\n'
        '<section class="wrap" id="projeler" aria-labelledby="h-projects">\n'
        '<h2 id="h-projects">{projects}</h2><p class="section-sub">{sub}</p>\n<div class="grid">\n{cards}</div>\n</section>\n'
        '<section class="wrap"><div class="about"><h2>{about}</h2><p>{about_p}</p></div></section>\n'
        "</main>\n"
    ).format(handle=e(t["handle"]), lead=e(t["lead"]), facts=facts, see=e(t["see"]), o=data["owner"], gh=ICON_GH,
             github=e(t["github"]), projects=e(t["projects"]), sub=e(t["projects_sub"]), cards=cards,
             about=e(t["about"]), about_p=t["about_p"]) + footer(data, lang) + "</body>\n</html>\n"


def not_found(data: dict) -> str:
    tr, en = TEXT["tr"], TEXT["en"]
    top = head(data, "tr", "/404.html", tr["nf_title"] + " | Xyron", tr["nf_p"], noindex=True) + "<body>\n" + topbar("tr")
    return top + ('<main class="wrap notfound"><h1><span class="grad">404</span></h1>\n'
            '<h2>{a}</h2><p>{b}</p><p lang="en">{c}</p>\n'
            '<div class="cta" style="justify-content:center"><a class="btn primary" href="/">{d}</a>'
            '<a class="btn" href="/en/" lang="en">{f}</a></div></main>\n'
            ).format(a=e(tr["nf_title"]), b=e(tr["nf_p"]), c=e(en["nf_p"]), d=e(tr["nf_home"]), f=e(en["nf_home"])) \
        + footer(data, "tr") + "</body>\n</html>\n"


def sitemap(data: dict) -> str:
    site = data["site"]
    today = datetime.date.today().isoformat()
    urls = []
    for path in ("/", "/en/"):
        urls.append(
            "  <url>\n    <loc>{s}{p}</loc>\n    <lastmod>{d}</lastmod>\n"
            '    <xhtml:link rel="alternate" hreflang="tr" href="{s}/"/>\n'
            '    <xhtml:link rel="alternate" hreflang="en" href="{s}/en/"/>\n  </url>'.format(s=site, p=path, d=today))
    for p in data["projects"]:
        if p.get("page", "").startswith(site + "/"):
            urls.append("  <url>\n    <loc>%s</loc>\n  </url>" % e(p["page"]))
    return ('<?xml version="1.0" encoding="UTF-8"?>\n'
            '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9" xmlns:xhtml="http://www.w3.org/1999/xhtml">\n'
            + "\n".join(urls) + "\n</urlset>\n")


def write(rel: str, text: str) -> None:
    out = ROOT / rel
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(text, encoding="utf-8", newline="\n")
    print("  %-16s %6d bayt" % (rel, out.stat().st_size))


def main() -> int:
    try:
        data = json.loads((ROOT / "projects.json").read_text(encoding="utf-8"))
        for p in data["projects"]:
            for key in ("repo", "title", "image", "platforms", "language", "tr", "en"):
                if key not in p:
                    raise KeyError("%s: '%s' alani eksik" % (p.get("repo", "?"), key))
        files = {
            "index.html": page(data, "tr"),
            "en/index.html": page(data, "en"),
            "404.html": not_found(data),
            "sitemap.xml": sitemap(data),
            "robots.txt": "User-agent: *\nAllow: /\n\nSitemap: %s/sitemap.xml\n" % data["site"],
            ".nojekyll": "",
        }
    except (OSError, ValueError, KeyError) as err:
        print("Hata: %s" % err, file=sys.stderr)
        return 1
    print("Uretildi:")
    for rel, text in files.items():
        write(rel, text)
    return 0


if __name__ == "__main__":
    sys.exit(main())
