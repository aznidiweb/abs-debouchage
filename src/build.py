# -*- coding: utf-8 -*-
"""
Générateur du site ABS Débouchage.
Usage :  python3 src/build.py      → régénère tout le dossier public/
"""
from urllib.parse import quote
import re
import json, os, shutil, html, datetime
from content import *

ROOT = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(os.path.dirname(ROOT), "public")
TODAY = datetime.date.today().isoformat()
import hashlib

# 20/12/2026 : refonte noir et blanc. Toutes les couleurs de la feuille de style passent en gris
# (luminance conservée) ; les couleurs vives et foncées (ancien bleu de marque) deviennent presque noires.
# Seul le rouge des alertes et des erreurs est gardé.
import colorsys as _cs
def _mono_rgb(r, g, b):
    h, l, sat = _cs.rgb_to_hls(r / 255, g / 255, b / 255)
    if sat > .45 and (h < .04 or h > .95) and l < .7:
        return r, g, b                      # rouge d'alerte gardé
    y = .2126 * r + .7152 * g + .0722 * b
    if sat > .45 and y < 140:
        y = y * .22                         # accents foncés -> quasi noir
    y = int(round(max(0, min(255, y))))
    return y, y, y
def mono_css(css):
    def hx(m):
        v = m.group(1)
        if len(v) == 3: v = "".join(c * 2 for c in v)
        r, g, b = (int(v[i:i + 2], 16) for i in (0, 2, 4))
        return "#%02x%02x%02x" % _mono_rgb(r, g, b)
    css = re.sub(r'#([0-9a-fA-F]{6}|[0-9a-fA-F]{3})\b(?![0-9a-fA-F])', hx, css)
    def rg(m):
        r, g, b = (int(float(x)) for x in m.group(2, 3, 4))
        r, g, b = _mono_rgb(r, g, b)
        return f"{m.group(1)}({r},{g},{b}{m.group(5)})"
    return re.sub(r'(rgba?)\(\s*([\d.]+)\s*,\s*([\d.]+)\s*,\s*([\d.]+)\s*((?:,\s*[\d.]+\s*)?)\)', rg, css)
from scenes import scene, scene_mini
from house import house_svg
from beforeafter import compare_html
VERSION = hashlib.md5((open(os.path.join(ROOT,"assets","styles.css"),"rb").read()+open(os.path.join(ROOT,"assets","app.js"),"rb").read()+open(os.path.join(ROOT,"assets","hero-pipe.js"),"rb").read()+open(os.path.join(ROOT,"assets","fx.js"),"rb").read()+open(os.path.join(ROOT,"assets","refonte.css"),"rb").read()+open(os.path.join(ROOT,"scenes.py"),"rb").read()+open(os.path.join(ROOT,"house.py"),"rb").read()+open(os.path.join(ROOT,"beforeafter.py"),"rb").read())).hexdigest()[:10]
e = html.escape

# ---------------------------------------------------------------- icônes SVG
P = {
 "instagram": '<rect x="3" y="3" width="18" height="18" rx="5"/><circle cx="12" cy="12" r="4"/><circle cx="17.5" cy="6.5" r="1" fill="currentColor" stroke="none"/>',
 "facebook": '<path d="M15 3h-2.5A3.5 3.5 0 0 0 9 6.5V10H6.5v3.5H9V21h3.5v-7.5H15l.5-3.5h-3V7a1 1 0 0 1 1-1H15z"/>',
 "tiktok": '<path d="M14 3v11.5a3.5 3.5 0 1 1-3-3.46"/><path d="M14 3c.4 2.6 2.2 4.4 5 4.6"/>',
 "smell": '<path d="M8 20c-2-2.5 2-4.5 0-7s2-4.5 0-7"/><path d="M12.5 20c-2-2.5 2-4.5 0-7s2-4.5 0-7"/><path d="M17 20c-2-2.5 2-4.5 0-7s2-4.5 0-7"/>',
 "phone": '<path d="M22 16.92v3a2 2 0 0 1-2.18 2 19.79 19.79 0 0 1-8.63-3.07 19.5 19.5 0 0 1-6-6 19.79 19.79 0 0 1-3.07-8.67A2 2 0 0 1 4.11 2h3a2 2 0 0 1 2 1.72c.13.96.36 1.9.7 2.81a2 2 0 0 1-.45 2.11L8.09 9.91a16 16 0 0 0 6 6l1.27-1.27a2 2 0 0 1 2.11-.45c.91.34 1.85.57 2.81.7A2 2 0 0 1 22 16.92z"/>',
 "check": '<path d="M20 6 9 17l-5-5"/>',
 "clock": '<circle cx="12" cy="12" r="10"/><path d="M12 6v6l4 2"/>',
 "shield": '<path d="M12 22s8-4 8-10V5l-8-3-8 3v7c0 6 8 10 8 10z"/><path d="m9 12 2 2 4-4"/>',
 "file": '<path d="M14 2H6a2 2 0 0 0-2 2v16a2 2 0 0 0 2 2h12a2 2 0 0 0 2-2V8z"/><path d="M14 2v6h6M16 13H8M16 17H8M10 9H8"/>',
 "euro": '<path d="M4 10h12M4 14h9"/><path d="M19 6a7.7 7.7 0 0 0-5.2-2A7.9 7.9 0 0 0 6 12c0 4.4 3.5 8 7.8 8 2 0 3.8-.8 5.2-2"/>',
 "gauge": '<path d="m12 14 4-4"/><path d="M3.34 19a10 10 0 1 1 17.32 0"/>',
 "camera": '<path d="m22 8-6 4 6 4V8z"/><rect x="2" y="6" width="14" height="12" rx="2"/>',
 "toilet": '<path d="M6 3h7v8H6z"/><path d="M4 11h16c0 3.3-2.7 6-6 6h-4c-3.3 0-6-2.7-6-6z"/><path d="m9 17-1 4h8l-1-4"/>',
 "sanibroyeur": '<path d="M4 3h6v8H4z"/><path d="M2 11h13c0 3-2.2 5.5-5 5.5H7.5C4.6 16.5 2 14 2 11z"/><path d="m6 16.5-1 4.5h7l-1-4.5"/><path d="m19 3-2.5 4h4L18 11"/>',
 "sink": '<path d="M12 3v5M12 3h4"/><path d="M3 10h18"/><path d="M5 10v2a5 5 0 0 0 5 5h4a5 5 0 0 0 5-5v-2"/><path d="M12 17v4"/>',
 "basin": '<path d="M9 4h3v5"/><path d="M3 9h18v1a7 7 0 0 1-7 7h-4a7 7 0 0 1-7-7z"/><path d="M12 17v4"/>',
 "shower": '<path d="m4 4 2.5 2.5"/><path d="M13.5 6.5a4.95 4.95 0 0 0-7 7"/><path d="M15 5 5 15"/><path d="M14 17v.01M10 16v.01M13 13v.01M16 10v.01M11 20v.01M17 14v.01M20 11v.01"/>',
 "bath": '<path d="M9 6 6.5 3.5a1.5 1.5 0 0 0-1-.5C4.68 3 4 3.68 4 4.5V17a2 2 0 0 0 2 2h12a2 2 0 0 0 2-2v-5"/><path d="M10 5 8 7M2 12h20M7 19v2M17 19v2"/>',
 "wrench": '<path d="M14.7 6.3a1 1 0 0 0 0 1.4l1.6 1.6a1 1 0 0 0 1.4 0l3.77-3.77a6 6 0 0 1-7.94 7.94l-6.91 6.91a2.12 2.12 0 0 1-3-3l6.91-6.91a6 6 0 0 1 7.94-7.94l-3.76 3.76z"/>',
 "pipes": '<path d="M2 6h8a4 4 0 0 1 4 4v11"/><path d="M2 10h6a2 2 0 0 1 2 2v9"/><path d="M18 3v6M22 3v6M16 9h8"/>',
 "manhole": '<circle cx="12" cy="12" r="9"/><path d="M7 9h10M6 12h12M7 15h10"/>',
 "drain": '<rect x="4" y="4" width="16" height="16" rx="3"/><path d="M8.5 8v8M12 8v8M15.5 8v8"/>',
 "arrow": '<path d="M5 12h14M12 5l7 7-7 7"/>',
 "search": '<circle cx="11" cy="11" r="7"/><path d="m20 20-3.5-3.5"/>',
 "chev": '<path d="m6 9 6 6 6-6"/>',
 "plus": '<path d="M12 5v14M5 12h14"/>',
 "alert": '<path d="m21.73 18-8-14a2 2 0 0 0-3.48 0l-8 14A2 2 0 0 0 4 21h16a2 2 0 0 0 1.73-3"/><path d="M12 9v4M12 17h.01"/>',
 "pin": '<path d="M20 10c0 6-8 12-8 12s-8-6-8-12a8 8 0 0 1 16 0z"/><circle cx="12" cy="10" r="3"/>',
 "mail": '<rect x="2" y="4" width="20" height="16" rx="2"/><path d="m22 7-10 6L2 7"/>',
 "zap": '<path d="M13 2 3 14h9l-1 8 10-12h-9l1-8z"/>',
 "menu": '<path d="M4 6h16M4 12h16M4 18h16"/>',
 "help": '<circle cx="12" cy="12" r="10"/><path d="M9.1 9a3 3 0 0 1 5.8 1c0 2-3 3-3 3M12 17h.01"/>',
 "chevlr": '<path d="m9 6-6 6 6 6M15 6l6 6-6 6"/>',
 "chevr": '<path d="m9 6 6 6-6 6"/>',
 "chevl": '<path d="m15 6-6 6 6 6"/>',
 "pause": '<path d="M9 5v14M15 5v14"/>',
 "play": '<path d="m7 4 13 8-13 8z"/>',
 "truck": '<path d="M10 17h4V5H2v12h3"/><path d="M20 17h2v-3.34a4 4 0 0 0-1.17-2.83L19 9h-5"/><path d="M14 17h1"/><circle cx="7.5" cy="17.5" r="2.5"/><circle cx="17.5" cy="17.5" r="2.5"/>',
}
WA_PATH = '<path d="M17.47 14.38c-.3-.15-1.75-.86-2.02-.96-.27-.1-.47-.15-.67.15-.2.3-.77.96-.94 1.16-.17.2-.35.22-.64.07-.3-.15-1.25-.46-2.38-1.47-.88-.78-1.48-1.75-1.65-2.05-.17-.3-.02-.46.13-.6.13-.14.3-.35.45-.52.15-.18.2-.3.3-.5.1-.2.05-.37-.03-.52-.07-.15-.67-1.61-.92-2.2-.24-.58-.49-.5-.67-.51h-.57c-.2 0-.52.07-.8.37-.27.3-1.04 1.02-1.04 2.48s1.07 2.88 1.21 3.08c.15.2 2.1 3.2 5.08 4.49.71.3 1.26.49 1.7.63.71.22 1.36.19 1.87.12.57-.09 1.75-.72 2-1.41.25-.7.25-1.29.17-1.41-.07-.13-.27-.2-.57-.35zM12.05 21.8a9.87 9.87 0 0 1-5.03-1.38l-.36-.21-3.74.98 1-3.65-.24-.37a9.86 9.86 0 0 1-1.51-5.26c0-5.45 4.44-9.88 9.89-9.88 2.64 0 5.12 1.03 6.99 2.9a9.82 9.82 0 0 1 2.89 6.99c0 5.45-4.43 9.88-9.89 9.88zm8.41-18.3A11.82 11.82 0 0 0 12.05 0C5.5 0 .16 5.34.16 11.89c0 2.1.55 4.14 1.59 5.95L.06 24l6.3-1.65a11.88 11.88 0 0 0 5.68 1.45h.01c6.55 0 11.89-5.34 11.89-11.89 0-3.18-1.24-6.16-3.48-8.41z"/>'

def ico(name, cls=""):
    if name == "wa":
        return f'<svg class="ico ico-fill {cls}" viewBox="0 0 24 24" aria-hidden="true">{WA_PATH}</svg>'
    return f'<svg class="ico {cls}" viewBox="0 0 24 24" aria-hidden="true">{P[name]}</svg>'

LOGO = '''<svg viewBox="0 0 48 48" aria-hidden="true"><rect width="48" height="48" rx="10" fill="#0b1726"/><path d="M24 9.5c5.6 6.6 9.4 11.8 9.4 17a9.4 9.4 0 0 1-18.8 0c0-5.2 3.8-10.4 9.4-17z" fill="#fff"/><path d="M19.6 27.4a4.7 4.7 0 0 0 4.6 4.4" stroke="#0b1726" stroke-width="2.4" fill="none" stroke-linecap="round"/><rect x="14" y="38" width="20" height="3" rx="1.5" fill="#1156c7"/></svg>'''

# ---------------------------------------------------------------- URLs
def url(lang, page=""):
    """page: '' pour l'accueil, sinon slug sans extension"""
    base = "/" if lang == "fr" else "/nl/"
    return base + page

def abs_url(lang, page=""):
    return SITE_URL + url(lang, page)

def svc_by_id(i):
    return next(s for s in SERVICES if s["id"] == i)

# ---------------------------------------------------------------- blocs communs
def btn_call(L, cls="btn-lg", label=None):
    return f'<a class="btn btn-call {cls}" href="tel:{PHONE_TEL}">{ico("phone")}<span>{label or UI[L]["call_now"]}</span></a>'

def btn_wa(L, cls="btn-lg", href="#devis", label=None):
    return f'<a class="btn btn-wa {cls}" href="{href}">{ico("wa")}<span>{label or UI[L]["wa_quote"]}</span></a>'

def header(L, alt_url, current=""):
    u = UI[L]
    items = "".join(
        f'<a href="{url(L, s["slug"][L])}"><span class="tile tile-blue">{ico(s["icon"])}</span><span>{e(s[L]["name"])}</span></a>'
        for s in SERVICES)
    # 20/12 : interrupteur FR/NL (il s'écrase quand on appuie, puis bascule) ; sans script, c'est un lien normal
    lang_sw = (f'<a class="lang-sw" href="{alt_url}" hreflang="{u["other"]}" lang="{u["other"]}" data-lsw aria-label="{"Nederlandse versie" if L == "fr" else "Version française"}"><span class="ls-t" aria-hidden="true"></span><span class="ls-a{" on" if L == "fr" else ""}">FR</span><span class="ls-b{" on" if L == "nl" else ""}">NL</span></a>')
    hs_ph = "Votre commune ?" if L == "fr" else "Uw gemeente?"
    hsearch = (f'<div class="hsearch" data-hsearch data-home="{url(L)}"><div class="hs-box">'
               f'<button type="button" class="hs-ico" aria-label="{"Vérifier ma commune" if L == "fr" else "Mijn gemeente controleren"}" aria-expanded="false"><svg viewBox="0 0 44 44" fill="none" stroke="currentColor" stroke-width="2.4" aria-hidden="true"><circle cx="20" cy="20" r="7.5"/></svg></button>'
               f'<span class="hs-handle" aria-hidden="true"></span>'
               f'<form class="hs-form" role="search"><input type="search" name="q" placeholder="{hs_ph}" aria-label="{hs_ph}" enterkeyhint="go" autocomplete="address-level2"></form>'
               f'<button type="button" class="hs-x" aria-label="{"Fermer" if L == "fr" else "Sluiten"}"><svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.2" stroke-linecap="round" aria-hidden="true"><path d="M6 6l12 12M18 6 6 18"/></svg></button>'
               f'</div></div>')
    def cur(k): return ' aria-current="page"' if current == k else ""
    return f'''<a class="skip" href="#main">{"Aller au contenu" if L=="fr" else "Naar de inhoud"}</a>
<div class="topbar"><div class="wrap">
 <div class="live"><span class="pulse" aria-hidden="true"></span><span class="hide-sm">{e(u["top"])}</span><span class="show-sm">{"7j/7 · 6h–21h" if L=="fr" else "7/7 · 6–21 uur"}</span><b class="hide-sm">· {PHONE_DISPLAY}</b></div>
 <nav class="lang" aria-label="Langue / Taal">{lang_sw}</nav>
</div></div>
<header class="header"><div class="wrap">
 <a class="brand" href="{url(L)}" aria-label="{BRAND} – {u["home"]}">{LOGO}<span><span class="brand-name">ABS Débouchage</span><span class="brand-sub">{"&amp; Plomberie · 7j/7" if L=="fr" else "&amp; Loodgieterij · 7/7"}</span></span></a>
 <nav class="nav" id="nav" aria-label="Navigation">
  <div class="dd"><button type="button" aria-expanded="false" aria-haspopup="true">{u["nav_services"]} {ico("chev")}</button><div class="dd-menu">{items}</div></div>
  <a href="{url(L)}#zones">{u["nav_zones"]}</a>
  <a href="{url(L, u["about_slug"])}"{cur("about")}>{u["nav_about"]}</a>
  <a href="{url(L, u["contact_slug"])}"{cur("contact")}>{u["nav_contact"]}</a>
  <a class="lang-m" href="{alt_url}" hreflang="{u["other"]}">{"Nederlands" if L=="fr" else "Français"}</a>
 </nav>
 <a class="btn btn-call head-call" href="tel:{PHONE_TEL}" aria-label="{u["call"]} {PHONE_DISPLAY}">{ico("phone")}<span>{PHONE_DISPLAY}</span></a>
 <button class="burger" type="button" aria-label="{u["menu"]}" aria-controls="nav" aria-expanded="false">{ico("menu")}</button>
</div></header>'''

def footer(L):
    u = UI[L]
    svc_links = "".join(f'<li><a href="{url(L, s["slug"][L])}">{e(s[L]["name"])}</a></li>' for s in SERVICES[:6])
    svc_links2 = "".join(f'<li><a href="{url(L, s["slug"][L])}">{e(s[L]["name"])}</a></li>' for s in SERVICES[6:])
    return f'''<footer class="footer"><div class="wrap">
 <div class="footer-grid">
  <div>
   <a class="brand" href="{url(L)}">{LOGO}<span><span class="brand-name">ABS Débouchage</span><span class="brand-sub">{e(u["brand_sub"])}</span></span></a>
   <p>{e(u["foot_about"])}</p>
   <a class="phone" href="tel:{PHONE_TEL}">{ico("phone")}{PHONE_DISPLAY}</a>
  </div>
  <div><h2 class="fh">{u["foot_services"]}</h2><ul>{svc_links}</ul></div>
  <div><h4>&nbsp;</h4><ul>{svc_links2}<li><a href="{url(L, u["about_slug"])}">{u["nav_about"]}</a></li><li><a href="{url(L, u["contact_slug"])}">{u["nav_contact"]}</a></li></ul></div>
  <div><h2 class="fh">{u["foot_info"]}</h2><ul>
   <li>{u["foot_hours"]}</li>
   <li>{LEGAL_NAME}</li>
   <li>{STREET}, {POSTCODE} {CITY[L]}</li>
   <li>{u["vat"]} : {VAT}</li>
   <li>{u["insured"]}</li>
  </ul></div>
 </div>
 <div class="legal"><span>© {datetime.date.today().year} {BRAND} · {u["rights"]} · {TX[L]["photo_credit"]}</span><a href="{url(L, u["privacy_slug"])}">{u["privacy"]}</a></div>
</div></footer>
<div class="mbar">{btn_call(L, "", u["call"])}{btn_wa(L, "", "#devis", "WhatsApp")}</div>'''

def quote_form(L, preselect=None, compact=False):
    u = UI[L]
    wa = dict(u["wa"]); wa["num"] = WHATSAPP
    choices = [s for s in SERVICES if s["id"] in ("wc", "evier", "douche", "baignoire", "lavabo", "egout", "siphon")]
    if preselect and preselect not in [c["id"] for c in choices]:
        choices = [svc_by_id(preselect)] + choices[:6]
    opts = "".join(
        f'<label class="opt"><input type="radio" name="prob" value="{c["id"]}" data-label="{e(c[L]["name"])}"{" checked" if c["id"]==preselect else ""}><span>{ico(c["icon"])}{e(c[L]["name"])}</span></label>'
        for c in choices)
    opts += f'<label class="opt"><input type="radio" name="prob" value="autre" data-label="{u["other_pb"]}"><span>{ico("help")}{u["other_pb"]}</span></label>'
    urg = "".join(
        f'<label class="opt"><input type="radio" name="urg" value="{k}"{" checked" if k=="now" else ""}><span>{ico(i)}{u["u"][k]}</span></label>'
        for k, i in (("now", "zap"), ("today", "clock"), ("plan", "file")))
    return f'''<form class="qf reveal" data-wa='{e(json.dumps(wa, ensure_ascii=False), quote=True)}' novalidate>
 <fieldset><legend><span>1</span>{u["f_prob"]}</legend><div class="opts">{opts}</div></fieldset>
 <fieldset><legend><span>2</span>{u["f_urg"]}</legend><div class="opts opts-row">{urg}</div></fieldset>
 <div class="grid2">
  <div><label class="lbl" for="where-{L}{preselect or ''}"><span>3</span>{u["f_where"]}</label><input type="text" id="where-{L}{preselect or ''}" name="where" autocomplete="address-level2" placeholder="{e(u["ph_where"])}"></div>
  <div><label class="lbl" for="name-{L}{preselect or ''}">{u["f_name"]}</label><input type="text" id="name-{L}{preselect or ''}" name="name" autocomplete="given-name" placeholder="{e(u["ph_name"])}"></div>
 </div>
 <label class="lbl" for="det-{L}{preselect or ''}"><span>4</span>{u["f_desc"]}</label>
 <textarea id="det-{L}{preselect or ''}" name="det" placeholder="{e(u["ph_desc"])}"></textarea>
 <p class="err" role="alert">{ico("alert")}{u["err"]}</p>
 <button class="btn btn-wa btn-lg btn-block" type="submit">{ico("wa")}<span>{u["send"]}</span></button>
 <p class="note">{u["note"]}</p>
</form>'''

def faq_html(items):
    return '<div class="faq">' + "".join(
        f'<details class="reveal"><summary>{e(q)}{ico("plus")}</summary><p>{e(a)}</p></details>' for q, a in items) + '</div>'

def faq_schema(items):
    return {"@context": "https://schema.org", "@type": "FAQPage",
            "mainEntity": [{"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": a}} for q, a in items]}

def business_schema(L):
    return {
        "@context": "https://schema.org", "@type": ["LocalBusiness", "Plumber", "EmergencyService"], "@id": SITE_URL + "/#business",
        "name": BRAND, "alternateName": ["AbsDebouchage", "ABS Debouchage", "absdebouchage.be"], "url": SITE_URL + "/", "telephone": PHONE_TEL, "email": EMAIL, "sameAs": [u_ for k_, n_, u_ in SOCIAL if u_] + [GBP_MAPS_URL], "hasMap": GBP_MAPS_URL,
        "vatID": VAT_RAW, "image": SITE_URL + "/assets/og.png", "logo": SITE_URL + "/assets/logo.png",
        "priceRange": "€€", "currenciesAccepted": "EUR",
        "legalName": LEGAL_NAME,
        "address": {"@type": "PostalAddress", "streetAddress": STREET, "postalCode": POSTCODE, "addressLocality": CITY[L], "addressRegion": "Bruxelles-Capitale" if L=="fr" else "Brussels Hoofdstedelijk Gewest", "addressCountry": "BE"},
        "openingHoursSpecification": [{"@type": "OpeningHoursSpecification",
            "dayOfWeek": ["Monday","Tuesday","Wednesday","Thursday","Friday","Saturday","Sunday"], "opens": "06:00", "closes": "21:00"}],
        "areaServed": [{"@type": "Country", "name": "Belgique" if L=="fr" else "België"}] + [{"@type": "City", "name": c[0] if L == "fr" else c[1]} for c in COMMUNES] + [{"@type": "AdministrativeArea", "name": n[0] if L == "fr" else n[1]} for n in (("Bruxelles-Capitale", "Brussels Hoofdstedelijk Gewest"), ("Wallonie", "Wallonië"), ("Flandre", "Vlaanderen"))],
        "knowsLanguage": ["fr", "nl"],
        "slogan": "Débouchage 7j/7 de 6h à 21h à Bruxelles, en Wallonie et en Flandre" if L == "fr" else "Ontstopping 7/7 van 6 tot 21 uur in Brussel, Vlaanderen en Wallonië",
        "knowsAbout": [s[L]["name"] for s in SERVICES],
        "hasOfferCatalog": {"@type": "OfferCatalog", "name": "Services" if L == "fr" else "Diensten",
            "itemListElement": [{"@type": "Offer", "itemOffered": {"@type": "Service", "name": s[L]["name"], "url": abs_url(L, s["slug"][L])}} for s in SERVICES]},
    }

def crumbs_schema(items):
    return {"@context": "https://schema.org", "@type": "BreadcrumbList",
            "itemListElement": [{"@type": "ListItem", "position": i+1, "name": n, "item": u} for i, (n, u) in enumerate(items)]}

URG = {
 "fr": {"btn": "Ça déborde ? Les 3 gestes à faire maintenant", "title": "Ça déborde ? Faites ces 3 gestes",
        "lead": "En attendant le technicien, ces gestes limitent les dégâts.",
        "steps": [("valve", "Coupez l'arrivée d'eau", "Fermez le robinet d'arrêt : sous l'évier, derrière le WC ou près du compteur."),
                  ("nowater", "N'utilisez plus d'eau", "Plus de chasse, de lave-linge ni de lave-vaisselle tant que ça ne s'écoule pas."),
                  ("nochem", "Pas de produit chimique", "Les déboucheurs chimiques abîment les tuyaux et sont dangereux en cas d'éclaboussure.")],
        "call": "Appeler un technicien", "close": "Fermer"},
 "nl": {"btn": "Loopt het over? De 3 dingen die je nu doet", "title": "Loopt het over? Doe deze 3 dingen",
        "lead": "In afwachting van de technieker beperken deze stappen de schade.",
        "steps": [("valve", "Sluit de watertoevoer af", "Draai de afsluitkraan dicht: onder de gootsteen, achter het toilet of bij de meter."),
                  ("nowater", "Gebruik geen water meer", "Niet meer spoelen, geen wasmachine of vaatwasser tot het weer wegloopt."),
                  ("nochem", "Geen chemische producten", "Chemische ontstoppers beschadigen de leidingen en zijn gevaarlijk bij spatten.")],
        "call": "Een technieker bellen", "close": "Sluiten"},
}
URG_ART = {
 "valve": '<svg viewBox="0 0 48 48" aria-hidden="true"><rect x="4" y="28" width="40" height="10" rx="3" fill="#9fb0c4"/><rect x="20" y="22" width="8" height="8" fill="#64748b"/><g class="ua-valve"><circle cx="24" cy="16" r="10" fill="none" stroke="#1156c7" stroke-width="3.5"/><path d="M24 6v20M14 16h20" stroke="#1156c7" stroke-width="3" stroke-linecap="round"/></g><circle cx="24" cy="16" r="3" fill="#164f9e"/></svg>',
 "nowater": '<svg viewBox="0 0 48 48" aria-hidden="true"><path class="ua-drop" d="M24 8c6 8 10 13 10 19a10 10 0 0 1-20 0c0-6 4-11 10-19z" fill="#38bdf8"/><circle cx="24" cy="26" r="19" fill="none" stroke="#b91c1c" stroke-width="3.5"/><path d="M11 39 37 13" stroke="#b91c1c" stroke-width="3.5" stroke-linecap="round"/></svg>',
 "nochem": '<svg viewBox="0 0 48 48" aria-hidden="true"><g class="ua-bottle"><rect x="17" y="6" width="14" height="6" rx="2" fill="#64748b"/><path d="M15 14h18v26a4 4 0 0 1-4 4H19a4 4 0 0 1-4-4z" fill="#a3e635"/><rect x="18" y="24" width="12" height="9" rx="2" fill="#fff" opacity=".85"/></g><circle cx="35" cy="35" r="10" fill="#b91c1c"/><path d="M31 31l8 8M39 31l-8 8" stroke="#fff" stroke-width="3" stroke-linecap="round"/></svg>',
}

def urg_btn(L):
    return f'<button type="button" class="urg-btn" data-urg>{ico("alert")}<span>{URG[L]["btn"]}</span>{ico("chevr")}</button>'

def urg_dialog(L):
    T = URG[L]
    steps = "".join(f'<li style="--i:{i}"><span class="urg-art">{URG_ART[k]}</span><span class="urg-n">{i+1}</span><div><h3>{e(a)}</h3><p>{e(b)}</p></div></li>'
                    for i, (k, a, b) in enumerate(T["steps"]))
    return f'''<dialog class="urg" id="urgence" aria-labelledby="urg-t">
 <button type="button" class="urg-x" data-urg-close aria-label="{T["close"]}">{ico("plus")}</button>
 <span class="urg-k">{ico("alert")}{"Urgence" if L=="fr" else "Noodgeval"}</span>
 <h2 id="urg-t">{T["title"]}</h2><p class="urg-lead">{T["lead"]}</p>
 <ol class="urg-steps">{steps}</ol>
 <div class="urg-cta">{btn_call(L, "btn-lg btn-block", T["call"] + " · " + PHONE_DISPLAY)}</div>
</dialog>'''

def gads_phone():
    """Appels depuis le site : pour un visiteur venu d'une annonce, Google remplace le numéro affiché
    par un numéro de renvoi (vers le même 0484) et compte les appels de 60 s et plus.
    Le rappel remplace le texte du numéro et les liens tel:, jamais le lien WhatsApp ni les données structurées."""
    if not (GADS_ID and GADS_PHONE):
        return ""
    return ('gtag("config","' + GADS_ID + '/' + GADS_PHONE + '",{phone_conversion_number:"' + PHONE_DISPLAY + '",'
            'phone_conversion_callback:function(f){if(!f)return;var d=document,t=f.replace(/[^0-9+]/g,""),'
            'w=d.createTreeWalker(d.body,4),n,a=[];while(n=w.nextNode())if(n.nodeValue.indexOf("' + PHONE_DISPLAY + '")>-1){'
            'var p=n.parentNode;if(p&&!/^(SCRIPT|STYLE)$/.test(p.nodeName)&&!(p.closest&&p.closest(\'a[href*="wa.me"]\')))a.push(n);}'
            'a.forEach(function(x){x.nodeValue=x.nodeValue.split("' + PHONE_DISPLAY + '").join(f);});'
            'd.querySelectorAll(\'a[href^="tel:"]\').forEach(function(l){l.setAttribute("href","tel:"+t);});}});')


def gads_head():
    """Balise Google Ads dans le <head>, en mode consentement avancé (tout refusé par défaut)."""
    if not GADS_ID:
        return ""
    return ('\n<script>window.dataLayer=window.dataLayer||[];function gtag(){dataLayer.push(arguments);}'
            'var _c=null;try{_c=localStorage.getItem("abs-consent");}catch(e){}var _g=_c==="1"?"granted":"denied";'
            'gtag("consent","default",{ad_storage:_g,ad_user_data:_g,ad_personalization:"denied",analytics_storage:"denied"});'
            'gtag("set","ads_data_redaction",_g!=="granted");gtag("js",new Date());gtag("config","' + GADS_ID + '");'
            'addEventListener("load",function(){setTimeout(function(){var s=document.createElement("script");s.async=true;'
            's.src="https://www.googletagmanager.com/gtag/js?id=' + GADS_ID + '";document.head.appendChild(s);},0);});</script>' + clarity_head())


def clarity_head():
    """Microsoft Clarity : sans accord, mode sans cookie (consentv2 refusé) ; « Accepter » active les cookies."""
    cid = globals().get("CLARITY_ID", "")
    if not cid:
        return ""
    return ('\n<script>(function(c,l,a,r,i,t,y){c[a]=c[a]||function(){(c[a].q=c[a].q||[]).push(arguments)};'
            't=l.createElement(r);t.async=1;t.src="https://www.clarity.ms/tag/"+i;y=l.getElementsByTagName(r)[0];y.parentNode.insertBefore(t,y);'
            '})(window,document,"clarity","script","' + cid + '");'
            'var _k=null;try{_k=localStorage.getItem("abs-consent");}catch(e){}var _s=_k==="1"?"granted":"denied";'
            'clarity("consentv2",{ad_Storage:_s,analytics_Storage:_s});</script>')


def cookie_bar(L):
    """Bandeau de consentement : présent seulement quand la mesure Google Ads est active (GADS_ID)."""
    if not GADS_ID:
        return ""
    fr = L == "fr"
    txt = ("Nous comptons les appels venus de nos annonces Google. Avec votre accord, un cookie de mesure est utilisé. Rien d'autre."
           if fr else "We tellen de oproepen via onze Google-advertenties. Met je akkoord gebruiken we daarvoor een meetcookie. Niets meer.")
    more = "En savoir plus" if fr else "Meer info"
    yes, no = ("Accepter", "Refuser") if fr else ("Akkoord", "Weigeren")
    cfg = json.dumps({"id": GADS_ID, "call": GADS_CALL, "wa": GADS_WA, "form": GADS_FORM, "phone": GADS_PHONE, "num": PHONE_DISPLAY}, ensure_ascii=False)
    return (f'<script>window.ABS_ADS={cfg}</script>'
            f'<div class="ck-bar" role="region" aria-label="Cookies" hidden>'
            f'<p>{e(txt)} <a href="{url(L, UI[L]["privacy_slug"])}">{more}</a></p>'
            f'<div class="ck-btns"><button type="button" class="btn ck-no" data-ck="0">{no}</button>'
            f'<button type="button" class="btn ck-ok" data-ck="1">{yes}</button></div></div>')

def layout(L, page, title, desc, body, alt_page, schemas=(), current="", noindex=False):
    other = UI[L]["other"]
    canon = abs_url(L, page)
    alt = abs_url(other, alt_page)
    fr_url = canon if L == "fr" else alt
    nl_url = canon if L == "nl" else alt
    ld = "".join(f'<script type="application/ld+json">{json.dumps(s, ensure_ascii=False)}</script>' for s in schemas)
    robots = '<meta name="robots" content="noindex">' if noindex else '<meta name="robots" content="index, follow, max-image-preview:large">'
    hl = "" if noindex else (f'<link rel="alternate" hreflang="fr-BE" href="{fr_url}">\n<link rel="alternate" hreflang="nl-BE" href="{nl_url}">\n'
                             f'<link rel="alternate" hreflang="x-default" href="{fr_url}">')
    if 'id="diagnostic"' not in body:
        body = body.replace('href="#diagnostic"', f'href="{url(L, "")}#diagnostic"')
    foot = footer(L)
    if 'id="diagnostic"' not in body:
        foot = foot.replace('href="#diagnostic"', f'href="{url(L, "")}#diagnostic"')
    return f'''<!doctype html>
<html lang="{L}-BE">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1, viewport-fit=cover">
<title>{e(title)}</title>
<meta name="description" content="{e(desc)}">
{robots}
<link rel="canonical" href="{canon}">
{hl}
<meta property="og:type" content="website">
<meta property="og:site_name" content="{BRAND}">
<meta property="og:locale" content="{"fr_BE" if L=="fr" else "nl_BE"}">
<meta property="og:title" content="{e(title)}">
<meta property="og:description" content="{e(desc)}">
<meta property="og:url" content="{canon}">
<meta property="og:image" content="{SITE_URL}/assets/og{"" if L=="fr" else "-nl"}.png?v=4">
<meta property="og:image:width" content="1200"><meta property="og:image:height" content="630"><meta property="og:image:alt" content="{"ABS Débouchage, débouchage et plomberie 7j/7 de 6h à 21h, partout en Belgique · 0484 72 47 24" if L=="fr" else "ABS Débouchage, ontstopping en loodgieterij 7/7 van 6 tot 21 uur, in heel België · 0484 72 47 24"}">
<meta name="twitter:card" content="summary_large_image">
<meta name="theme-color" content="#0b1726">
<meta name="format-detection" content="telephone=no">
<link rel="icon" href="/favicon.svg" type="image/svg+xml">
<link rel="icon" href="/favicon.ico" sizes="32x32">
<link rel="apple-touch-icon" href="/apple-touch-icon.png">
<link rel="manifest" href="/site.webmanifest">
<link rel="preload" href="/assets/fonts/plus-jakarta-sans.woff2" as="font" type="font/woff2" crossorigin>{'<link rel="preload" as="image" imagesrcset="https://images.unsplash.com/photo-1738918941142-00fe2cbe3c0d?auto=format&amp;fit=crop&amp;w=480&amp;q=60 480w, https://images.unsplash.com/photo-1738918941142-00fe2cbe3c0d?auto=format&amp;fit=crop&amp;w=720&amp;q=60 720w, https://images.unsplash.com/photo-1738918941142-00fe2cbe3c0d?auto=format&amp;fit=crop&amp;w=960&amp;q=60 960w, https://images.unsplash.com/photo-1738918941142-00fe2cbe3c0d?auto=format&amp;fit=crop&amp;w=1280&amp;q=60 1280w, https://images.unsplash.com/photo-1738918941142-00fe2cbe3c0d?auto=format&amp;fit=crop&amp;w=1920&amp;q=60 1920w" imagesizes="100vw" fetchpriority="high">' if page == "" else ""}
<link rel="stylesheet" href="/assets/styles.css?v={VERSION}">
<script>document.documentElement.classList.add("js")</script>{gads_head()}
{ld}
</head>
<body>
{header(L, url(other, alt_page), current)}
<main id="main">
{body}
</main>
{foot}
{urg_dialog(L)}
{cookie_bar(L)}
<script src="/assets/app.js?v={VERSION}" defer></script>
<script src="/assets/fx.js?v={VERSION}" defer></script>
</body>
</html>'''



# ================================================================ STYLE « SOLARIS » ADAPTÉ À ABS
LOGO = '''<svg viewBox="0 0 48 48" aria-hidden="true"><rect width="48" height="48" rx="14" fill="#1156c7"/><path d="M24 9.5c5.6 6.6 9.4 11.8 9.4 17a9.4 9.4 0 0 1-18.8 0c0-5.2 3.8-10.4 9.4-17z" fill="#fff"/><path d="M19.6 27.4a4.7 4.7 0 0 0 4.6 4.4" stroke="#1156c7" stroke-width="2.4" fill="none" stroke-linecap="round"/></svg>'''

PHOTOS = {
 "sink":     ("photo-1676210133055-eab6ef033ce3", {"fr": "Technicien débouchant la canalisation sous un évier", "nl": "Technieker ontstopt de afvoer onder een gootsteen"}),
 "siphon":   ("photo-1676210134188-4c05dd172f89", {"fr": "Démontage d'un siphon sous un lavabo", "nl": "Demontage van een sifon onder een lavabo"}),
 "bathroom": ("photo-1749532125405-70950966b0e5", {"fr": "Plombier intervenant dans une salle de bain", "nl": "Loodgieter aan het werk in een badkamer"}),
 "sewer":    ("photo-1779518083245-bb0397ac17f9", {"fr": "Technicien intervenant sur un regard d'égout", "nl": "Technieker aan het werk aan een rioolput"}),
 "pipecam":  ("photo-1608094920051-d3a31d5db8db", {"fr": "Intérieur d'une canalisation, vue caméra", "nl": "Binnenkant van een leiding, camerabeeld"}),
 "wc":       ("photo-1587527901949-ab0341697c1e", {"fr": "WC dans une salle de bain moderne", "nl": "Toilet in een moderne badkamer"}),
 "wallwork": ("photo-1676210134050-6f12c6898395", {"fr": "Technicien en gants de travail dans une salle de bain", "nl": "Technieker met werkhandschoenen in een badkamer"}),
 "bath":     ("photo-1638799869566-b17fa794c4de", {"fr": "Baignoire et douche dans une salle de bain", "nl": "Bad en douche in een badkamer"}),
 "floordrain": ("photo-1745265796934-c34e78554872", {"fr": "Siphon de sol métallique", "nl": "Metalen vloerputje"}),
 "pipes":    ("photo-1607472586893-edb57bdc0e39", {"fr": "Canalisations et colonnes d'évacuation", "nl": "Leidingen en afvoerkolommen"}),
 "valves":   ("photo-1650551182991-b07558247564", {"fr": "Réseau de canalisations et vannes", "nl": "Netwerk van leidingen en kranen"}),
 "tools":    ("photo-1771122453274-d3270e73cf94", {"fr": "Sac à outils de plombier", "nl": "Gereedschapstas van een loodgieter"}),
}
SVC_PHOTO = {"wc": "wc", "sanibroyeur": "wallwork", "evier": "sink", "lavabo": "siphon", "douche": "bathroom",
             "baignoire": "bath", "cuisine": "pipes", "egout": "sewer", "fosse": "sewer", "siphon": "floordrain", "camera": "pipecam", "plomberie": "pipes"}

def photo_url(key, w=960, h=None):
    return f"https://images.unsplash.com/{PHOTOS[key][0]}?auto=format&fit=crop&w={w}{f'&h={h}' if h else ''}&q=62"

def img(key, L, eager=False, sizes="(max-width: 960px) 100vw, 600px", widths=(480, 800, 1200, 1600)):
    src = ", ".join(f"{photo_url(key, w)} {w}w" for w in widths)
    load = 'fetchpriority="high"' if eager else 'loading="lazy"'
    return f'<img src="{photo_url(key, 1200)}" srcset="{src}" sizes="{sizes}" alt="{e(PHOTOS[key][1][L])}" width="1200" height="800" {load} decoding="async">'

TX = {
 "fr": {
  "h1": "Débouchage 7j/7 à Bruxelles, en Wallonie et en Flandre", "tag": "Un coup de fil, et l'eau file.",
  "slides": [("sink", "01 · Évier & cuisine", "Bouché&nbsp;? <em>On arrive vite.</em>", "Un technicien équipé part dès votre appel, tous les jours de 6h à 21h. Prix annoncé avant de commencer.", "Évier & cuisine"),
             ("bathroom", "02 · WC, douche & salle de bain", "Débouché <em>sans casse.</em>", "Furet électrique et haute pression : on débouche sans abîmer la faïence, le carrelage ni vos tuyaux.", "Salle de bain"),
             ("sewer", "03 · Égout & canalisations", "Égout bouché&nbsp;? <em>Haute pression.</em>", "Haute pression, inspection caméra et rapport pour votre assurance.", "Égout")],
  "avail": ("Technicien disponible", "7j/7, 6h–21h"),
  "intro_chip": "Rapide · Propre · Honnête", "intro_title": "On ne fait pas que déboucher : <em>on règle le problème.</em>",
  "intro_lead": "Chaque intervention commence par comprendre pourquoi ça bloque. On débouche, on vérifie l'écoulement et on vous dit comment éviter que ça recommence.",
  "feat": [("shield", "Techniciens expérimentés", "Des déboucheurs équipés de furets électriques, de pompes haute pression et d'une caméra HD."),
           ("euro", "Prix annoncé avant de commencer", "Le prix est fixé au téléphone. Aucun travail ne démarre sans votre accord."),
           ("file", "Facture pour l'assurance", "Facture officielle avec n° TVA et rapport technique pour votre remboursement.")],
  "hq": ("Zone d'intervention", "Toute la Belgique", "7j/7, 6h–21h"),
  "stats": [("6h–21h", "7 jours sur 7"), ("Gratuit", "Devis sur demande"), ("10 + 1", "Provinces + Bruxelles")],
  "cards_chip": "Nos interventions", "cards_title": "Tous les bouchons, <em>toutes les canalisations.</em>",
  "cards_lead": "Choisissez votre problème : on a le bon matériel pour chacun.",
  "card_eta": "Intervention rapide", "all": "Voir tous les services",
  "steps_chip": "Comment ça se passe", "steps_title": "Comment se passe <em>une intervention.</em>",
  "steps": [("phone", "Vous nous contactez", "Par téléphone ou via le devis express, 7j/7."), ("euro", "Prix annoncé", "On vous donne le prix avant de partir. Vous décidez."),
            ("truck", "Intervention", "Le technicien arrive rapidement, avec tout le matériel."), ("check", "Contrôle & facture", "Test d'écoulement, nettoyage, facture remise sur place.")],
  "diag_chip": "Diagnostic express", "diag_title": "Trois questions, et vous savez <em>quoi faire.</em>",
  "band_title": "Un appel suffit. On se déplace.", "band_lead": "On écoute votre problème, on vous donne le prix au téléphone, et un technicien part chez vous.",
  "photo_credit": "Photos : Unsplash", "menu_home": "Accueil",
 },
 "nl": {
  "h1": "Ontstopping 7/7 in Brussel, Vlaanderen en Wallonië", "tag": "Eén telefoontje, en het loopt weer.",
  "slides": [("sink", "01 · Gootsteen & keuken", "Verstopt? <em>Snel bij je.</em>", "Een uitgeruste technieker vertrekt meteen na je oproep, elke dag van 6 tot 21 uur. Prijs vooraf gekend.", "Gootsteen & keuken"),
             ("bathroom", "02 · Wc, douche & badkamer", "Ontstopt <em>zonder breekwerk.</em>", "Elektrische veer en hogedruk: we ontstoppen zonder tegels, porselein of leidingen te beschadigen.", "Badkamer"),
             ("sewer", "03 · Riool & leidingen", "Riool verstopt? <em>Hogedruk.</em>", "Hogedruk, camera-inspectie en verslag voor je verzekering.", "Riool")],
  "avail": ("Technieker beschikbaar", "7/7, 6–21 uur"),
  "intro_chip": "Snel · Proper · Eerlijk", "intro_title": "We ontstoppen niet alleen: <em>we lossen het probleem op.</em>",
  "intro_lead": "Elke interventie begint met begrijpen waarom het vastzit. We ontstoppen, controleren de afvoer en zeggen je hoe je herhaling voorkomt.",
  "feat": [("shield", "Ervaren techniekers", "Ontstoppers met elektrische veren, hogedrukpompen en een HD-camera."),
           ("euro", "Prijs vooraf gekend", "De prijs wordt telefonisch vastgelegd. Er start niets zonder je akkoord."),
           ("file", "Factuur voor de verzekering", "Officiële factuur met btw-nummer en technisch verslag voor je terugbetaling.")],
  "hq": ("Werkgebied", "Heel België", "7/7, 6–21 uur"),
  "stats": [("6–21 uur", "7 dagen op 7"), ("Gratis", "Offerte op aanvraag"), ("10 + 1", "Provincies + Brussel")],
  "cards_chip": "Onze interventies", "cards_title": "Alle verstoppingen, <em>alle leidingen.</em>",
  "cards_lead": "Kies je probleem: we hebben voor elk het juiste materiaal.",
  "card_eta": "Snelle interventie", "all": "Alle diensten",
  "steps_chip": "Hoe het werkt", "steps_title": "Zo verloopt <em>een interventie.</em>",
  "steps": [("phone", "Je neemt contact op", "Telefonisch of via de snelle offerte, 7/7."), ("euro", "Prijs vooraf", "Je krijgt de prijs voor we vertrekken. Jij beslist."),
            ("truck", "Interventie", "De technieker is er snel, met al het materiaal."), ("check", "Controle & factuur", "Doorlooptest, opkuis, factuur ter plaatse.")],
  "diag_chip": "Snelle diagnose", "diag_title": "Drie vragen, en je weet <em>wat te doen.</em>",
  "band_title": "Eén telefoontje volstaat. Wij komen.", "band_lead": "We luisteren naar je probleem, geven je de prijs aan de telefoon, en een technieker vertrekt naar je toe.",
  "photo_credit": "Foto's: Unsplash", "menu_home": "Home",
 },
}

def chip(t):
    return f'<span class="chip"><i></i>{t}</span>'

def sh(c, title, lead=None, center=False):
    return f'<div class="sh{" center" if center else ""} reveal"><h2>{title}</h2>{f"<p>{lead}</p>" if lead else ""}</div>'

def header(L, alt_url, current=""):
    u = UI[L]
    def _it(s):
        return f'<a href="{url(L, s["slug"][L])}">{ico(s["icon"])}<span>{e(s[L]["name"])}</span></a>'
    items = (f'<span class="dd-h">{"Débouchage" if L == "fr" else "Ontstopping"}</span>' + "".join(_it(s) for s in SERVICES if s["id"] != "plomberie") +
             f'<span class="dd-h">{"Plomberie" if L == "fr" else "Loodgieterij"}</span>' + "".join(_it(s) for s in SERVICES if s["id"] == "plomberie"))
    # 20/12 : interrupteur FR/NL (il s'écrase quand on appuie, puis bascule) ; sans script, c'est un lien normal
    lang_sw = (f'<a class="lang-sw" href="{alt_url}" hreflang="{u["other"]}" lang="{u["other"]}" data-lsw aria-label="{"Nederlandse versie" if L == "fr" else "Version française"}"><span class="ls-t" aria-hidden="true"></span><span class="ls-a{" on" if L == "fr" else ""}">FR</span><span class="ls-b{" on" if L == "nl" else ""}">NL</span></a>')
    hs_ph = "Votre commune ?" if L == "fr" else "Uw gemeente?"
    hsearch = (f'<div class="hsearch" data-hsearch data-home="{url(L)}"><div class="hs-box">'
               f'<button type="button" class="hs-ico" aria-label="{"Vérifier ma commune" if L == "fr" else "Mijn gemeente controleren"}" aria-expanded="false"><svg viewBox="0 0 44 44" fill="none" stroke="currentColor" stroke-width="2.4" aria-hidden="true"><circle cx="20" cy="20" r="7.5"/></svg></button>'
               f'<span class="hs-handle" aria-hidden="true"></span>'
               f'<form class="hs-form" role="search"><input type="search" name="q" placeholder="{hs_ph}" aria-label="{hs_ph}" enterkeyhint="go" autocomplete="address-level2"></form>'
               f'<button type="button" class="hs-x" aria-label="{"Fermer" if L == "fr" else "Sluiten"}"><svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.2" stroke-linecap="round" aria-hidden="true"><path d="M6 6l12 12M18 6 6 18"/></svg></button>'
               f'</div></div>')
    def cur(k): return ' aria-current="page"' if current == k else ""
    solid = " nav-solid" if current == "solid" else ""
    return f'''<a class="skip" href="#main">{"Aller au contenu" if L=="fr" else "Naar de inhoud"}</a>
<header class="nav-wrap on-light{solid}"><div class="wrap"><div class="navbar">
 <a class="brand" href="{url(L)}" aria-label="{BRAND} – {u["home"]}">{LOGO}<span><span class="brand-name">ABS <b>Débouchage</b></span><span class="brand-sub">{"&amp; Plomberie · 7j/7" if L=="fr" else "&amp; Loodgieterij · 7/7"}</span></span></a>
 <nav class="nav" id="nav" aria-label="Navigation">
  <div class="dd"><button type="button" aria-expanded="false" aria-haspopup="true">{u["nav_services"]} {ico("chev")}</button><div class="dd-menu">{items}</div></div>
  <a class="hide-md" href="{url(L)}#zones">{u["nav_zones"]}</a>
  <a class="hide-md" href="{url(L, u["about_slug"])}"{cur("about")}>{u["nav_about"]}</a>
  <a href="{url(L, u["contact_slug"])}"{cur("contact")}>{u["nav_contact"]}</a>
  <a class="lang-m" href="{alt_url}" hreflang="{u["other"]}">{"Nederlands" if L=="fr" else "Français"}</a>
 </nav>
 <div class="lang" role="group" aria-label="Langue / Taal">{lang_sw}</div>
 {hsearch}
 <a class="btn btn-call head-call" href="tel:{PHONE_TEL}" aria-label="{u["call"]} {PHONE_DISPLAY}">{ico("phone")}<span>{PHONE_DISPLAY}</span></a>
 <button class="burger" type="button" aria-label="{u["menu"]}" aria-controls="nav" aria-expanded="false">{ico("menu")}</button>
</div></div></header>'''

def footer(L):
    """Pied de page compact : tous les liens restent présents (référencement), sur moins de place."""
    u = UI[L]; fr = L == "fr"
    svc = "".join(f'<li><a href="{url(L, s["slug"][L])}">{e(s[L]["name"])}</a></li>' for s in SERVICES)
    return f'''<footer class="footer fc"><div class="wrap">
 <div class="fc-top">
  <a class="brand" href="{url(L)}">{LOGO}<span><span class="brand-name">ABS <b>Débouchage</b></span><span class="brand-sub">{e(u["brand_sub"])}</span></span></a>
  <p class="fc-contact fc-c2">{u["foot_hours"]} · <a href="tel:{PHONE_TEL}">{PHONE_DISPLAY}</a> · <a href="mailto:{EMAIL}">{EMAIL}</a></p>
  <p class="fc-social"><a class="fc-gbp" href="{GBP_MAPS_URL}" target="_blank" rel="noopener">{STAR}<span>{GBP_RATING} · {"Avis Google" if fr else "Google-reviews"}</span></a>{"".join(f'<a href="{u_}" target="_blank" rel="noopener" aria-label="{n_} ABS Débouchage">{ico(k_)}</a>' for k_, n_, u_ in SOCIAL if u_)}</p>
 </div>
 <nav class="fc-svc" aria-label="{u["foot_services"]}"><details class="fc-dt" open><summary><h2 class="fh">{u["foot_services"]}</h2>{ico("chev")}</summary><ul>{svc}</ul></details></nav>
 <div class="fc-bottom">
  <p class="fc-legal">© {datetime.date.today().year} {BRAND} · {LEGAL_NAME} · {STREET}, {POSTCODE} {CITY[L]} · {u["vat"]} {VAT}</p>
  <ul class="fc-links"><li><a href="{url(L, u["about_slug"])}">{u["nav_about"]}</a></li><li><a href="{url(L, u["contact_slug"])}">{u["nav_contact"]}</a></li><li><a href="{url(L, u["legal_slug"])}">{u["legal"]}</a></li><li><a href="{url(L, u["privacy_slug"])}">{u["privacy"]}</a></li></ul>
 </div>
</div></footer>
<div class="mbar">{btn_call(L, "", u["call"])}<a class="btn btn-wa" href="#diagnostic">{ico("wa")}<span>{"Diagnostic" if fr else "Diagnose"}</span></a></div>'''

# ---------------------------------------------------------------- héros diaporama
def hero_trust(L):
    # 15/12/2026 : chiffres confirmés par Rayane (départ dès l'appel, déplacement 50 €, garantie 6 mois, Bancontact/cash)
    # 23/12/2026 : promesse confirmée par Rayane : si ce n'est pas débouché, le client ne paie rien, même pas le déplacement
    promise = "Pas débouché ? Vous ne payez rien." if L == "fr" else "Niet ontstopt? Je betaalt niets."
    items = (("Départ dès votre appel", "Déplacement 50 €", "Garantie 6 mois", "Bancontact ou cash") if L == "fr"
             else ("Vertrek meteen na je oproep", "Verplaatsing € 50", "6 maanden garantie", "Bancontact of cash"))
    # 29/12/2026 : plus de prix « dès » ici (go de Rayane) ; les prix restent dans le tableau plus bas
    return (f'<p class="hero-promise">{ico("check")}<b>{e(promise)}</b></p>'
            + '<ul class="hero-trust">' + "".join(f'<li>{ico("check")}{e(t)}</li>' for t in items) + '</ul>')

def hero(L, slides, crumbs=None, extra="", h1=None, cls="", big_h1=False, side=""):
    """slides : liste de (photo, kicker, titre_html, texte, libellé_barre)"""
    u = UI[L]; t = TX[L]
    imgs = "".join(f'<div class="slide{" on" if i==0 else ""}">{img(p, L, eager=(i==0), sizes="100vw", widths=(800, 1280, 1920, 2400))}</div>' for i, (p, *_ ) in enumerate(slides))
    if big_h1:
        txts = "".join(f'<div class="on"><h1 class="t">{ti}</h1><p>{e(tx)}</p></div>' for (_, k, ti, tx, _l) in slides)
    else:
        txts = "".join(f'<div class="{"on" if i==0 else ""}"><span class="k">{k}</span><span class="t">{ti}</span><p>{e(tx)}</p></div>' for i, (_, k, ti, tx, _l) in enumerate(slides))
    prog = ""
    if len(slides) > 1:
        prog = '<ol class="prog">' + "".join(f'<li><button type="button"{" class=on" if i==0 else ""} aria-label="{e(lb)}"><span class="bar"><i></i></span>{e(lb)}</button></li>' for i, (*_, lb) in enumerate(slides)) + '</ol>'
    cr = ""
    if crumbs:
        cr = '<ol class="crumbs">' + "".join((f'<li><a href="{h}">{e(n)}</a></li>' if h else f'<li aria-current="page">{e(n)}</li>') for n, h in crumbs) + '</ol>'
    a1, a2 = t["avail"]
    return f'''<section class="hero {cls}"{" data-slider" if len(slides)>1 else ""}>
 <a class="hp-rev" href="{GBP_MAPS_URL}" target="_blank" rel="noopener">{STAR}<span>{GBP_RATING} · {GBP_COUNT} {"avis Google" if L=="fr" else "Google-reviews"}</span></a>
 <div class="slides">{imgs}</div>
 <div class="wrap hero-inner">
  {'<div class="hero-split"><div class="hero-main">' if side else ""}{cr}
  {"" if big_h1 else f'<h1 class="hlabel"><span class="pulse"></span>{h1 or t["h1"]}</h1>'}
  <div class="slide-txt">{txts}</div>
  {extra}
  {hero_trust(L)}<div class="cta-row">{btn_call(L, "btn-lg", u["call"] + " · " + PHONE_DISPLAY)}<a class="btn btn-glass btn-lg" href="#diagnostic">{DIAG_UI[L]["label"]}{ico("arrow")}</a></div>{urg_btn(L)}
  {('</div><div class="hero-side">' + side + '</div></div>') if side else ""}
  <div class="hero-foot">{('<div class="prog-wrap">' + prog + '<button type="button" class="pause" aria-pressed="false" aria-label="' + ("Mettre le diaporama en pause" if L=="fr" else "Diavoorstelling pauzeren") + '">' + ico("pause") + '</button></div>') if prog else "<span></span>"}</div>
 </div>
</section>'''


def hero_home(L):
    """Héros de l'accueil : accroche + canalisation animée qui se débouche."""
    u = UI[L]; t = TX[L]
    if L == "fr":
        title = "Ça bloque&nbsp;? <em>On fait sauter le bouchon.</em>"
        lead = "Un technicien chez vous, <b>7j/7</b>, de 6h à 21h.<br>Vous connaissez <b>le prix avant</b> qu'on commence."
        pipe = {"states": ["Bouchon détecté", "Furet électrique en action", "Haute pression", "Débouché · ça s’écoule"], "watch": "Voir le débouchage", "pause": "Mettre l’animation en pause", "play": "Relancer l’animation", "sewer": "Égout →"}
        aria = "Animation : une canalisation bouchée est débouchée par un furet électrique et la haute pression, puis l’eau s’écoule vers l’égout."
        lab, rep = "Vue en coupe", "Rejouer"
    else:
        title = "Zit het vast? <em>Wij krijgen het weer vrij.</em>"
        lead = "Een technieker bij je, <b>7/7</b>, van 6 tot 21 uur.<br>Je kent <b>de prijs vooraf</b>, voor we beginnen."
        pipe = {"states": ["Verstopping gevonden", "Elektrische veer aan het werk", "Hogedruk", "Ontstopt · het loopt weer"], "watch": "Bekijk de ontstopping", "pause": "Animatie pauzeren", "play": "Animatie afspelen", "sewer": "Riool →"}
        aria = "Animatie: een verstopte leiding wordt ontstopt met een elektrische veer en hogedruk, daarna loopt het water weg."
        lab, rep = "Doorsnede", "Opnieuw"
    checks = "".join(f'<li>{ico("check")}{e(c)}</li>' for c in u["chk"])
    checks_ul = f'<ul class="hp-checks">{checks}</ul>' if checks else ""
    a1, a2 = t["avail"]
    return f'''<section class="hero hero-pipe hero-video">
 <div class="hv-media hv-photo" aria-hidden="true">
  <picture><source type="image/avif" srcset="/assets/video/hero-v2-480.avif 480w, /assets/video/hero-v2-800.avif 800w, /assets/video/hero-v2-941.avif 941w, /assets/video/hero-v2-1400.avif 1400w" sizes="(max-width:960px) 100vw, min(52vw, 760px)"><source type="image/webp" srcset="/assets/video/hero-v2-480.webp 480w, /assets/video/hero-v2-800.webp 800w, /assets/video/hero-v2-941.webp 941w, /assets/video/hero-v2-1400.webp 1400w" sizes="(max-width:960px) 100vw, min(52vw, 760px)"><img class="hp-photo" src="/assets/video/hero-v2.jpg" alt="" width="941" height="1672" fetchpriority="high" decoding="async"></picture>
 </div>
 <div class="hp-shade" aria-hidden="true"></div>
 <a class="hp-rev" href="{GBP_MAPS_URL}" target="_blank" rel="noopener">{STAR}<span>{GBP_RATING} · {GBP_COUNT} {"avis Google" if L=="fr" else "Google-reviews"}</span></a>
 {hero_3d(L)}
 <div class="wrap hero-inner hv-inner">
  <div class="hp-copy">
   <h1 class="sr">{t["h1"]}</h1>
   
   <p class="hp-title">{title}</p>
   <p class="hp-lead">{lead}</p>
   {hero_trust(L)}<div class="cta-row">{btn_call(L, "btn-lg", u["call"] + " · " + PHONE_DISPLAY)}<a class="btn btn-glass btn-lg" href="#diagnostic">{DIAG_UI[L]["label"]}{ico("arrow")}</a></div>{urg_btn(L)}
   {checks_ul}
  </div>
 </div>
</section>'''

# ---------------------------------------------------------------- blocs
def intro_section(L, photo="valves"):
    t = TX[L]
    feats = "".join(f'<li><span class="ic">{ico(i)}</span><div><h3>{e(a)}</h3><p>{e(b)}</p></div></li>' for i, a, b in t["feat"])
    stats = "".join(f"<div><b>{a}</b><span>{b}</span></div>" for a, b in t["stats"])
    h1, h2, h3 = t["hq"]
    return f'''<section class="section intro-sec"><div class="wrap intro">
 <div class="reveal">
  {sh(t["intro_chip"], t["intro_title"], t["intro_lead"])}
  <ul class="feat">{feats}</ul>
  {btn_call(L, "btn-lg", UI[L]["call_now"])}
 </div>
 <div class="hq reveal" data-d="2">
  <div class="hq-ph">{house_svg(L)}</div>
  <div class="hq-body">
   <div class="hq-top"><div><small>{h1}</small><b>{h2}</b></div><span class="badge-ok"><span class="pulse"></span>{h3}</span></div>
   <div class="stats">{stats}</div>
  </div>
 </div>
</div></section>'''

GROUPS = [  # (service principal = lien + animation, autres services de la famille)
 ("wc", ["sanibroyeur"], {"fr": "WC & sanibroyeur", "nl": "Wc & sanibroyeur"},
  {"fr": "Cuvette qui déborde, WC suspendu, broyeur bloqué.", "nl": "Overlopende pot, hangtoilet, geblokkeerde vermaler."}),
 ("evier", ["lavabo", "cuisine"], {"fr": "Évier, lavabo & cuisine", "nl": "Gootsteen, lavabo & keuken"},
  {"fr": "Graisse, cheveux, siphon et conduites de cuisine.", "nl": "Vet, haren, sifon en keukenleidingen."}),
 ("douche", ["baignoire", "siphon"], {"fr": "Douche, bain & siphon de sol", "nl": "Douche, bad & afvoerputje"},
  {"fr": "Eau qui stagne, sans casser le carrelage.", "nl": "Stilstaand water, zonder tegels te breken."}),
 ("egout", ["fosse", "camera"], {"fr": "Égout, fosse septique & caméra", "nl": "Riool, septische put & camera"},
  {"fr": "Refoulement en cave, vidange de fosse, hydrocurage, caméra HD.", "nl": "Terugslag in de kelder, put ledigen, hogedruk, HD-camera."}),
]

def cards(L, exclude=None):
    """4 familles de services (moins de choix) ; chaque famille mène à sa page principale."""
    items = []
    for i, (main, others, title, desc) in enumerate(GROUPS):
        s = svc_by_id(main)
        links = " · ".join(f'<span>{e(svc_by_id(o)[L]["name"])}</span>' for o in others)
        items.append(f'''<li class="reveal" data-d="{i%2}"><a class="sv sv-land" href="{url(L, s["slug"][L])}">
 <span class="sv-anim sc-mini" data-mini>{scene_mini(L, main, f"g{i}")}<span class="sv-ic" aria-hidden="true">{ico(s["icon"])}</span></span>
 <span class="sv-body"><span class="sv-t">{e(title[L])}</span><span class="sv-d">{e(desc[L])}</span><span class="sv-m">7/7</span></span>
 <span class="sv-go" aria-hidden="true">{ico("arrow")}</span>
</a></li>''')
    return f'<ul class="svc-grid land g-4">{"".join(items)}</ul>'

PIPE_FX = ('<div class="spw" aria-hidden="true">'
           '<div class="spw-run"><i class="spw-water"></i></div>'
           '<b class="spw-m m1"></b><b class="spw-m m2"></b><b class="spw-m m3"></b>'
           '<svg class="spw-elbow" viewBox="0 0 44 44"><path d="M0 11H11Q33 11 33 33V44" fill="none" stroke="#8796aa" stroke-width="24"/>'
           '<path d="M0 11H11Q33 11 33 33V44" fill="none" stroke="#e6ecf2" stroke-width="20"/>'
           '<path class="spw-ew" d="M0 11H11Q33 11 33 33V44" fill="none" stroke="#38bdf8" stroke-width="13"/>'
           '<path d="M0 6H11Q38 6 38 33V44" fill="none" stroke="#fff" stroke-width="2" opacity=".8"/></svg>'
           '<div class="spw-down"><i class="spw-water"></i></div><b class="spw-flange"></b>'
           '<i class="spw-fall"></i><i class="spw-drop d1"></i><i class="spw-drop d2"></i>'
           '<span class="spw-drain"><i class="r1"></i><i class="r2"></i></span></div>')

def steps_html(items):
    """Liste d'étapes reliées par un tuyau ; l'eau finit dans une grille d'égout."""
    return f'<div class="steps-wrap">{PIPE_FX}<ol class="steps">{items}</ol></div>'

TOOLS = {
 "fr": {"kick": "Notre matériel", "title": "Le bon outil <em>pour chaque bouchon.</em>",
        "lead": "Pas de produit chimique, pas de casse : du matériel professionnel, adapté à votre canalisation.",
        "items": [("furet", "Furet électrique", "WC, évier, lavabo, douche", "Un câble rotatif qui perce et ramène le bouchon, sans abîmer la faïence."),
                  ("hydro", "Hydrocureuse haute pression", "Égouts, colonnes, cuisines", "Un jet d'eau à haute pression qui décolle graisses, calcaire et racines."),
                  ("cam", "Caméra d'inspection HD", "Bouchons à répétition", "On voit l'intérieur du tuyau en direct et on localise le problème.")]},
 "nl": {"kick": "Ons materiaal", "title": "Het juiste gereedschap <em>voor elke verstopping.</em>",
        "lead": "Geen chemische producten, geen breekwerk: professioneel materiaal, aangepast aan je leiding.",
        "items": [("furet", "Elektrische veer", "Wc, gootsteen, lavabo, douche", "Een draaiende kabel die de prop doorboort en verwijdert, zonder het porselein te beschadigen."),
                  ("hydro", "Hogedrukreiniger", "Riolen, kolommen, keukens", "Een krachtige waterstraal die vet, kalk en wortels losmaakt."),
                  ("cam", "HD-inspectiecamera", "Terugkerende verstoppingen", "We zien live in de leiding en lokaliseren het probleem.")]},
}
TOOL_ART = {
 "furet": '''<svg viewBox="0 10 160 74" aria-hidden="true"><rect x="0" y="40" width="160" height="34" rx="6" fill="#0f1824" stroke="#202e3f" stroke-width="2"/>
<path class="ta-clog" d="M112 44c10-3 18 4 18 13s-8 16-18 13c-6-2-8-7-8-13s2-11 8-13z" fill="#8a5a2b"/>
<g class="ta-cable"><path d="M-80 57h170" stroke="#fbbf24" stroke-width="4" stroke-dasharray="6 4" class="ta-spin"/><path d="M90 50l14 7-14 7z" fill="#e2e8f0"/></g>
<rect x="10" y="16" width="34" height="18" rx="5" fill="#1156c7"/><path d="M27 34v23" stroke="#fbbf24" stroke-width="4"/></svg>''',
 "hydro": '''<svg viewBox="0 10 160 74" aria-hidden="true"><rect x="0" y="40" width="160" height="34" rx="6" fill="#0f1824" stroke="#202e3f" stroke-width="2"/>
<g class="ta-jet" stroke="#7dd3fc" stroke-width="3" stroke-linecap="round"><path d="M64 57h40"/><path d="M64 52l34-8"/><path d="M64 62l34 8"/></g>
<g class="ta-dirt" fill="#a3895a"><circle cx="118" cy="50" r="4"/><circle cx="130" cy="62" r="5"/><circle cx="142" cy="52" r="3.5"/></g>
<path d="M0 57h52" stroke="#fbbf24" stroke-width="4"/><path d="M50 51h14l6 6-6 6H50z" fill="#e2e8f0"/></svg>''',
 "cam": '''<svg viewBox="0 10 160 74" aria-hidden="true"><rect x="0" y="40" width="160" height="34" rx="6" fill="#0f1824" stroke="#202e3f" stroke-width="2"/>
<path d="M120 42l6 9-5 6 8 9" fill="none" stroke="#ef4444" stroke-width="2.5" stroke-linecap="round" class="ta-crack"/>
<g class="ta-cam"><polygon points="74,50 118,40 118,74 74,64" fill="#fde047" opacity=".18"/><path d="M0 57h52" stroke="#fbbf24" stroke-width="4"/><rect x="50" y="49" width="22" height="16" rx="4" fill="#e2e8f0"/><circle cx="72" cy="57" r="5" fill="#0ea5e9" stroke="#e2e8f0" stroke-width="2"/></g>
<circle cx="146" cy="20" r="5" fill="#ef4444" class="ta-rec"/></svg>''',
}

def tools_section(L):
    T = TOOLS[L]
    cards = "".join(f'''<li class="tool reveal" data-d="{i}"><div class="tool-art">{TOOL_ART[k]}</div><span class="tool-tag">{e(tag)}</span><h3>{e(n)}</h3><p>{e(d)}</p></li>'''
                    for i, (k, n, tag, d) in enumerate(T["items"]))
    return f'''<section class="section tools-sec" id="materiel"><div class="wrap">
 {sh(T["kick"], T["title"], T["lead"])}
 <ul class="tools">{cards}</ul>
</div></section>'''

def steps_section(L, cls="soft"):
    t = TX[L]
    st = "".join(f'<li class="reveal" data-d="{i}"><span class="num">{ico(ic)}</span><h3>{e(a)}</h3><p>{e(b)}</p></li>' for i, (ic, a, b) in enumerate(t["steps"]))
    return f'<section class="section {cls}"><div class="wrap">{sh(t["steps_chip"], t["steps_title"], center=True)}{steps_html(st)}</div></section>'

def diagnostic(L, pre=None, photo="pipecam"):
    U = DIAG_UI[L]; u = UI[L]; t = TX[L]
    svc = {}
    for s in SERVICES:
        tip = s[L]["tip"]
        for pfx in ("En attendant le technicien : ", "In afwachting van de technieker: ", "En attendant : ", "In afwachting: "):
            if tip.startswith(pfx): tip = tip[len(pfx):]
        svc[s["id"]] = {"name": s[L]["name"], "price": s["price"], "tip": tip[0].upper() + tip[1:],
                        "sits": [[a, (b if L == "fr" else c)] for a, b, c in DIAG[s["id"]]]}
    svc["autre"] = {"name": U["other"], "price": None, "tip": None, "sits": [[a, (b if L == "fr" else c)] for a, b, c in DIAG["autre"]]}
    ui = {k: U[k] for k in ("step", "sev", "price", "price_q", "wait", "wait_generic", "wa")}
    ui.update({"from": u["from"], "chev": ico("chevr"), "icons": {"urgent": ico("alert"), "today": ico("clock"), "plan": ico("check")}})
    data = {"svc": svc, "ui": ui, "num": WHATSAPP, "pre": pre}
    order = ["wc", "evier", "douche", "egout", "plomberie", "autre"]
    short = {"wc": ("WC", "Wc"), "evier": ("Évier, lavabo, cuisine", "Gootsteen, lavabo, keuken"), "douche": ("Douche, bain", "Douche, bad"), "egout": ("Égout, cave", "Riool, kelder"), "plomberie": ("Plomberie, fuite", "Loodgieter, lek")}
    opts = "".join(f'<button type="button" class="d-opt" data-svc="{i}" aria-pressed="false">{ico(svc_by_id(i)["icon"] if i != "autre" else "help")}<span>{e(short[i][0 if L == "fr" else 1] if i in short else svc[i]["name"])}{f'<small class="d-from">{u["from"]} {svc[i]["price"]} €</small>' if svc[i].get("price") else ""}</span></button>' for i in order)
    uid = f"dg-{L}-{pre or 'x'}"
    pros = "".join(f'<li>{ico("check")}{e(p)}</li>' for p in U["pros"])
    return f'''<section class="section dark diag-sec on-dark" id="diagnostic">
 <div class="bgimg" aria-hidden="true">{img(photo, L, sizes="100vw", widths=(800, 1600))}</div>
 <div class="diag-rain" aria-hidden="true"><i style="left:4%;--h:18px;--d:2.6s;--l:0s"></i><i style="left:11%;--h:26px;--d:3.4s;--l:1.2s"></i><i style="left:19%;--h:14px;--d:2.2s;--l:0.4s"></i><i style="left:27%;--h:22px;--d:3.0s;--l:2.0s"></i><i style="left:36%;--h:16px;--d:2.5s;--l:0.9s"></i><i style="left:44%;--h:28px;--d:3.6s;--l:2.6s"></i><i style="left:52%;--h:18px;--d:2.8s;--l:0.2s"></i><i style="left:61%;--h:24px;--d:3.2s;--l:1.6s"></i><i style="left:69%;--h:14px;--d:2.3s;--l:2.9s"></i><i style="left:77%;--h:20px;--d:2.9s;--l:0.7s"></i><i style="left:85%;--h:26px;--d:3.5s;--l:2.2s"></i><i style="left:93%;--h:16px;--d:2.4s;--l:1.1s"></i><i style="left:48%;--h:12px;--d:2.0s;--l:3.1s"></i><i style="left:15%;--h:12px;--d:2.1s;--l:3.4s"></i></div>
 <div class="wrap diag-wrap">
  <div class="diag-aside reveal">
   {sh(t["diag_chip"], t["diag_title"], ("Gratuit, sans engagement, en moins d'une minute. Vous recevez :" if L == "fr" else "Gratis, vrijblijvend, in minder dan een minuut. Je krijgt:"))}
   <ul class="dg-get">{"".join(f'<li><span class="dg-i">{ico(ic)}</span><span><b>{e(a)}</b> {e(b)}</span></li>' for ic, a, b in ((("gauge", "Le niveau d'urgence", "de votre situation"), ("euro", "Le prix de départ", "avant tout déplacement"), ("shield", "Les bons gestes", "à faire en attendant")) if L == "fr" else (("gauge", "Het dringendheidsniveau", "van je situatie"), ("euro", "De startprijs", "voor we vertrekken"), ("shield", "De juiste reflexen", "in afwachting"))))}</ul>
   <p class="dg-start" aria-hidden="true"><span>{"Commencez ici" if L == "fr" else "Begin hier"}</span><svg class="dg-arrow" viewBox="0 0 60 24"><path d="M2 12h50M42 3l10 9-10 9" fill="none" stroke="currentColor" stroke-width="2.4" stroke-linecap="round" stroke-linejoin="round"/></svg></p>
  </div>
  <div class="diag reveal" data-d="2" data-diag='{e(json.dumps(data, ensure_ascii=False), quote=True)}'>
   <div class="diag-head"><div><h3>{U["box"]}</h3></div><div class="diag-steps" aria-live="polite"><span data-steplabel>{U["step"].replace("{n}", "1")}</span><span class="diag-bar" aria-hidden="true"><i class="on"></i><i></i><i></i></span></div></div>
   <div class="diag-body">
    <div class="diag-panel" data-p="1"><p class="diag-q" tabindex="-1">{U["q1"]}</p><p class="diag-hint">{U["h1"]}</p><div class="diag-grid">{opts}</div></div>
    <div class="diag-panel" data-p="2" hidden><p class="diag-q" tabindex="-1">{U["q2"]}</p><p class="diag-hint">{U["h2"]}</p><div class="d-list" data-sits></div>
     <div class="diag-nav"><button type="button" class="d-back" data-back="1">{ico("chevl")}{U["back"]}</button></div></div>
    <div class="diag-panel" data-p="3" hidden><p class="diag-q" tabindex="-1" style="margin-bottom:14px">{U["q3"]}</p><div data-result></div>
     <div class="fields">
      <div class="field"><label for="{uid}-w">{U["where"]}</label><input id="{uid}-w" name="where" type="text" autocomplete="address-level2" placeholder="{e(U["where_ph"])}" aria-describedby="{uid}-err"><p class="err" id="{uid}-err" role="alert">{U["err"]}</p></div>
      <div class="field"><label for="{uid}-n">{U["name"]} <small>{U["opt"]}</small></label><input id="{uid}-n" name="name" type="text" autocomplete="given-name"></div>
     </div>
     <div class="res-actions"><button type="button" class="btn btn-wa btn-lg" data-send>{ico("wa")}<span>{U["send"]}</span></button><a class="btn btn-call btn-lg" href="tel:{PHONE_TEL}">{ico("phone")}<span>{U["call"]}</span></a></div>
     <p class="diag-note">{U["note"]}</p><p class="diag-sent" role="status">{U["sent"]}</p>
     <div class="diag-nav"><button type="button" class="d-back" data-back="2">{ico("chevl")}{U["back"]}</button></div></div>
   </div>
   <div class="diag-noscript"><p style="margin-bottom:12px">{U["noscript"]}</p>{btn_call(L, "btn-lg", PHONE_DISPLAY)}</div>
  </div>
 </div>
</section>'''

PRICE_TX = {
 "fr": {"kick": "Tarifs transparents", "title": "Comment on fixe <em>votre prix</em>",
        "lead": "Chaque bouchon est différent. On regarde votre situation, puis on vous annonce le prix avant de commencer.",
        "f_title": "Ce qui fait varier le prix",
        "factors": [("pipes", "Le type de bouchon", "Un siphon de lavabo ou une colonne d'égout, ce n'est pas le même travail."),
                    ("pin", "L'accès", "Étage, regard extérieur, cave ou faux plafond."),
                    ("gauge", "Le matériel nécessaire", "Furet, haute pression ou caméra d'inspection."),
                    ("clock", "Le moment de l'intervention", "En semaine, en soirée ou le week-end.")],
        "e_title": "Nos engagements", "e_lead": "Ce qui ne change jamais, quelle que soit l'intervention :",
        "eng": ["Le prix est annoncé avant de commencer", "Aucun travail sans votre accord", "Pas de frais cachés sur la facture",
                "Facture officielle avec n° TVA pour votre assurance"],
        "cta": "Recevoir mon prix", "or": "ou appelez le"},
 "nl": {"kick": "Transparante prijzen", "title": "Hoe we <em>je prijs</em> bepalen",
        "lead": "Elke verstopping is anders. We bekijken je situatie en geven je de prijs voordat we beginnen.",
        "f_title": "Wat de prijs beïnvloedt",
        "factors": [("pipes", "Het soort verstopping", "Een lavabosifon of een rioolkolom is niet hetzelfde werk."),
                    ("pin", "De toegang", "Verdieping, buitenput, kelder of vals plafond."),
                    ("gauge", "Het nodige materiaal", "Veer, hogedruk of inspectiecamera."),
                    ("clock", "Het moment van de interventie", "Doordeweeks, 's avonds of in het weekend.")],
        "e_title": "Onze beloftes", "e_lead": "Wat nooit verandert, welke interventie ook:",
        "eng": ["De prijs wordt vooraf meegedeeld", "Geen werk zonder je akkoord", "Geen verborgen kosten op de factuur",
                "Officiële factuur met btw-nummer voor je verzekering"],
        "cta": "Mijn prijs ontvangen", "or": "of bel"},
}

# icônes animées de la partie Tarifs (SVG, animation CSS en continu)
PF_ICONS = {
 "pipes": '<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M2 7h9a6 6 0 0 1 6 6v9" fill="none" stroke="#7aa7c7" stroke-width="5" stroke-linecap="round"/><path d="M2 7h9a6 6 0 0 1 6 6v9" fill="none" stroke="#fff" stroke-width="3" stroke-linecap="round"/><path class="pfa-flow" d="M2 7h9a6 6 0 0 1 6 6v9" fill="none" stroke="#0ea5e9" stroke-width="2.4" stroke-linecap="round"/></svg>',
 "pin": '<svg viewBox="0 0 24 24" aria-hidden="true"><ellipse class="pfa-shadow" cx="12" cy="21" rx="4" ry="1.3" fill="#0369a1" opacity=".3"/><g class="pfa-pin"><path d="M12 19s-6-5.5-6-10a6 6 0 0 1 12 0c0 4.5-6 10-6 10z" fill="#0369a1"/><circle cx="12" cy="9" r="2.3" fill="#fff"/></g></svg>',
 "gauge": '<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M4 17a8 8 0 1 1 16 0" fill="none" stroke="#7aa7c7" stroke-width="2.2" stroke-linecap="round"/><path d="M16.5 10.5 18 9" stroke="#ef4444" stroke-width="2.2" stroke-linecap="round"/><g class="pfa-needle"><path d="M12 17 12 9.5" stroke="#0369a1" stroke-width="2.4" stroke-linecap="round"/></g><circle cx="12" cy="17" r="2" fill="#0369a1"/></svg>',
 "clock": '<svg viewBox="0 0 24 24" aria-hidden="true"><circle class="pfa-face" cx="12" cy="12.5" r="8.5" fill="none" stroke-width="2.2"/><g class="pfa-h"><path d="M12 12.5V8.5" stroke-width="2.4" stroke-linecap="round"/></g><g class="pfa-m"><path d="M12 12.5V6" stroke-width="1.8" stroke-linecap="round"/></g><circle class="pfa-sun" cx="19.5" cy="4.5" r="2.6" fill="#f59e0b"/><path class="pfa-moon" d="M20.8 2.4a3 3 0 1 0 1.6 4.6 2.4 2.4 0 0 1-1.6-4.6z" fill="#e2e8f0"/></svg>',
}

ENG_TX = {
 "fr": {"kick": "Garanti sur chaque intervention", "ring": "PRIX ANNONCÉ · ZÉRO SURPRISE · GARANTI · ",
        "items": [("euro", "Prix annoncé avant de commencer", "Au téléphone ou sur WhatsApp, avant le départ du technicien."),
                  ("check", "Aucun travail sans votre accord", "Vous validez le prix, puis on commence. Jamais l'inverse."),
                  ("file", "Pas de frais cachés", "Le prix annoncé est celui qui figure sur la facture."),
                  ("shield", "Facture pour votre assurance", "Officielle, avec n° TVA et rapport technique.")],
        "r1": "Prix annoncé = prix facturé", "r2": "Surprise : 0,00 €", "r_aria": "Le prix annoncé est le prix facturé : aucune surprise"},
 "nl": {"kick": "Gegarandeerd bij elke interventie", "ring": "PRIJS VOORAF · GEEN VERRASSING · GARANTIE · ",
        "items": [("euro", "Prijs vooraf meegedeeld", "Telefonisch of via WhatsApp, voordat de technieker vertrekt."),
                  ("check", "Geen werk zonder je akkoord", "Jij keurt de prijs goed, dan beginnen we. Nooit andersom."),
                  ("file", "Geen verborgen kosten", "De meegedeelde prijs staat op de factuur."),
                  ("shield", "Factuur voor je verzekering", "Officieel, met btw-nummer en technisch verslag.")],
        "r1": "Meegedeelde prijs = gefactureerde prijs", "r2": "Verrassing: € 0,00", "r_aria": "De meegedeelde prijs is de gefactureerde prijs: geen verrassingen"},
}

def prices_section(L, cls=""):
    T = PRICE_TX[L]
    facts = "".join(f'<li class="reveal" data-d="{i}"><span class="pf-ic pf-{ic}">{PF_ICONS[ic]}</span><div><h4>{e(a)}</h4><p>{e(b)}</p></div></li>'
                    for i, (ic, a, b) in enumerate(T["factors"]))
    E = ENG_TX[L]
    eng = "".join(f'''<li style="--i:{i}"><span class="pe-ic" aria-hidden="true">{ico(ic)}</span><div><b>{e(t)}</b><small>{e(d)}</small></div></li>'''
                  for i, (ic, t, d) in enumerate(E["items"]))
    ring = E["ring"]
    seal = (f'''<svg class="pe-seal" viewBox="0 0 120 120" aria-hidden="true"><defs><path id="pe-ring" d="M60 60m-46 0a46 46 0 1 1 92 0a46 46 0 1 1-92 0"/></defs>'''
            f'''<circle cx="60" cy="60" r="57" fill="none" stroke="url(#pe-g)" stroke-width="2"/><linearGradient id="pe-g" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="#5488f7"/><stop offset="1" stop-color="#38bdf8"/></linearGradient>'''
            f'''<g class="pe-ringtxt"><text><textPath href="#pe-ring" startOffset="0" textLength="286" lengthAdjust="spacingAndGlyphs">{e(ring)}</textPath></text></g>'''
            f'''<circle cx="60" cy="60" r="31" fill="#0c1620" stroke="rgba(255,255,255,.12)"/><path d="M60 42l14 5v10c0 9-6 16-14 19-8-3-14-10-14-19V47z" fill="none" stroke="#5488f7" stroke-width="3" stroke-linejoin="round"/><path d="M53.5 59.5l4.5 4.5 8.5-9" fill="none" stroke="#4ade80" stroke-width="3" stroke-linecap="round" stroke-linejoin="round"/></svg>''')
    fr = L == "fr"
    kick, title, lead = (("Le résultat", "Avant / <em>après</em>", "Un écoulement rétabli, des tuyaux propres, et un rapport pour votre assurance.") if fr else
                         ("Het resultaat", "Voor / <em>na</em>", "Een vrije afvoer, propere leidingen en een verslag voor je verzekering."))
    return f'''<section class="section {cls}" id="resultat"><div class="wrap pricing">
 <div class="pr-left">
  {sh(kick, title, lead)}
  {btn_call(L, "btn-lg", UI[L]["call_now"])}
 </div>
 {compare_html(L, ico, T["cta"], PHONE_TEL, PHONE_DISPLAY, T["or"])}
</div></section>'''

PERI_CP = {"Zaventem": "1930", "Vilvorde": "1800", "Dilbeek": "1700", "Drogenbos": "1620", "Kraainem": "1950",
           "Wezembeek-Oppem": "1970", "Machelen": "1830", "Grimbergen": "1850"}

PROV_CP = {"bxl": [(1000, 1299)], "bw": [(1300, 1499)], "vb": [(1500, 1999), (3000, 3499)], "an": [(2000, 2999)],
           "li": [(3500, 3999)], "lg": [(4000, 4999)], "na": [(5000, 5999)], "ha": [(6000, 6599), (7000, 7999)],
           "lu": [(6600, 6999)], "wv": [(8000, 8999)], "ov": [(9000, 9999)]}

def zone_map(L):
    """Carte des provinces belges (toute la Belgique), dessinée dans la page."""
    from map_be import MAP_BE
    fr = L == "fr"
    paths = "".join(f'<path class="zm-bxl{" zm-home" if pid == "bxl" else ""}" d="{d}" data-z="{pid}" data-n="{e(nfr if fr else nnl)}" data-cp="{cp}" data-x="{x}" data-y="{y}" style="--i:{i}"/>'
                    for i, (pid, nfr, nnl, cp, d, (x, y)) in enumerate(MAP_BE["prov"]))
    from map_be import RIVERS, BXL
    hx, hy = BXL
    RLAB = {"Meuse": (372, 300), "Escaut": (226, 112)}
    lbl = "Carte de la zone d'intervention : toute la Belgique, Bruxelles, Wallonie et Flandre" if fr else "Kaart van het werkgebied: heel België, Brussel, Vlaanderen en Wallonië"
    return f'''<div class="zm-stage flat be"><svg class="zm-svg" viewBox="0 0 {MAP_BE["w"]} {MAP_BE["h"]}" role="img" aria-label="{e(lbl)}" preserveAspectRatio="xMidYMid meet">
<defs><clipPath id="be-clip">{"".join(f'<path d="{d}"/>' for pid, a, b2, cp, d, c in MAP_BE["prov"])}</clipPath></defs>
<g class="zm-shapes" aria-hidden="true">{paths}</g>
<g class="zm-rivers" clip-path="url(#be-clip)" aria-hidden="true">{"".join(f'<path class="rv rv{k}" d="{d}"/><path class="rv-f rv{k}" d="{d}" style="animation-delay:-{i*0.7:.1f}s"/>' for i, (n, d, k) in enumerate(RIVERS))}</g>
<g class="zm-rlab" aria-hidden="true"><text x="{RLAB["Meuse"][0]}" y="{RLAB["Meuse"][1]}">{"Meuse" if fr else "Maas"}</text><text x="{RLAB["Escaut"][0]}" y="{RLAB["Escaut"][1]}">{"Escaut" if fr else "Schelde"}</text></g>
<g class="zm-cap" aria-hidden="true" transform="translate({BXL[0]} {BXL[1]})"><path class="zc-star" d="M0-9l2.6 5.6 6.1.7-4.5 4.2 1.2 6.1L0 4.6l-5.4 3 1.2-6.1-4.5-4.2 6.1-.7z"/><text class="zc-t" x="12" y="-8">{"Bruxelles-Capitale" if fr else "Brussel-Hoofdstad"}</text></g>
<g class="zm-base" aria-hidden="true"><circle class="zb-r" cx="{hx}" cy="{hy}" r="8"/><circle class="zb-r r2" cx="{hx}" cy="{hy}" r="8"/><circle class="zb-d" cx="{hx}" cy="{hy}" r="5"/></g>
<g class="zm-pipe" aria-hidden="true"><path class="zm-pipe-c" pathLength="100"/><path class="zm-pipe-w"/></g>
<g class="zm-pin" aria-hidden="true" transform="translate({hx} {hy})"><ellipse class="zm-rip" rx="20" ry="7"/><ellipse class="zm-rip r2" rx="20" ry="7"/><g class="zm-drop"><g transform="scale(1.4)"><path d="M0 -2C-7 -11-10 -17-10 -22a10 10 0 0 1 20 0c0 5-3 11-10 20z"/><path class="zm-shine" d="M-4.5 -24a5 5 0 0 1 3-4"/></g></g><text class="zm-lbl" y="-56" text-anchor="middle"></text></g>
</svg></div>'''

# Carte réaliste : tuiles OpenStreetMap (pas de cookie), calées sur la Belgique au moment du build
PROV_GEO = [  # id, nom FR, nom NL, chef-lieu (lat, lon)
 ("bxl", "Bruxelles", "Brussel", 50.8466, 4.3528), ("an", "Anvers", "Antwerpen", 51.2194, 4.4025),
 ("bw", "Brabant wallon", "Waals-Brabant", 50.7170, 4.6011), ("vb", "Brabant flamand", "Vlaams-Brabant", 50.8798, 4.7005),
 ("ha", "Hainaut", "Henegouwen", 50.4542, 3.9567), ("lg", "Liège", "Luik", 50.6326, 5.5797),
 ("li", "Limbourg", "Limburg", 50.9307, 5.3378), ("lu", "Luxembourg", "Luxemburg", 49.6833, 5.8167),
 ("na", "Namur", "Namen", 50.4674, 4.8720), ("wv", "Flandre-Occidentale", "West-Vlaanderen", 51.2093, 3.2247),
 ("ov", "Flandre-Orientale", "Oost-Vlaanderen", 51.0543, 3.7174)]


PROV_CITIES = {
 "an": ("Anvers, Malines, Turnhout, Lierre, Mol, Boom", "Antwerpen, Mechelen, Turnhout, Lier, Mol, Boom"),
 "vb": ("Louvain, Vilvorde, Hal, Zaventem, Tirlemont, Grimbergen", "Leuven, Vilvoorde, Halle, Zaventem, Tienen, Grimbergen"),
 "bw": ("Wavre, Nivelles, Louvain-la-Neuve, Waterloo, Braine-l'Alleud, Tubize", "Waver, Nijvel, Louvain-la-Neuve, Waterloo, Eigenbrakel, Tubeke"),
 "ha": ("Charleroi, Mons, Tournai, La Louvière, Mouscron, Ath", "Charleroi, Bergen, Doornik, La Louvière, Moeskroen, Aat"),
 "lg": ("Liège, Verviers, Seraing, Herstal, Huy, Spa", "Luik, Verviers, Seraing, Herstal, Hoei, Spa"),
 "li": ("Hasselt, Genk, Saint-Trond, Tongres, Maasmechelen, Lommel", "Hasselt, Genk, Sint-Truiden, Tongeren, Maasmechelen, Lommel"),
 "lu": ("Arlon, Bastogne, Marche-en-Famenne, Libramont, Virton, Durbuy", "Aarlen, Bastenaken, Marche-en-Famenne, Libramont, Virton, Durbuy"),
 "na": ("Namur, Dinant, Gembloux, Sambreville, Ciney, Andenne", "Namen, Dinant, Gembloux, Sambreville, Ciney, Andenne"),
 "wv": ("Bruges, Courtrai, Ostende, Roulers, Ypres, Knokke-Heist", "Brugge, Kortrijk, Oostende, Roeselare, Ieper, Knokke-Heist"),
 "ov": ("Gand, Alost, Saint-Nicolas, Termonde, Audenarde, Eeklo", "Gent, Aalst, Sint-Niklaas, Dendermonde, Oudenaarde, Eeklo"),
}

def _merc(lat, lon, z):
    import math
    n = 256 * 2 ** z
    x = (lon + 180) / 360 * n
    y = (1 - math.log(math.tan(math.radians(lat)) + 1 / math.cos(math.radians(lat))) / math.pi) / 2 * n
    return x, y

def osm_map(L):
    from map_osm import OSM_SHAPES as S
    z = 8
    x0, y0 = _merc(51.62, 2.35, z); x1, y1 = _merc(49.42, 6.55, z)      # cadre : Belgique + marge (identique à map_osm.py)
    W, H = x1 - x0, y1 - y0
    tiles = ""
    for tx in range(int(x0 // 256), int(x1 // 256) + 1):
        for ty in range(int(y0 // 256), int(y1 // 256) + 1):
            l = (tx * 256 - x0) / W * 100; t = (ty * 256 - y0) / H * 100
            pass   # carte vectorielle dessinée dans la page : plus aucune image chargée depuis OpenStreetMap
    def pos(lat, lon):
        x, y = _merc(lat, lon, z); return (x - x0) / W * 100, (y - y0) / H * 100
    fr = L == "fr"
    names = {pid: (nfr if fr else nnl) for pid, nfr, nnl, la, lo in PROV_GEO}
    allp = "".join(f'<path d="{d}"/>' for d in S["prov"].values())
    prov = "".join(f'<path class="om-p" data-zp="{pid}" d="{d}"/>' for pid, d in S["prov"].items() if pid != "bxl")
    prov += f'<path class="om-p om-bxl" data-zp="bxl" d="{S["prov"]["bxl"]}"/>'
    svg = (f'<svg class="om-svg" viewBox="0 0 {S["w"]} {S["h"]}" preserveAspectRatio="none" role="img" aria-label="__OMARIA__">'
           f'<defs><mask id="om-m-{L}" maskUnits="userSpaceOnUse" x="0" y="0" width="{S["w"]}" height="{S["h"]}"><rect width="{S["w"]}" height="{S["h"]}" fill="#fff"/><g fill="#000">{allp}</g></mask></defs>'
           f'<rect class="om-out" width="{S["w"]}" height="{S["h"]}" mask="url(#om-m-{L})"/>'
           f'<g class="om-provs">{prov}</g></svg>')
    bx, by = pos(50.8466, 4.3528)
    # grandes villes reliées à la base par des « tuyaux » où l'eau circule
    CITIES = [("Anvers", "Antwerpen", 51.2194, 4.4025, "r"), ("Gand", "Gent", 51.0543, 3.7174, "l"), ("Bruges", "Brugge", 51.2093, 3.2247, "r"),
              ("Liège", "Luik", 50.6326, 5.5797, "r"), ("Namur", "Namen", 50.4674, 4.8720, "r"), ("Charleroi", "Charleroi", 50.4108, 4.4446, "l"),
              ("Mons", "Bergen", 50.4542, 3.9523, "l"), ("Hasselt", "Hasselt", 50.9307, 5.3325, "r"), ("Arlon", "Aarlen", 49.6833, 5.8167, "l")]
    sx, sy = S["w"] / 100, S["h"] / 100
    routes = "".join(f'<path class="om-rt" d="M{bx * sx:.1f} {by * sy:.1f}L{pos(la, lo)[0] * sx:.1f} {pos(la, lo)[1] * sy:.1f}" style="animation-delay:-{i * .23:.2f}s"/>' for i, (a_, b_, la, lo, sd) in enumerate(CITIES))
    svg = svg.replace('</svg>', f'<g class="om-routes">{routes}</g></svg>')
    CITIES = CITIES + [("Bruxelles", "Brussel", 50.8466, 4.3528, "r")]
    cities = "".join(f'<span class="om-city om-c{sd}{" om-cx" if a_ in ("Hasselt", "Mons") else ""}" style="left:{pos(la, lo)[0]:.2f}%;top:{pos(la, lo)[1]:.2f}%" aria-hidden="true"><i></i><em>{e(a_ if fr else b_)}</em></span>' for a_, b_, la, lo, sd in CITIES)
    rings = f'<span class="om-rings" style="left:{bx:.2f}%;top:{by:.2f}%" aria-hidden="true"><i></i><i></i><i></i></span>'
    aria = "Carte de la Belgique : interventions partout, à Bruxelles, en Wallonie et en Flandre" if fr else "Kaart van België: interventies overal, in Brussel, Vlaanderen en Wallonië"
    base = "ABS Débouchage"
    hint = "Cliquez sur votre province" if fr else "Klik op je provincie"
    svg = svg.replace("__OMARIA__", e(aria))   # le rôle « image » est porté par le dessin seul : le lien © reste accessible à côté
    return (f'<div class="om" style="aspect-ratio:{W:.1f}/{H:.1f}">{svg}{rings}{cities}'
            f'<span class="om-pin" data-ompin style="left:{bx:.2f}%;top:{by:.2f}%" aria-hidden="true"><svg viewBox="0 0 24 32"><path d="M12 31s10-11.2 10-18.5A10 10 0 0 0 2 12.5C2 19.8 12 31 12 31z"/><circle cx="12" cy="12.5" r="4"/></svg><b data-ompl></b></span>'
            f'<span class="om-hint" aria-hidden="true">{hint}</span>'
            f'<a class="om-attr" href="https://www.openstreetmap.org/copyright" target="_blank" rel="noopener">© OpenStreetMap</a></div>'), pos

def zones_section(L, cls="soft"):
    u = UI[L]; fr = L == "fr"
    mp, pos = osm_map(L)
    T = {"find": "Commune ou code postal" if fr else "Gemeente of postcode",
         "ask": "Où êtes-vous ?" if fr else "Waar ben je?",
         "ask_s": "Vérifiez en 2 secondes qu'on vient chez vous." if fr else "Controleer in 2 seconden of we bij je komen.",
         "go": "Vérifier" if fr else "Controleren",
         "ok": "Oui, on vient chez vous." if fr else "Ja, we komen bij je.",
         "bad": "Commune introuvable : essayez avec votre code postal (4 chiffres)." if fr else "Gemeente niet gevonden: probeer met je postcode (4 cijfers).",
         "change": "Changer" if fr else "Wijzigen",
         "call": "Appeler" if fr else "Bellen", "prov": "Provinces desservies" if fr else "Provincies"}
    data = {pid: {"n": (nfr if fr else nnl), "cp": PROV_CP[pid], "p": [round(v, 2) for v in pos(lat, lon)]} for pid, nfr, nnl, lat, lon in PROV_GEO}
    # communes et villes reconnues (FR + NL) -> province
    names = {}
    for c in COMMUNES:
        names[c[0]] = "bxl"; names[c[1]] = "bxl"
    for pid, nfr, nnl, la, lo in PROV_GEO:
        names[nfr] = pid; names[nnl] = pid
        if pid in PROV_CITIES:
            for i in (0, 1):
                for town in PROV_CITIES[pid][i].split(", "): names.setdefault(town, pid)
    names.update({"Brussels": "bxl", "Bruxelles": "bxl", "Brussel": "bxl"})
    cps = {c[2]: (c[0] if fr else c[1]) for c in COMMUNES}
    shown = sorted({(c[0] if fr else c[1]) for c in COMMUNES} | {t for pid in PROV_CITIES for t in PROV_CITIES[pid][0 if fr else 1].split(", ")})
    dlist = "".join(f'<option value="{e(n)}">' for n in shown)
    bxl_c = ", ".join((c[0] if fr else c[1]) for c in COMMUNES)
    towns = f'<dt>{"Bruxelles (19 communes)" if fr else "Brussel (19 gemeenten)"}</dt><dd>{commune_links(L)}</dd>' + "".join(
        f'<dt>{e(nfr if fr else nnl)}</dt><dd>{e(PROV_CITIES[pid][0 if fr else 1])}</dd>' for pid, nfr, nnl, la, lo in PROV_GEO if pid != "bxl")
    import re as _re
    for v in VILLES:   # les grandes villes qui ont leur page deviennent des liens
        n = e(v[0] if fr else v[1])
        towns = _re.sub(r'(<dd>[^<]*?)(?<![\w-])' + _re.escape(n) + r'(?![\w-])', lambda m: m.group(1) + f'<a href="{url(L, ville_slug(L, v))}">{n}</a>', towns, count=1)
    T["more"] = "Communes et villes desservies" if fr else "Gemeenten en steden die we bedienen"
    chips = "".join(f'<li><button type="button" data-zp="{pid}" aria-pressed="false">{e(nfr if fr else nnl)}</button></li>'
                    for pid, nfr, nnl, lat, lon in PROV_GEO)
    zd = {"prov": data, "names": names, "cps": cps}
    return f'''<section class="section zn-sec {cls}" id="zones"><div class="wrap">
 <div class="zn" data-zones2 data-zd="{e(json.dumps(zd, ensure_ascii=False))}">
  <div class="zn-text reveal">
   <h2>{u["z_title"]}</h2><p class="zn-lead">{u["z_lead"]}</p>
   <ul class="zn-prov" aria-label="{T["prov"]}">{chips}</ul>
   <details class="zn-more"><summary>{T["more"]}{ico("chev")}</summary><dl>{towns}</dl></details>
  </div>
  <div class="zn-card reveal" data-d="1">
   <div class="zn-map">{mp}</div>
   <div class="zn-bar">
    <form class="zn-ask" data-zform novalidate>
     <p class="zn-q"><b>{T["ask"]}</b> <span>{T["ask_s"]}</span></p>
     <div class="zn-field"><label class="zsearch"><span class="sr">{T["find"]}</span>{ico("pin")}<input type="text" data-zcp-in list="zn-list-{L}" data-bad="{e(T["bad"])}" placeholder="{T["find"]}" autocomplete="address-level2" enterkeyhint="go"></label>
      <button type="submit" class="btn zn-go">{T["go"]}{ico("arrow")}</button></div>
     <datalist id="zn-list-{L}">{dlist}</datalist>
     <p class="zcp-msg bad" data-zcp-msg aria-live="polite" hidden></p>
    </form>
    <div class="zn-done" data-zdone hidden>
     <p class="zn-okline" aria-live="polite">{ico("check")}<span class="zn-okt"><b>{T["ok"]}</b><small>{ico("pin")}<span data-zname></span> <span data-zcp></span></small></span><button type="button" class="zn-chg" data-zchg>{T["change"]}</button></p>
     <a class="btn btn-call btn-lg zn-call" href="tel:{PHONE_TEL}">{ico("phone")}<span>{T["call"]} · {PHONE_DISPLAY}</span></a>
    </div>
   </div>
  </div>
 </div>
</div></section>'''

def faq_html(items):
    return '<div class="faq">' + "".join(
        f'<details class="reveal"><summary>{e(q)}{ico("plus")}</summary><p>{e(a)}</p></details>' for q, a in items) + '</div>'

def faq_schema(items):
    return {"@context": "https://schema.org", "@type": "FAQPage",
            "mainEntity": [{"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": a}} for q, a in items]}

def business_schema(L):
    return {
        "@context": "https://schema.org", "@type": ["LocalBusiness", "Plumber", "EmergencyService"], "@id": SITE_URL + "/#business",
        "name": BRAND, "alternateName": ["AbsDebouchage", "ABS Debouchage", "absdebouchage.be"], "url": SITE_URL + "/", "telephone": PHONE_TEL, "email": EMAIL, "sameAs": [u_ for k_, n_, u_ in SOCIAL if u_] + [GBP_MAPS_URL], "hasMap": GBP_MAPS_URL,
        "vatID": VAT_RAW, "image": SITE_URL + "/assets/og.png", "logo": SITE_URL + "/assets/logo.png",
        "priceRange": "€€", "currenciesAccepted": "EUR",
        "legalName": LEGAL_NAME,
        "address": {"@type": "PostalAddress", "streetAddress": STREET, "postalCode": POSTCODE, "addressLocality": CITY[L], "addressRegion": "Bruxelles-Capitale" if L=="fr" else "Brussels Hoofdstedelijk Gewest", "addressCountry": "BE"},
        "openingHoursSpecification": [{"@type": "OpeningHoursSpecification",
            "dayOfWeek": ["Monday","Tuesday","Wednesday","Thursday","Friday","Saturday","Sunday"], "opens": "06:00", "closes": "21:00"}],
        "areaServed": [{"@type": "Country", "name": "Belgique" if L=="fr" else "België"}] + [{"@type": "City", "name": c[0] if L == "fr" else c[1]} for c in COMMUNES] + [{"@type": "AdministrativeArea", "name": n[0] if L == "fr" else n[1]} for n in (("Bruxelles-Capitale", "Brussels Hoofdstedelijk Gewest"), ("Wallonie", "Wallonië"), ("Flandre", "Vlaanderen"))],
        "knowsLanguage": ["fr", "nl"],
        "slogan": "Débouchage 7j/7 de 6h à 21h à Bruxelles, en Wallonie et en Flandre" if L == "fr" else "Ontstopping 7/7 van 6 tot 21 uur in Brussel, Vlaanderen en Wallonië",
        "knowsAbout": [s[L]["name"] for s in SERVICES],
        "hasOfferCatalog": {"@type": "OfferCatalog", "name": "Services" if L == "fr" else "Diensten",
            "itemListElement": [{"@type": "Offer", "itemOffered": {"@type": "Service", "name": s[L]["name"], "url": abs_url(L, s["slug"][L])}} for s in SERVICES]},
    }

def crumbs_schema(items):
    return {"@context": "https://schema.org", "@type": "BreadcrumbList",
            "itemListElement": [{"@type": "ListItem", "position": i+1, "name": n, "item": u} for i, (n, u) in enumerate(items)]}

URG = {
 "fr": {"btn": "Ça déborde ? Les 3 gestes à faire maintenant", "title": "Ça déborde ? Faites ces 3 gestes",
        "lead": "En attendant le technicien, ces gestes limitent les dégâts.",
        "steps": [("valve", "Coupez l'arrivée d'eau", "Fermez le robinet d'arrêt : sous l'évier, derrière le WC ou près du compteur."),
                  ("nowater", "N'utilisez plus d'eau", "Plus de chasse, de lave-linge ni de lave-vaisselle tant que ça ne s'écoule pas."),
                  ("nochem", "Pas de produit chimique", "Les déboucheurs chimiques abîment les tuyaux et sont dangereux en cas d'éclaboussure.")],
        "call": "Appeler un technicien", "close": "Fermer"},
 "nl": {"btn": "Loopt het over? De 3 dingen die je nu doet", "title": "Loopt het over? Doe deze 3 dingen",
        "lead": "In afwachting van de technieker beperken deze stappen de schade.",
        "steps": [("valve", "Sluit de watertoevoer af", "Draai de afsluitkraan dicht: onder de gootsteen, achter het toilet of bij de meter."),
                  ("nowater", "Gebruik geen water meer", "Niet meer spoelen, geen wasmachine of vaatwasser tot het weer wegloopt."),
                  ("nochem", "Geen chemische producten", "Chemische ontstoppers beschadigen de leidingen en zijn gevaarlijk bij spatten.")],
        "call": "Een technieker bellen", "close": "Sluiten"},
}
URG_ART = {
 "valve": '<svg viewBox="0 0 48 48" aria-hidden="true"><rect x="4" y="28" width="40" height="10" rx="3" fill="#9fb0c4"/><rect x="20" y="22" width="8" height="8" fill="#64748b"/><g class="ua-valve"><circle cx="24" cy="16" r="10" fill="none" stroke="#1156c7" stroke-width="3.5"/><path d="M24 6v20M14 16h20" stroke="#1156c7" stroke-width="3" stroke-linecap="round"/></g><circle cx="24" cy="16" r="3" fill="#164f9e"/></svg>',
 "nowater": '<svg viewBox="0 0 48 48" aria-hidden="true"><path class="ua-drop" d="M24 8c6 8 10 13 10 19a10 10 0 0 1-20 0c0-6 4-11 10-19z" fill="#38bdf8"/><circle cx="24" cy="26" r="19" fill="none" stroke="#b91c1c" stroke-width="3.5"/><path d="M11 39 37 13" stroke="#b91c1c" stroke-width="3.5" stroke-linecap="round"/></svg>',
 "nochem": '<svg viewBox="0 0 48 48" aria-hidden="true"><g class="ua-bottle"><rect x="17" y="6" width="14" height="6" rx="2" fill="#64748b"/><path d="M15 14h18v26a4 4 0 0 1-4 4H19a4 4 0 0 1-4-4z" fill="#a3e635"/><rect x="18" y="24" width="12" height="9" rx="2" fill="#fff" opacity=".85"/></g><circle cx="35" cy="35" r="10" fill="#b91c1c"/><path d="M31 31l8 8M39 31l-8 8" stroke="#fff" stroke-width="3" stroke-linecap="round"/></svg>',
}

def urg_btn(L):
    return f'<button type="button" class="urg-btn" data-urg>{ico("alert")}<span>{URG[L]["btn"]}</span>{ico("chevr")}</button>'

def urg_dialog(L):
    T = URG[L]
    steps = "".join(f'<li style="--i:{i}"><span class="urg-art">{URG_ART[k]}</span><span class="urg-n">{i+1}</span><div><h3>{e(a)}</h3><p>{e(b)}</p></div></li>'
                    for i, (k, a, b) in enumerate(T["steps"]))
    return f'''<dialog class="urg" id="urgence" aria-labelledby="urg-t">
 <button type="button" class="urg-x" data-urg-close aria-label="{T["close"]}">{ico("plus")}</button>
 <span class="urg-k">{ico("alert")}{"Urgence" if L=="fr" else "Noodgeval"}</span>
 <h2 id="urg-t">{T["title"]}</h2><p class="urg-lead">{T["lead"]}</p>
 <ol class="urg-steps">{steps}</ol>
 <div class="urg-cta">{btn_call(L, "btn-lg btn-block", T["call"] + " · " + PHONE_DISPLAY)}</div>
</dialog>'''

def layout(L, page, title, desc, body, alt_page, schemas=(), current="", noindex=False):
    other = UI[L]["other"]
    canon = abs_url(L, page)
    alt = abs_url(other, alt_page)
    fr_url = canon if L == "fr" else alt
    nl_url = canon if L == "nl" else alt
    ld = "".join(f'<script type="application/ld+json">{json.dumps(s, ensure_ascii=False)}</script>' for s in schemas)
    robots = '<meta name="robots" content="noindex">' if noindex else '<meta name="robots" content="index, follow, max-image-preview:large">'
    hl = "" if noindex else (f'<link rel="alternate" hreflang="fr-BE" href="{fr_url}">\n<link rel="alternate" hreflang="nl-BE" href="{nl_url}">\n'
                             f'<link rel="alternate" hreflang="x-default" href="{fr_url}">')
    if 'id="diagnostic"' not in body:
        body = body.replace('href="#diagnostic"', f'href="{url(L, "")}#diagnostic"')
    foot = footer(L)
    # barre d'onglets mobile : ancre dans la page si la section existe, sinon vers l'accueil
    for anc in ("services", "zones", "diagnostic", "faq"):
        if f'id="{anc}"' not in body:
            foot = foot.replace(f'class="tb-i" href="#{anc}"', f'class="tb-i" href="{url(L)}#{anc}"')
    if 'id="diagnostic"' not in body:
        foot = foot.replace('href="#diagnostic"', f'href="{url(L, "")}#diagnostic"')
    return f'''<!doctype html>
<html lang="{L}-BE">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1, viewport-fit=cover">
<link rel="preconnect" href="https://images.unsplash.com">
<title>{e(title)}</title>
<meta name="description" content="{e(desc)}">
{robots}
<link rel="canonical" href="{canon}">
{hl}
<meta property="og:type" content="website">
<meta property="og:site_name" content="{BRAND}">
<meta property="og:locale" content="{"fr_BE" if L=="fr" else "nl_BE"}">
<meta property="og:title" content="{e(title)}">
<meta property="og:description" content="{e(desc)}">
<meta property="og:url" content="{canon}">
<meta property="og:image" content="{SITE_URL}/assets/og{"" if L=="fr" else "-nl"}.png?v=4">
<meta property="og:image:width" content="1200"><meta property="og:image:height" content="630"><meta property="og:image:alt" content="{"ABS Débouchage, débouchage et plomberie 7j/7 de 6h à 21h, partout en Belgique · 0484 72 47 24" if L=="fr" else "ABS Débouchage, ontstopping en loodgieterij 7/7 van 6 tot 21 uur, in heel België · 0484 72 47 24"}">
<meta name="twitter:card" content="summary_large_image">
<meta name="theme-color" content="#0b1726">
<meta name="format-detection" content="telephone=no">
<link rel="icon" href="/favicon.svg" type="image/svg+xml">
<link rel="icon" href="/favicon.ico" sizes="32x32">
<link rel="apple-touch-icon" href="/apple-touch-icon.png">
<link rel="manifest" href="/site.webmanifest">
<link rel="preload" href="/assets/fonts/plus-jakarta-sans.woff2" as="font" type="font/woff2" crossorigin>{'<link rel="preload" as="image" imagesrcset="https://images.unsplash.com/photo-1738918941142-00fe2cbe3c0d?auto=format&amp;fit=crop&amp;w=480&amp;q=60 480w, https://images.unsplash.com/photo-1738918941142-00fe2cbe3c0d?auto=format&amp;fit=crop&amp;w=720&amp;q=60 720w, https://images.unsplash.com/photo-1738918941142-00fe2cbe3c0d?auto=format&amp;fit=crop&amp;w=960&amp;q=60 960w, https://images.unsplash.com/photo-1738918941142-00fe2cbe3c0d?auto=format&amp;fit=crop&amp;w=1280&amp;q=60 1280w, https://images.unsplash.com/photo-1738918941142-00fe2cbe3c0d?auto=format&amp;fit=crop&amp;w=1920&amp;q=60 1920w" imagesizes="100vw" fetchpriority="high">' if page == "" else ""}
<link rel="stylesheet" href="/assets/styles.css?v={VERSION}">
<script>document.documentElement.classList.add("js")</script>{gads_head()}
{ld}
</head>
<body>
{header(L, url(other, alt_page), current)}
<main id="main">
{body}
</main>
{foot}
{urg_dialog(L)}
{cookie_bar(L)}
<script src="/assets/app.js?v={VERSION}" defer></script>
<script src="/assets/fx.js?v={VERSION}" defer></script>
</body>
</html>'''



# ================================================================ STYLE « SOLARIS » ADAPTÉ À ABS
LOGO = '''<svg viewBox="0 0 48 48" aria-hidden="true"><rect width="48" height="48" rx="14" fill="#fff"/><path d="M24 9.5c5.6 6.6 9.4 11.8 9.4 17a9.4 9.4 0 0 1-18.8 0c0-5.2 3.8-10.4 9.4-17z" fill="#0284c7"/><path d="M19.6 27.4a4.7 4.7 0 0 0 4.6 4.4" stroke="#fff" stroke-width="2.4" fill="none" stroke-linecap="round"/></svg>'''

PHOTOS = {
 "sink":     ("photo-1676210133055-eab6ef033ce3", {"fr": "Technicien débouchant la canalisation sous un évier", "nl": "Technieker ontstopt de afvoer onder een gootsteen"}),
 "siphon":   ("photo-1676210134188-4c05dd172f89", {"fr": "Démontage d'un siphon sous un lavabo", "nl": "Demontage van een sifon onder een lavabo"}),
 "bathroom": ("photo-1749532125405-70950966b0e5", {"fr": "Plombier intervenant dans une salle de bain", "nl": "Loodgieter aan het werk in een badkamer"}),
 "sewer":    ("photo-1779518083245-bb0397ac17f9", {"fr": "Technicien intervenant sur un regard d'égout", "nl": "Technieker aan het werk aan een rioolput"}),
 "pipecam":  ("photo-1608094920051-d3a31d5db8db", {"fr": "Intérieur d'une canalisation, vue caméra", "nl": "Binnenkant van een leiding, camerabeeld"}),
 "wc":       ("photo-1587527901949-ab0341697c1e", {"fr": "WC dans une salle de bain moderne", "nl": "Toilet in een moderne badkamer"}),
 "wallwork": ("photo-1676210134050-6f12c6898395", {"fr": "Technicien en gants de travail dans une salle de bain", "nl": "Technieker met werkhandschoenen in een badkamer"}),
 "bath":     ("photo-1638799869566-b17fa794c4de", {"fr": "Baignoire et douche dans une salle de bain", "nl": "Bad en douche in een badkamer"}),
 "floordrain": ("photo-1745265796934-c34e78554872", {"fr": "Siphon de sol métallique", "nl": "Metalen vloerputje"}),
 "pipes":    ("photo-1607472586893-edb57bdc0e39", {"fr": "Canalisations et colonnes d'évacuation", "nl": "Leidingen en afvoerkolommen"}),
 "valves":   ("photo-1650551182991-b07558247564", {"fr": "Réseau de canalisations et vannes", "nl": "Netwerk van leidingen en kranen"}),
 "tools":    ("photo-1771122453274-d3270e73cf94", {"fr": "Sac à outils de plombier", "nl": "Gereedschapstas van een loodgieter"}),
}
SVC_PHOTO = {"wc": "wc", "sanibroyeur": "wallwork", "evier": "sink", "lavabo": "siphon", "douche": "bathroom",
             "baignoire": "bath", "cuisine": "pipes", "egout": "sewer", "fosse": "sewer", "siphon": "floordrain", "camera": "pipecam", "plomberie": "pipes"}

def photo_url(key, w=960, h=None):
    return f"https://images.unsplash.com/{PHOTOS[key][0]}?auto=format&fit=crop&w={w}{f'&h={h}' if h else ''}&q=62"

def img(key, L, eager=False, sizes="(max-width: 960px) 100vw, 600px", widths=(480, 800, 1200, 1600)):
    src = ", ".join(f"{photo_url(key, w)} {w}w" for w in widths)
    load = 'fetchpriority="high"' if eager else 'loading="lazy"'
    return f'<img src="{photo_url(key, 1200)}" srcset="{src}" sizes="{sizes}" alt="{e(PHOTOS[key][1][L])}" width="1200" height="800" {load} decoding="async">'

TX = {
 "fr": {
  "h1": "Débouchage 7j/7 à Bruxelles, en Wallonie et en Flandre", "tag": "Un coup de fil, et l'eau file.",
  "slides": [("sink", "01 · Évier & cuisine", "Bouché&nbsp;? <em>On arrive vite.</em>", "Un technicien équipé part dès votre appel, tous les jours de 6h à 21h. Prix annoncé avant de commencer.", "Évier & cuisine"),
             ("bathroom", "02 · WC, douche & salle de bain", "Débouché <em>sans casse.</em>", "Furet électrique et haute pression : on débouche sans abîmer la faïence, le carrelage ni vos tuyaux.", "Salle de bain"),
             ("sewer", "03 · Égout & canalisations", "Égout bouché&nbsp;? <em>Haute pression.</em>", "Haute pression, inspection caméra et rapport pour votre assurance.", "Égout")],
  "avail": ("Technicien disponible", "7j/7, 6h–21h"),
  "intro_chip": "Rapide · Propre · Honnête", "intro_title": "On ne fait pas que déboucher : <em>on règle le problème.</em>",
  "intro_lead": "Chaque intervention commence par comprendre pourquoi ça bloque. On débouche, on vérifie l'écoulement et on vous dit comment éviter que ça recommence.",
  "feat": [("shield", "Techniciens expérimentés", "Des déboucheurs équipés de furets électriques, de pompes haute pression et d'une caméra HD."),
           ("euro", "Prix annoncé avant de commencer", "Le prix est fixé au téléphone. Aucun travail ne démarre sans votre accord."),
           ("file", "Facture pour l'assurance", "Facture officielle avec n° TVA et rapport technique pour votre remboursement.")],
  "hq": ("Zone d'intervention", "Toute la Belgique", "7j/7, 6h–21h"),
  "stats": [("6h–21h", "7 jours sur 7"), ("Gratuit", "Devis sur demande"), ("10 + 1", "Provinces + Bruxelles")],
  "cards_chip": "Nos interventions", "cards_title": "Tous les bouchons, <em>toutes les canalisations.</em>",
  "cards_lead": "Choisissez votre problème : on a le bon matériel pour chacun.",
  "card_eta": "Intervention rapide", "all": "Voir tous les services",
  "steps_chip": "Comment ça se passe", "steps_title": "Comment se passe <em>une intervention.</em>",
  "steps": [("phone", "Vous nous contactez", "Par téléphone ou via le devis express, 7j/7."), ("euro", "Prix annoncé", "On vous donne le prix avant de partir. Vous décidez."),
            ("truck", "Intervention", "Le technicien arrive rapidement, avec tout le matériel."), ("check", "Contrôle & facture", "Test d'écoulement, nettoyage, facture remise sur place.")],
  "diag_chip": "Diagnostic express", "diag_title": "Trois questions, et vous savez <em>quoi faire.</em>",
  "band_title": "Un appel suffit. On se déplace.", "band_lead": "On écoute votre problème, on vous donne le prix au téléphone, et un technicien part chez vous.",
  "photo_credit": "Photos : Unsplash", "menu_home": "Accueil",
 },
 "nl": {
  "h1": "Ontstopping 7/7 in Brussel, Vlaanderen en Wallonië", "tag": "Eén telefoontje, en het loopt weer.",
  "slides": [("sink", "01 · Gootsteen & keuken", "Verstopt? <em>Snel bij je.</em>", "Een uitgeruste technieker vertrekt meteen na je oproep, elke dag van 6 tot 21 uur. Prijs vooraf gekend.", "Gootsteen & keuken"),
             ("bathroom", "02 · Wc, douche & badkamer", "Ontstopt <em>zonder breekwerk.</em>", "Elektrische veer en hogedruk: we ontstoppen zonder tegels, porselein of leidingen te beschadigen.", "Badkamer"),
             ("sewer", "03 · Riool & leidingen", "Riool verstopt? <em>Hogedruk.</em>", "Hogedruk, camera-inspectie en verslag voor je verzekering.", "Riool")],
  "avail": ("Technieker beschikbaar", "7/7, 6–21 uur"),
  "intro_chip": "Snel · Proper · Eerlijk", "intro_title": "We ontstoppen niet alleen: <em>we lossen het probleem op.</em>",
  "intro_lead": "Elke interventie begint met begrijpen waarom het vastzit. We ontstoppen, controleren de afvoer en zeggen je hoe je herhaling voorkomt.",
  "feat": [("shield", "Ervaren techniekers", "Ontstoppers met elektrische veren, hogedrukpompen en een HD-camera."),
           ("euro", "Prijs vooraf gekend", "De prijs wordt telefonisch vastgelegd. Er start niets zonder je akkoord."),
           ("file", "Factuur voor de verzekering", "Officiële factuur met btw-nummer en technisch verslag voor je terugbetaling.")],
  "hq": ("Werkgebied", "Heel België", "7/7, 6–21 uur"),
  "stats": [("6–21 uur", "7 dagen op 7"), ("Gratis", "Offerte op aanvraag"), ("10 + 1", "Provincies + Brussel")],
  "cards_chip": "Onze interventies", "cards_title": "Alle verstoppingen, <em>alle leidingen.</em>",
  "cards_lead": "Kies je probleem: we hebben voor elk het juiste materiaal.",
  "card_eta": "Snelle interventie", "all": "Alle diensten",
  "steps_chip": "Hoe het werkt", "steps_title": "Zo verloopt <em>een interventie.</em>",
  "steps": [("phone", "Je neemt contact op", "Telefonisch of via de snelle offerte, 7/7."), ("euro", "Prijs vooraf", "Je krijgt de prijs voor we vertrekken. Jij beslist."),
            ("truck", "Interventie", "De technieker is er snel, met al het materiaal."), ("check", "Controle & factuur", "Doorlooptest, opkuis, factuur ter plaatse.")],
  "diag_chip": "Snelle diagnose", "diag_title": "Drie vragen, en je weet <em>wat te doen.</em>",
  "band_title": "Eén telefoontje volstaat. Wij komen.", "band_lead": "We luisteren naar je probleem, geven je de prijs aan de telefoon, en een technieker vertrekt naar je toe.",
  "photo_credit": "Foto's: Unsplash", "menu_home": "Home",
 },
}

def chip(t):
    return f'<span class="chip"><i></i>{t}</span>'

def sh(c, title, lead=None, center=False):
    return f'<div class="sh{" center" if center else ""} reveal"><h2>{title}</h2>{f"<p>{lead}</p>" if lead else ""}</div>'

def header(L, alt_url, current=""):
    u = UI[L]
    def _it(s):
        return f'<a href="{url(L, s["slug"][L])}">{ico(s["icon"])}<span>{e(s[L]["name"])}</span></a>'
    items = (f'<span class="dd-h">{"Débouchage" if L == "fr" else "Ontstopping"}</span>' + "".join(_it(s) for s in SERVICES if s["id"] != "plomberie") +
             f'<span class="dd-h">{"Plomberie" if L == "fr" else "Loodgieterij"}</span>' + "".join(_it(s) for s in SERVICES if s["id"] == "plomberie"))
    # 20/12 : interrupteur FR/NL (il s'écrase quand on appuie, puis bascule) ; sans script, c'est un lien normal
    lang_sw = (f'<a class="lang-sw" href="{alt_url}" hreflang="{u["other"]}" lang="{u["other"]}" data-lsw aria-label="{"Nederlandse versie" if L == "fr" else "Version française"}"><span class="ls-t" aria-hidden="true"></span><span class="ls-a{" on" if L == "fr" else ""}">FR</span><span class="ls-b{" on" if L == "nl" else ""}">NL</span></a>')
    hs_ph = "Votre commune ?" if L == "fr" else "Uw gemeente?"
    hsearch = (f'<div class="hsearch" data-hsearch data-home="{url(L)}"><div class="hs-box">'
               f'<button type="button" class="hs-ico" aria-label="{"Vérifier ma commune" if L == "fr" else "Mijn gemeente controleren"}" aria-expanded="false"><svg viewBox="0 0 44 44" fill="none" stroke="currentColor" stroke-width="2.4" aria-hidden="true"><circle cx="20" cy="20" r="7.5"/></svg></button>'
               f'<span class="hs-handle" aria-hidden="true"></span>'
               f'<form class="hs-form" role="search"><input type="search" name="q" placeholder="{hs_ph}" aria-label="{hs_ph}" enterkeyhint="go" autocomplete="address-level2"></form>'
               f'<button type="button" class="hs-x" aria-label="{"Fermer" if L == "fr" else "Sluiten"}"><svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.2" stroke-linecap="round" aria-hidden="true"><path d="M6 6l12 12M18 6 6 18"/></svg></button>'
               f'</div></div>')
    def cur(k): return ' aria-current="page"' if current == k else ""
    solid = " nav-solid" if current == "solid" else ""
    return f'''<a class="skip" href="#main">{"Aller au contenu" if L=="fr" else "Naar de inhoud"}</a>
<header class="nav-wrap on-light{solid}"><div class="wrap"><div class="navbar">
 <a class="brand" href="{url(L)}" aria-label="{BRAND} – {u["home"]}">{LOGO}<span><span class="brand-name">ABS <b>Débouchage</b></span><span class="brand-sub">{"&amp; Plomberie · 7j/7" if L=="fr" else "&amp; Loodgieterij · 7/7"}</span></span></a>
 <nav class="nav" id="nav" aria-label="Navigation">
  <div class="dd"><button type="button" aria-expanded="false" aria-haspopup="true">{u["nav_services"]} {ico("chev")}</button><div class="dd-menu">{items}</div></div>
  <a class="hide-md" href="{url(L)}#zones">{u["nav_zones"]}</a>
  <a class="hide-md" href="{url(L, u["about_slug"])}"{cur("about")}>{u["nav_about"]}</a>
  <a href="{url(L, u["contact_slug"])}"{cur("contact")}>{u["nav_contact"]}</a>
  <a class="lang-m" href="{alt_url}" hreflang="{u["other"]}">{"Nederlands" if L=="fr" else "Français"}</a>
 </nav>
 <div class="lang" role="group" aria-label="Langue / Taal">{lang_sw}</div>
 {hsearch}
 <a class="btn btn-call head-call" href="tel:{PHONE_TEL}" aria-label="{u["call"]} {PHONE_DISPLAY}">{ico("phone")}<span>{PHONE_DISPLAY}</span></a>
 <button class="burger" type="button" aria-label="{u["menu"]}" aria-controls="nav" aria-expanded="false">{ico("menu")}</button>
</div></div></header>'''

def footer(L):
    """Pied de page compact : tous les liens restent présents (référencement), sur moins de place."""
    u = UI[L]; fr = L == "fr"
    svc = "".join(f'<li><a href="{url(L, s["slug"][L])}">{e(s[L]["name"])}</a></li>' for s in SERVICES)
    return f'''<footer class="footer fc"><div class="wrap">
 <div class="fc-top">
  <a class="brand" href="{url(L)}">{LOGO}<span><span class="brand-name">ABS <b>Débouchage</b></span><span class="brand-sub">{e(u["brand_sub"])}</span></span></a>
  <p class="fc-contact fc-c2">{u["foot_hours"]} · <a href="tel:{PHONE_TEL}">{PHONE_DISPLAY}</a> · <a href="mailto:{EMAIL}">{EMAIL}</a></p>
  <p class="fc-social"><a class="fc-gbp" href="{GBP_MAPS_URL}" target="_blank" rel="noopener">{STAR}<span>{GBP_RATING} · {"Avis Google" if fr else "Google-reviews"}</span></a>{"".join(f'<a href="{u_}" target="_blank" rel="noopener" aria-label="{n_} ABS Débouchage">{ico(k_)}</a>' for k_, n_, u_ in SOCIAL if u_)}</p>
 </div>
 <nav class="fc-svc" aria-label="{u["foot_services"]}"><details class="fc-dt" open><summary><h2 class="fh">{u["foot_services"]}</h2>{ico("chev")}</summary><ul>{svc}</ul></details></nav>
 <div class="fc-bottom">
  <p class="fc-legal">© {datetime.date.today().year} {BRAND} · {LEGAL_NAME} · {STREET}, {POSTCODE} {CITY[L]} · {u["vat"]} {VAT}</p>
  <ul class="fc-links fc-guides">{"".join(f'<li><a href="{url(L, g["slug"][L])}">{e(g[L]["nav"])}</a></li>' for g in GUIDES)}</ul>
  <ul class="fc-links"><li><a href="{url(L, u["about_slug"])}">{u["nav_about"]}</a></li><li><a href="{url(L, u["contact_slug"])}">{u["nav_contact"]}</a></li><li><a href="{url(L, u["legal_slug"])}">{u["legal"]}</a></li><li><a href="{url(L, u["privacy_slug"])}">{u["privacy"]}</a></li></ul>
 </div>
</div></footer>
<a class="callb" href="tel:{PHONE_TEL}">{ico("phone")}<span>{u["call_now"]}</span></a>
<nav class="tbar" hidden aria-label="{"Accès rapide" if fr else "Snelle toegang"}">
 <a class="tb-i" href="{url(L, "")}#services">{ico("wrench")}<span>{"Services" if fr else "Diensten"}</span></a>
 <a class="tb-i" href="{url(L, "")}#zones">{ico("pin")}<span>Zones</span></a>
 <a class="tb-call" href="tel:{PHONE_TEL}" aria-label="{u["call"]} {PHONE_DISPLAY}">{ico("phone")}</a>
 <a class="tb-i" href="#diagnostic">{ico("wa")}<span>{"Diagnostic" if fr else "Diagnose"}</span></a>
 <a class="tb-i" href="#faq" data-faq-home="{url(L, "")}#faq">{ico("help")}<span>{"Questions" if fr else "Vragen"}</span></a>
</nav>'''

# ---------------------------------------------------------------- héros diaporama
def hero(L, slides, crumbs=None, extra="", h1=None, cls="", big_h1=False, side=""):
    """slides : liste de (photo, kicker, titre_html, texte, libellé_barre)"""
    u = UI[L]; t = TX[L]
    imgs = "".join(f'<div class="slide{" on" if i==0 else ""}">{img(p, L, eager=(i==0), sizes="100vw", widths=(800, 1280, 1920, 2400))}</div>' for i, (p, *_ ) in enumerate(slides))
    if big_h1:
        txts = "".join(f'<div class="on"><h1 class="t">{ti}</h1><p>{e(tx)}</p></div>' for (_, k, ti, tx, _l) in slides)
    else:
        txts = "".join(f'<div class="{"on" if i==0 else ""}"><span class="k">{k}</span><span class="t">{ti}</span><p>{e(tx)}</p></div>' for i, (_, k, ti, tx, _l) in enumerate(slides))
    prog = ""
    if len(slides) > 1:
        prog = '<ol class="prog">' + "".join(f'<li><button type="button"{" class=on" if i==0 else ""} aria-label="{e(lb)}"><span class="bar"><i></i></span>{e(lb)}</button></li>' for i, (*_, lb) in enumerate(slides)) + '</ol>'
    cr = ""
    if crumbs:
        cr = '<ol class="crumbs">' + "".join((f'<li><a href="{h}">{e(n)}</a></li>' if h else f'<li aria-current="page">{e(n)}</li>') for n, h in crumbs) + '</ol>'
    a1, a2 = t["avail"]
    return f'''<section class="hero {cls}"{" data-slider" if len(slides)>1 else ""}>
 <a class="hp-rev" href="{GBP_MAPS_URL}" target="_blank" rel="noopener">{STAR}<span>{GBP_RATING} · {GBP_COUNT} {"avis Google" if L=="fr" else "Google-reviews"}</span></a>
 <div class="slides">{imgs}</div>
 <div class="wrap hero-inner">
  {'<div class="hero-split"><div class="hero-main">' if side else ""}{cr}
  {"" if big_h1 else f'<h1 class="hlabel"><span class="pulse"></span>{h1 or t["h1"]}</h1>'}
  <div class="slide-txt">{txts}</div>
  {extra}
  {hero_trust(L)}{urgent_card(L, sub=True)}
  {('</div><div class="hero-side">' + side + '</div></div>') if side else ""}
  <div class="hero-foot">{('<div class="prog-wrap">' + prog + '<button type="button" class="pause" aria-pressed="false" aria-label="' + ("Mettre le diaporama en pause" if L=="fr" else "Diavoorstelling pauzeren") + '">' + ico("pause") + '</button></div>') if prog else "<span></span>"}</div>
 </div>
</section>'''


def hero_home(L):
    """Héros de l'accueil : accroche + canalisation animée qui se débouche."""
    u = UI[L]; t = TX[L]
    if L == "fr":
        title = "Ça bloque&nbsp;? <em>On fait sauter le bouchon.</em>"
        lead = "Un technicien chez vous, <b>7j/7</b>, de 6h à 21h.<br>Vous connaissez <b>le prix avant</b> qu'on commence."
        pipe = {"states": ["Bouchon détecté", "Furet électrique en action", "Haute pression", "Débouché · ça s’écoule"], "watch": "Voir le débouchage", "pause": "Mettre l’animation en pause", "play": "Relancer l’animation", "sewer": "Égout →"}
        aria = "Animation : une canalisation bouchée est débouchée par un furet électrique et la haute pression, puis l’eau s’écoule vers l’égout."
        lab, rep = "Vue en coupe", "Rejouer"
    else:
        title = "Zit het vast? <em>Wij krijgen het weer vrij.</em>"
        lead = "Een technieker bij je, <b>7/7</b>, van 6 tot 21 uur.<br>Je kent <b>de prijs vooraf</b>, voor we beginnen."
        pipe = {"states": ["Verstopping gevonden", "Elektrische veer aan het werk", "Hogedruk", "Ontstopt · het loopt weer"], "watch": "Bekijk de ontstopping", "pause": "Animatie pauzeren", "play": "Animatie afspelen", "sewer": "Riool →"}
        aria = "Animatie: een verstopte leiding wordt ontstopt met een elektrische veer en hogedruk, daarna loopt het water weg."
        lab, rep = "Doorsnede", "Opnieuw"
    checks = "".join(f'<li>{ico("check")}{e(c)}</li>' for c in u["chk"])
    checks_ul = f'<ul class="hp-checks">{checks}</ul>' if checks else ""
    a1, a2 = t["avail"]
    return f'''<section class="hero hero-pipe hero-video hv-v3">
 <div class="hv-media hv-photo" aria-hidden="true">
  <picture><img class="hp-photo" src="https://images.unsplash.com/photo-1631048499052-e6d9f305d2c0?auto=format&fit=crop&w=960&q=60" srcset="https://images.unsplash.com/photo-1631048499052-e6d9f305d2c0?auto=format&fit=crop&w=480&q=60 480w, https://images.unsplash.com/photo-1631048499052-e6d9f305d2c0?auto=format&fit=crop&w=720&q=60 720w, https://images.unsplash.com/photo-1631048499052-e6d9f305d2c0?auto=format&fit=crop&w=960&q=60 960w, https://images.unsplash.com/photo-1631048499052-e6d9f305d2c0?auto=format&fit=crop&w=1280&q=60 1280w, https://images.unsplash.com/photo-1631048499052-e6d9f305d2c0?auto=format&fit=crop&w=1920&q=60 1920w" sizes="100vw" alt="" width="2400" height="1800" fetchpriority="high"></picture>
 </div>
 <div class="hp-shade" aria-hidden="true"></div>
 <a class="hp-rev" href="{GBP_MAPS_URL}" target="_blank" rel="noopener">{STAR}<span>{GBP_RATING} · {GBP_COUNT} {"avis Google" if L=="fr" else "Google-reviews"}</span></a>
 {hero_3d(L)}
 <div class="wrap hero-inner hv-inner">
  <div class="hp-copy">
   <h1 class="sr">{t["h1"]}</h1>
   
   <p class="hp-title">{title}</p>
   <p class="hp-lead">{lead}</p>
   {hero_trust(L)}{urgent_card(L)}
   {checks_ul}
  </div>
 </div>
</section>'''

def urgent_card(L, sub=False):
    """20/12 : deux boutons simples (appeler / devis express) et une ligne d'urgence discrète.
    21/12 : même bloc en haut de toutes les pages ; sur les pages intérieures, la ligne ouvre les 3 gestes."""
    fr = L == "fr"
    wa_txt = "Bonjour, j'ai un problème de débouchage. Voici une photo :" if fr else "Hallo, ik heb een verstopping. Hier is een foto:"
    wa = f"https://wa.me/{WHATSAPP}?text=" + quote(wa_txt)
    line = "Ça déborde ? Un technicien part dès votre appel." if fr else "Loopt het over? Een technieker vertrekt meteen na je oproep."
    q = "Pas urgent ? Demander un devis" if fr else "Niet dringend? Offerte aanvragen"
    return f'''<div class="urgc">
  <div class="urgc-a"><a class="btn btn-call btn-lg urgc-call" href="tel:{PHONE_TEL}">{ico("phone")}<span class="urgc-l">{"Appeler maintenant" if fr else "Nu bellen"}<small>{PHONE_DISPLAY}{" · 6h–21h" if fr else " · 6–21 u"}</small></span></a>
   <a class="btn btn-lg urgc-wa urgc-dev" href="#diagnostic">{ico("arrow")}<span>{"Devis express" if fr else "Snelle offerte"}</span></a></div>
  {('<button type="button" class="urgc-f urgc-g" data-urg><span class="urgc-dot" aria-hidden="true"></span><span>' + URG[L]["btn"] + '</span>' + ico("chevr") + '</button>') if sub else ('<p class="urgc-f"><span class="urgc-dot" aria-hidden="true"></span>' + e(line) + '</p>')}
 </div>'''

def hero_3d(L):
    """23/12 : illustration DESSINÉE d'un technicien ABS vu de dos (pas une photo : ABS n'a pas encore de photos réelles),
    cadrée en 5:6 pour l'ordinateur et en bande large pour tablette et téléphone ; petit cadre = détail du dos.
    Étiquette « 7j/7 · 6h–21h » retirée du cadre (Rayane, 23/12)."""
    I = "/assets/img/camionnette"; G = "/assets/img/logo-abs-carre"  # nouveau contenu = nouveau nom (cache 1 an)
    return f'''<div class="h3d" aria-hidden="true" data-h3d>
  <div class="h3d-scene">
   <div class="h3d-plate"></div>
   <div class="h3d-card"><picture><source media="(max-width:1099px)" srcset="{I}-large-700.webp 700w, {I}-large-1100.webp 1100w" sizes="520px" type="image/webp"><img src="{I}-700.webp" srcset="{I}-500.webp 500w, {I}-700.webp 700w" sizes="520px" alt="" width="700" height="840" decoding="async"></picture></div>
   <div class="h3d-card2"><img src="{G}-420.webp" srcset="{G}-300.webp 300w, {G}-420.webp 420w, {G}-640.webp 640w" sizes="220px" alt="" width="420" height="420" decoding="async"></div>
  </div>
 </div>'''

def hero_quick(L):
    """Bas du héros (ordinateur/tablette) : accès direct au bon service, sans chercher."""
    fr = L == "fr"
    items = (("wc", "toilet", "WC", "Wc"), ("evier", "sink", "Évier & lavabo", "Gootsteen & lavabo"),
             ("douche", "shower", "Douche & bain", "Douche & bad"), ("egout", "manhole", "Égout", "Riool"))
    links = "".join(f'<li><a href="{url(L, svc_by_id(i)["slug"][L])}">{ico(ic)}<span>{e(a if fr else b)}</span></a></li>' for i, ic, a, b in items)
    other_txt = "Autre chose\u00a0? <b>Diagnostic express</b>" if fr else "Iets anders? <b>Snelle diagnose</b>"
    q = "Qu'est-ce qui bouche\u00a0?" if fr else "Wat zit er verstopt?"
    lab = "Accès direct par problème" if fr else "Direct naar je probleem"
    return f'''<nav class="hp-quick" aria-label="{lab}"><div class="wrap hq-row">
  <p class="hq-q">{q}</p>
  <ul>{links}<li class="hq-other"><a href="#diagnostic"><span>{other_txt}</span>{ico("arrow")}</a></li></ul>
 </div></nav>'''

# ---------------------------------------------------------------- blocs
def intro_section(L, photo="valves"):
    t = TX[L]
    feats = "".join(f'<li><span class="ic">{ico(i)}</span><div><h3>{e(a)}</h3><p>{e(b)}</p></div></li>' for i, a, b in t["feat"])
    stats = "".join(f"<div><b>{a}</b><span>{b}</span></div>" for a, b in t["stats"])
    h1, h2, h3 = t["hq"]
    return f'''<section class="section intro-sec"><div class="wrap intro">
 <div class="reveal">
  {sh(t["intro_chip"], t["intro_title"], t["intro_lead"])}
  <ul class="feat">{feats}</ul>
  {btn_call(L, "btn-lg", UI[L]["call_now"])}
 </div>
 <div class="hq reveal" data-d="2">
  <div class="hq-ph">{house_svg(L)}</div>
  <div class="hq-body">
   <div class="hq-top"><div><small>{h1}</small><b>{h2}</b></div><span class="badge-ok"><span class="pulse"></span>{h3}</span></div>
   <div class="stats">{stats}</div>
  </div>
 </div>
</div></section>'''

GROUPS = [  # (service principal = lien + animation, autres services de la famille)
 ("wc", ["sanibroyeur"], {"fr": "WC & sanibroyeur", "nl": "Wc & sanibroyeur"},
  {"fr": "Cuvette qui déborde, WC suspendu, broyeur bloqué.", "nl": "Overlopende pot, hangtoilet, geblokkeerde vermaler."}),
 ("evier", ["lavabo", "cuisine"], {"fr": "Évier, lavabo & cuisine", "nl": "Gootsteen, lavabo & keuken"},
  {"fr": "Graisse, cheveux, siphon et conduites de cuisine.", "nl": "Vet, haren, sifon en keukenleidingen."}),
 ("douche", ["baignoire", "siphon"], {"fr": "Douche, bain & siphon de sol", "nl": "Douche, bad & afvoerputje"},
  {"fr": "Eau qui stagne, sans casser le carrelage.", "nl": "Stilstaand water, zonder tegels te breken."}),
 ("egout", ["fosse", "camera"], {"fr": "Égout, fosse septique & caméra", "nl": "Riool, septische put & camera"},
  {"fr": "Refoulement en cave, vidange de fosse, hydrocurage, caméra HD.", "nl": "Terugslag in de kelder, put ledigen, hogedruk, HD-camera."}),
]

TILE_PHOTO = {"wc": "photo-1631048500351-8c0b9c19fa7b", "evier": "photo-1629078692818-c5a0443f4ae3",
              "douche": "photo-1576678433413-202829a1ab98", "egout": "photo-1604762537397-7ef80360533d",
              "fosse": "photo-1697497709686-c433fce09de4", "plomberie": "photo-1542855368-ca6ea825bca2"}
TILE_POS = {"wc": "35% 60%", "evier": "50% 50%", "douche": "50% 40%", "egout": "50% 50%", "fosse": "50% 50%", "plomberie": "50% 50%"}

def tile_photo(key):
    """Vraie photo (Unsplash, licence libre) à la place de l'illustration : plus humain, plus rassurant."""
    u = lambda w: f"https://images.unsplash.com/{TILE_PHOTO[key]}?auto=format&fit=crop&w={w}&h={round(w*.75)}&q=70"
    return (f'<img src="{u(600)}" srcset="{u(400)} 400w, {u(600)} 600w, {u(900)} 900w" '
            f'sizes="(max-width:760px) 50vw, (max-width:1200px) 25vw, 300px" alt="" width="600" height="450" '
            f'loading="lazy" decoding="async" style="object-position:{TILE_POS[key]}">')

DIAG_PHOTO = dict(TILE_PHOTO)

def diag_thumb(key):
    """Petite vraie photo dans les choix du diagnostic ; « Autre problème » garde une icône."""
    if key not in DIAG_PHOTO:
        return ico("help")
    u = lambda w: f"https://images.unsplash.com/{DIAG_PHOTO[key]}?auto=format&fit=crop&w={w}&h={round(w*.7)}&q=68"
    return (f'<span class="d-thumb" aria-hidden="true"><img src="{u(320)}" srcset="{u(220)} 220w, {u(320)} 320w, {u(480)} 480w" '
            f'sizes="(max-width:560px) 45vw, 180px" alt="" width="320" height="224" loading="lazy" decoding="async" '
            f'style="object-position:{TILE_POS.get(key, "50% 50%")}"></span>')

def cards(L, exclude=None):
    """5 tuiles photo (dont la plomberie) : titre court, le problème dit avec les mots du client."""
    TILE = {"wc": (("WC & sanibroyeur", "Wc & sanibroyeur"), ("La cuvette déborde", "De pot loopt over")),
            "evier": (("Évier & lavabo", "Gootsteen & lavabo"), ("L'eau s'écoule mal", "Het water loopt slecht weg")),
            "douche": (("Douche & bain", "Douche & bad"), ("L'eau stagne au fond", "Het water blijft staan")),
            "egout": (("Égout & canalisation", "Riool & leiding"), ("Refoulement en cave", "Terugslag in de kelder")),
            "fosse": (("Fosse septique", "Septische put"), ("Fosse pleine, vidange", "Volle put, ledigen")),
            "plomberie": (("Plomberie", "Loodgieterij"), ("Fuite, robinet, chauffe-eau", "Lek, kraan, boiler"))}
    k = 0 if L == "fr" else 1
    keys = [g[0] for g in GROUPS] + ["fosse", "plomberie"]
    items = []
    for i, main in enumerate(keys):
        s = svc_by_id(main); t, sym = TILE[main]
        items.append(f'''<li class="reveal" data-d="{i}"><a class="tl" href="{url(L, s["slug"][L])}">
 <span class="tl-art tl-photo" aria-hidden="true">{tile_photo(main)}</span>
 <span class="tl-body"><span class="tl-t">{e(t[k])}</span><span class="tl-s">{e(sym[k])}</span></span>
 <span class="tl-go" aria-hidden="true">{ico("arrow")}</span>
</a></li>''')
    return f'<ul class="svc-grid tl-grid tl-5 tl-6">{"".join(items)}</ul>'

PIPE_FX = ('<div class="spw" aria-hidden="true">'
           '<div class="spw-run"><i class="spw-water"></i></div>'
           '<b class="spw-m m1"></b><b class="spw-m m2"></b><b class="spw-m m3"></b>'
           '<svg class="spw-elbow" viewBox="0 0 44 44"><path d="M0 11H11Q33 11 33 33V44" fill="none" stroke="#8796aa" stroke-width="24"/>'
           '<path d="M0 11H11Q33 11 33 33V44" fill="none" stroke="#e6ecf2" stroke-width="20"/>'
           '<path class="spw-ew" d="M0 11H11Q33 11 33 33V44" fill="none" stroke="#38bdf8" stroke-width="13"/>'
           '<path d="M0 6H11Q38 6 38 33V44" fill="none" stroke="#fff" stroke-width="2" opacity=".8"/></svg>'
           '<div class="spw-down"><i class="spw-water"></i></div><b class="spw-flange"></b>'
           '<i class="spw-fall"></i><i class="spw-drop d1"></i><i class="spw-drop d2"></i>'
           '<span class="spw-drain"><i class="r1"></i><i class="r2"></i></span></div>')

def steps_html(items):
    """Liste d'étapes reliées par un tuyau ; l'eau finit dans une grille d'égout."""
    return f'<div class="steps-wrap">{PIPE_FX}<ol class="steps">{items}</ol></div>'

TOOLS = {
 "fr": {"kick": "Notre matériel", "title": "Le bon outil <em>pour chaque bouchon.</em>",
        "lead": "Pas de produit chimique, pas de casse : du matériel professionnel, adapté à votre canalisation.",
        "items": [("furet", "Furet électrique", "WC, évier, lavabo, douche", "Un câble rotatif qui perce et ramène le bouchon, sans abîmer la faïence."),
                  ("hydro", "Hydrocureuse haute pression", "Égouts, colonnes, cuisines", "Un jet d'eau à haute pression qui décolle graisses, calcaire et racines."),
                  ("cam", "Caméra d'inspection HD", "Bouchons à répétition", "On voit l'intérieur du tuyau en direct et on localise le problème.")]},
 "nl": {"kick": "Ons materiaal", "title": "Het juiste gereedschap <em>voor elke verstopping.</em>",
        "lead": "Geen chemische producten, geen breekwerk: professioneel materiaal, aangepast aan je leiding.",
        "items": [("furet", "Elektrische veer", "Wc, gootsteen, lavabo, douche", "Een draaiende kabel die de prop doorboort en verwijdert, zonder het porselein te beschadigen."),
                  ("hydro", "Hogedrukreiniger", "Riolen, kolommen, keukens", "Een krachtige waterstraal die vet, kalk en wortels losmaakt."),
                  ("cam", "HD-inspectiecamera", "Terugkerende verstoppingen", "We zien live in de leiding en lokaliseren het probleem.")]},
}
TOOL_ART = {
 "furet": '''<svg viewBox="0 10 160 74" aria-hidden="true"><rect x="0" y="40" width="160" height="34" rx="6" fill="#0f1824" stroke="#202e3f" stroke-width="2"/>
<path class="ta-clog" d="M112 44c10-3 18 4 18 13s-8 16-18 13c-6-2-8-7-8-13s2-11 8-13z" fill="#8a5a2b"/>
<g class="ta-cable"><path d="M-80 57h170" stroke="#fbbf24" stroke-width="4" stroke-dasharray="6 4" class="ta-spin"/><path d="M90 50l14 7-14 7z" fill="#e2e8f0"/></g>
<rect x="10" y="16" width="34" height="18" rx="5" fill="#1156c7"/><path d="M27 34v23" stroke="#fbbf24" stroke-width="4"/></svg>''',
 "hydro": '''<svg viewBox="0 10 160 74" aria-hidden="true"><rect x="0" y="40" width="160" height="34" rx="6" fill="#0f1824" stroke="#202e3f" stroke-width="2"/>
<g class="ta-jet" stroke="#7dd3fc" stroke-width="3" stroke-linecap="round"><path d="M64 57h40"/><path d="M64 52l34-8"/><path d="M64 62l34 8"/></g>
<g class="ta-dirt" fill="#a3895a"><circle cx="118" cy="50" r="4"/><circle cx="130" cy="62" r="5"/><circle cx="142" cy="52" r="3.5"/></g>
<path d="M0 57h52" stroke="#fbbf24" stroke-width="4"/><path d="M50 51h14l6 6-6 6H50z" fill="#e2e8f0"/></svg>''',
 "cam": '''<svg viewBox="0 10 160 74" aria-hidden="true"><rect x="0" y="40" width="160" height="34" rx="6" fill="#0f1824" stroke="#202e3f" stroke-width="2"/>
<path d="M120 42l6 9-5 6 8 9" fill="none" stroke="#ef4444" stroke-width="2.5" stroke-linecap="round" class="ta-crack"/>
<g class="ta-cam"><polygon points="74,50 118,40 118,74 74,64" fill="#fde047" opacity=".18"/><path d="M0 57h52" stroke="#fbbf24" stroke-width="4"/><rect x="50" y="49" width="22" height="16" rx="4" fill="#e2e8f0"/><circle cx="72" cy="57" r="5" fill="#0ea5e9" stroke="#e2e8f0" stroke-width="2"/></g>
<circle cx="146" cy="20" r="5" fill="#ef4444" class="ta-rec"/></svg>''',
}

def tools_section(L):
    T = TOOLS[L]
    cards = "".join(f'''<li class="tool reveal" data-d="{i}"><div class="tool-art">{TOOL_ART[k]}</div><span class="tool-tag">{e(tag)}</span><h3>{e(n)}</h3><p>{e(d)}</p></li>'''
                    for i, (k, n, tag, d) in enumerate(T["items"]))
    return f'''<section class="section tools-sec" id="materiel"><div class="wrap">
 {sh(T["kick"], T["title"], T["lead"])}
 <ul class="tools">{cards}</ul>
</div></section>'''

def steps_section(L, cls="soft"):
    t = TX[L]
    st = "".join(f'<li class="reveal" data-d="{i}"><span class="num">{ico(ic)}</span><h3>{e(a)}</h3><p>{e(b)}</p></li>' for i, (ic, a, b) in enumerate(t["steps"]))
    return f'<section class="section {cls}"><div class="wrap">{sh(t["steps_chip"], t["steps_title"], center=True)}{steps_html(st)}</div></section>'

def req_cp_map(L):
    """Code postal → commune (pour préremplir la ville). Communes bruxelloises + grandes villes connues du site."""
    m = {}
    for fr_n, nl_n, cp in COMMUNES:
        m.setdefault(cp, fr_n if L == "fr" else nl_n)
    for v in VILLES:
        for cp in v[5]:
            m.setdefault(cp, v[0] if L == "fr" else v[1])
    for c, d in LOCAL.items():
        for cp in d["cp"]:
            m.setdefault(cp, c if L == "fr" else next((n for f, n, _ in COMMUNES if f == c), c))
    return m

def diagnostic(L, pre=None, photo="pipecam"):
    """Demande d'intervention en 6 étapes (remplace l'ancien diagnostic express, même place, même identité).
    L'envoi direct passe par /api/demande (Cloudflare Pages Function) ; tant qu'il n'est pas configuré,
    la demande part par WhatsApp, déjà rédigée, comme avant. Aucun envoi n'est jamais simulé."""
    R = REQ_UI[L]; U = DIAG_UI[L]; t = TX[L]; fr = L == "fr"
    tips = {}
    for s_ in SERVICES:
        tip = s_[L]["tip"]
        for pfx in ("En attendant le technicien : ", "In afwachting van de technieker: ", "En attendant : ", "In afwachting: "):
            if tip.startswith(pfx): tip = tip[len(pfx):]
        tips[s_["id"]] = tip[0].upper() + tip[1:]
    probs = []
    for pid, icon, lfr, lnl, svc_id in REQ_PROBLEMS:
        if pid == "odeurs":
            sits = [[a, (b if fr else c)] for a, b, c in REQ_ODEURS_SITS]
        elif svc_id:
            sits = [[a, (b if fr else c)] for a, b, c in DIAG[svc_id]]
        else:
            sits = []
        probs.append({"id": pid, "label": lfr if fr else lnl, "sits": sits, "tip": tips.get(svc_id) if svc_id else None})
    ui = {k: R[k] for k in ("steps", "step", "urg", "err", "region", "wa", "send", "send_wa", "sending", "edit", "none", "nodesc",
                            "r_prob", "r_urg", "r_loc", "r_desc", "r_photos", "r_contact", "next", "back_recap", "rm", "photo_n", "wa_note",
                            "ok_p", "wait_generic")}
    ui["sent"] = U["sent"]; ui["price_q"] = U["price_q"]
    data = {"lang": L, "probs": probs, "ui": ui, "num": WHATSAPP, "tel": PHONE_DISPLAY, "api": "/api/demande",
            "pre": REQ_PRE.get(pre) if pre else None, "cp": req_cp_map(L)}
    uid = f"rq-{L}-{pre or 'x'}"
    RQ_PH = {k: (TILE_PHOTO[k], TILE_POS[k]) for k in ("wc", "evier", "douche", "egout", "plomberie")}
    RQ_PH.update({"canalisation": ("photo-1607472586893-edb57bdc0e39", "50% 50%"), "odeurs": ("photo-1745265796934-c34e78554872", "50% 50%"),
                  "camera": ("photo-1608094920051-d3a31d5db8db", "50% 45%")})
    def rq_img(pid, icon):
        if pid not in RQ_PH:
            return f'<span class="rq-img rq-img-ic">{ico(icon)}</span>'
        ph, pos = RQ_PH[pid]; u = lambda w: f"https://images.unsplash.com/{ph}?auto=format&fit=crop&w={w}&h={round(w*.62)}&q=65"
        return (f'<span class="rq-img"><img src="{u(260)}" srcset="{u(180)} 180w, {u(260)} 260w, {u(400)} 400w" sizes="(max-width:560px) 30vw, 150px" '
                f'alt="" width="260" height="161" loading="lazy" decoding="async" style="object-position:{pos}"></span>')
    def rq_from(sid):
        pr = next((x["price"] for x in SERVICES if x["id"] == sid), None) if sid else None
        return f'<small class="rq-from">{"dès" if fr else "vanaf"} {pr} €</small>' if pr else ""
    cards = "".join(f'<label class="rq-card"><input type="radio" name="problem" value="{pid}">{rq_img(pid, icon)}<span class="rq-l">{e(lfr if fr else lnl)}{rq_from(sid)}</span></label>'
                    for pid, icon, lfr, lnl, sid in REQ_PROBLEMS)
    urg = "".join(f'<label class="rq-urg rq-u-{k}"><input type="radio" name="urgency" value="{k}"><span class="rq-ui">{ico(ic)}</span><span class="rq-ut"><b>{e(a)}</b><small>{e(b)}</small></span></label>'
                  for k, ic in (("urgent", "alert"), ("soon", "clock"), ("quote", "file")) for a, b in [R["urg"][k]])
    steps_bar = "".join("<i></i>" for _ in R["steps"])
    call = lambda cls, label: f'<a class="btn btn-call {cls}" href="tel:{PHONE_TEL}">{ico("phone")}<span>{label}</span></a>'
    nav = lambda n, last=False: (f'<div class="rq-nav">' + (f'<button type="button" class="rq-back" data-back>{ico("chevl")}{R["back"]}</button>' if n > 1 else '<span></span>')
                                + f'<button type="button" class="btn rq-next" data-next><span data-nextlbl>{R["next"]}</span>{ico("arrow")}</button></div>')
    def field(name, label, typ="text", ph="", ac="", extra="", opt=False, hint=""):
        hid = f"{uid}-{name}-h"; eid = f"{uid}-{name}-e"
        return (f'<div class="rq-f"><label for="{uid}-{name}">{e(label)}{f" <small>({R["opt"]})</small>" if opt else ""}</label>'
                f'<input id="{uid}-{name}" name="{name}" type="{typ}" placeholder="{e(ph)}"{f" autocomplete={chr(34)}{ac}{chr(34)}" if ac else ""} {extra} aria-describedby="{eid}{f" {hid}" if hint else ""}">'
                + (f'<p class="rq-fh" id="{hid}">{e(hint)}</p>' if hint else "") + f'<p class="rq-err" id="{eid}" data-err="{name}"></p></div>')
    priv = url(L, UI[L]["privacy_slug"])
    return f'''<section class="section dark diag-sec on-dark" id="diagnostic">
 <div class="bgimg" aria-hidden="true">{img(photo, L, sizes="100vw", widths=(800, 1600))}</div>
 <div class="wrap diag-wrap">
  <div class="diag-aside reveal">
   {sh(t["diag_chip"], R["aside_t"], "")}
   <ul class="dg-get">{"".join(f'<li><span class="dg-i">{ico(ic)}</span><span><b>{e(a)}</b> {e(b)}</span></li>' for ic, a, b in R["aside"])}</ul>
  </div>
  <div class="diag rq reveal" data-d="2" data-req='{e(json.dumps(data, ensure_ascii=False), quote=True)}'>
   <div class="rq-head"><div class="rq-title"><h3>{R["box"]}</h3></div>
</div>
   <div class="rq-prog" aria-hidden="true">{steps_bar}</div>
   <p class="rq-steplbl" aria-live="polite"><span data-steplabel>{R["step"].replace("{n}", "1").replace("{t}", str(len(R["steps"])))}</span> · <b data-stepname>{R["steps"][0]}</b></p>
   <form class="rq-form" novalidate data-form>
    <div class="rq-hp" aria-hidden="true"><label>Website<input type="text" name="website" tabindex="-1" autocomplete="off"></label></div>

    <fieldset class="rq-p" data-p="1"><legend class="rq-q" tabindex="-1">{R["q1"]}</legend><p class="rq-hint">{R["h1"]}</p>
     <div class="rq-grid">{cards}</div><p class="rq-err" data-err="problem" role="alert"></p>{nav(1)}</fieldset>

    <fieldset class="rq-p" data-p="2" hidden><legend class="rq-q" tabindex="-1">{R["q2"]}</legend><p class="rq-hint">{R["h2"]}</p>
     <div class="rq-sits" data-sitsbox hidden><p class="rq-sl">{R["sits"]}</p><div class="rq-chips" data-sits></div></div>
     <div class="rq-urgs">{urg}</div><p class="rq-err" data-err="urgency" role="alert"></p>
     <div class="rq-alert" data-urgbox hidden><p>{R["urg_call"]}</p>{call("rq-alert-call", R["call_now"])}
      <details class="rq-tip"><summary>{R["wait"]}{ico("chev")}</summary><p data-tip></p></details></div>
     <div class="rq-row">{field("cp", R["cp"], "text", R["cp_ph"], "postal-code", 'inputmode="numeric" maxlength="4" pattern="[0-9]{4}" required')}{field("city", R["city"], "text", R["city_ph"], "address-level2", 'maxlength="80" required')}</div>
     <details class="rq-more"><summary>{"Ajouter une adresse, un détail ou des photos" if fr else "Adres, details of foto's toevoegen"} <small>({R["opt"]})</small>{ico("chev")}</summary>
      {field("addr", R["addr"], "text", R["addr_ph"], "street-address", 'maxlength="160"', opt=True, hint=R["addr_hint"])}
      <div class="rq-f"><label for="{uid}-desc">{R["desc"]} <small>({R["opt"]})</small></label><textarea id="{uid}-desc" name="desc" rows="3" maxlength="1500" placeholder="{e(R["desc_ph"])}" aria-describedby="{uid}-desc-h"></textarea><p class="rq-fh" id="{uid}-desc-h">{R["desc_hint"]}</p></div>
      <ul class="rq-thumbs" data-thumbs></ul>
      <label class="rq-add" data-addbtn><input class="rq-file" type="file" accept="image/*" multiple data-file><span>{ico("camera")}<b data-addlbl>{R["add"]}</b><small data-addcount>0 / 4</small></span></label>
      <p class="rq-err" data-err="photos" role="alert"></p>
     </details>
     {nav(2)}</fieldset>

    <fieldset class="rq-p" data-p="3" hidden><legend class="rq-q" tabindex="-1">{R["q5"]}</legend><p class="rq-hint">{R["h5"]}</p>
     {field("name", R["name"], "text", R["name_ph"], "name", 'maxlength="80" required')}
     <div class="rq-row">{field("tel", R["tel"], "tel", R["tel_ph"], "tel", 'inputmode="tel" maxlength="25" required')}{field("mail", R["mail"], "email", R["mail_ph"], "email", 'maxlength="120"', opt=True)}</div>
     <div class="rq-f rq-consent"><label class="rq-check"><input type="checkbox" name="consent" value="1" aria-describedby="{uid}-consent-e"><span>{R["consent"]} <a href="{priv}" target="_blank" rel="noopener">{R["privacy"]}</a>.</span></label><p class="rq-err" id="{uid}-consent-e" data-err="consent"></p></div>
     <div class="rq-recap" data-recap></div>
     <p class="rq-price">{ico("euro")}<span>{U["price_q"]}</span></p>
     <div class="rq-callbox" data-callbox hidden><p class="rq-callbox-t">{R["call_fast"]}</p>{call("rq-call-big", R["call_now"])}<p class="rq-or">{R["or_wa"]}</p></div>
     <div class="rq-nav rq-nav-end"><button type="button" class="rq-back" data-back>{ico("chevl")}{R["back"]}</button>
      <button type="submit" class="btn rq-send" data-submit><span data-sendlbl>{R["send"]}</span>{ico("arrow")}</button></div>
     <p class="rq-note" data-wanote hidden>{R["wa_note"]}</p>
     <p class="rq-holdrow"><button type="button" class="rq-hold" data-hold><span class="rq-hold-f"></span><span class="rq-hold-l" data-holdlbl="{"Maintenir pour tout effacer" if fr else "Ingedrukt houden om alles te wissen"}" data-holdgo="{"Continuez…" if fr else "Blijf drukken…"}" data-holdearly="{"Trop tôt…" if fr else "Te vroeg…"}">{"Maintenir pour tout effacer" if fr else "Ingedrukt houden om alles te wissen"}</span></button></p><p class="rq-note rq-sms" data-smsline hidden>{"Pas de WhatsApp ?" if fr else "Geen WhatsApp?"} <a href="sms:+{WHATSAPP}" data-sms>{"Envoyer la même demande par SMS" if fr else "Stuur dezelfde aanvraag per sms"}</a></p><p class="rq-note rq-sent" data-wasent role="status" hidden></p></fieldset>

    <div class="rq-p rq-done" data-p="ok" hidden tabindex="-1">
     <span class="rq-done-ic">{ico("check")}</span><h4 class="rq-q" tabindex="-1">{R["ok_t"]}</h4><p data-okp></p>
     <dl class="rq-ref"><div><dt>{R["ok_id"]}</dt><dd data-okid></dd></div><div><dt>{R["ok_at"]}</dt><dd data-okat></dd></div></dl>
     <div class="rq-alert" data-okurg hidden><p>{R["ok_urgent"]}</p>{call("rq-alert-call", R["call_now"])}</div>
     <details class="rq-tip" data-oktipbox><summary>{R["wait"]}{ico("chev")}</summary><p data-oktip></p></details>
     <button type="button" class="rq-back rq-new" data-new>{R["new"]}</button></div>

    <div class="rq-p rq-done rq-ko" data-p="ko" hidden tabindex="-1">
     <span class="rq-done-ic">{ico("alert")}</span><h4 class="rq-q" tabindex="-1">{R["ko_t"]}</h4><p>{R["ko_p"]}</p>
     <div class="rq-ko-a"><button type="button" class="btn btn-wa" data-kowa>{ico("wa")}<span>{R["send_wa"]}</span></button>{call("", R["call_now"])}</div>
     <button type="button" class="rq-back" data-retry>{ico("chevl")}{R["ko_retry"]}</button></div>
   </form>
   <noscript><div class="diag-noscript"><p style="margin-bottom:12px">{R["noscript"]}</p>{btn_call(L, "btn-lg", PHONE_DISPLAY)}</div></noscript>
  </div>
 </div>
</section>'''

PRICE_TX = {
 "fr": {"kick": "Tarifs transparents", "title": "Comment on fixe <em>votre prix</em>",
        "lead": "Chaque bouchon est différent. On regarde votre situation, puis on vous annonce le prix avant de commencer.",
        "f_title": "Ce qui fait varier le prix",
        "factors": [("pipes", "Le type de bouchon", "Un siphon de lavabo ou une colonne d'égout, ce n'est pas le même travail."),
                    ("pin", "L'accès", "Étage, regard extérieur, cave ou faux plafond."),
                    ("gauge", "Le matériel nécessaire", "Furet, haute pression ou caméra d'inspection."),
                    ("clock", "Le moment de l'intervention", "En semaine, en soirée ou le week-end.")],
        "e_title": "Nos engagements", "e_lead": "Ce qui ne change jamais, quelle que soit l'intervention :",
        "eng": ["Le prix est annoncé avant de commencer", "Aucun travail sans votre accord", "Pas de frais cachés sur la facture",
                "Facture officielle avec n° TVA pour votre assurance"],
        "cta": "Recevoir mon prix", "or": "ou appelez le"},
 "nl": {"kick": "Transparante prijzen", "title": "Hoe we <em>je prijs</em> bepalen",
        "lead": "Elke verstopping is anders. We bekijken je situatie en geven je de prijs voordat we beginnen.",
        "f_title": "Wat de prijs beïnvloedt",
        "factors": [("pipes", "Het soort verstopping", "Een lavabosifon of een rioolkolom is niet hetzelfde werk."),
                    ("pin", "De toegang", "Verdieping, buitenput, kelder of vals plafond."),
                    ("gauge", "Het nodige materiaal", "Veer, hogedruk of inspectiecamera."),
                    ("clock", "Het moment van de interventie", "Doordeweeks, 's avonds of in het weekend.")],
        "e_title": "Onze beloftes", "e_lead": "Wat nooit verandert, welke interventie ook:",
        "eng": ["De prijs wordt vooraf meegedeeld", "Geen werk zonder je akkoord", "Geen verborgen kosten op de factuur",
                "Officiële factuur met btw-nummer voor je verzekering"],
        "cta": "Mijn prijs ontvangen", "or": "of bel"},
}

# icônes animées de la partie Tarifs (SVG, animation CSS en continu)
PF_ICONS = {
 "pipes": '<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M2 7h9a6 6 0 0 1 6 6v9" fill="none" stroke="#7aa7c7" stroke-width="5" stroke-linecap="round"/><path d="M2 7h9a6 6 0 0 1 6 6v9" fill="none" stroke="#fff" stroke-width="3" stroke-linecap="round"/><path class="pfa-flow" d="M2 7h9a6 6 0 0 1 6 6v9" fill="none" stroke="#0ea5e9" stroke-width="2.4" stroke-linecap="round"/></svg>',
 "pin": '<svg viewBox="0 0 24 24" aria-hidden="true"><ellipse class="pfa-shadow" cx="12" cy="21" rx="4" ry="1.3" fill="#0369a1" opacity=".3"/><g class="pfa-pin"><path d="M12 19s-6-5.5-6-10a6 6 0 0 1 12 0c0 4.5-6 10-6 10z" fill="#0369a1"/><circle cx="12" cy="9" r="2.3" fill="#fff"/></g></svg>',
 "gauge": '<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M4 17a8 8 0 1 1 16 0" fill="none" stroke="#7aa7c7" stroke-width="2.2" stroke-linecap="round"/><path d="M16.5 10.5 18 9" stroke="#ef4444" stroke-width="2.2" stroke-linecap="round"/><g class="pfa-needle"><path d="M12 17 12 9.5" stroke="#0369a1" stroke-width="2.4" stroke-linecap="round"/></g><circle cx="12" cy="17" r="2" fill="#0369a1"/></svg>',
 "clock": '<svg viewBox="0 0 24 24" aria-hidden="true"><circle class="pfa-face" cx="12" cy="12.5" r="8.5" fill="none" stroke-width="2.2"/><g class="pfa-h"><path d="M12 12.5V8.5" stroke-width="2.4" stroke-linecap="round"/></g><g class="pfa-m"><path d="M12 12.5V6" stroke-width="1.8" stroke-linecap="round"/></g><circle class="pfa-sun" cx="19.5" cy="4.5" r="2.6" fill="#f59e0b"/><path class="pfa-moon" d="M20.8 2.4a3 3 0 1 0 1.6 4.6 2.4 2.4 0 0 1-1.6-4.6z" fill="#e2e8f0"/></svg>',
}

ENG_TX = {
 "fr": {"kick": "Garanti sur chaque intervention", "ring": "PRIX ANNONCÉ · ZÉRO SURPRISE · GARANTI · ",
        "items": [("euro", "Prix annoncé avant de commencer", "Au téléphone ou sur WhatsApp, avant le départ du technicien."),
                  ("check", "Aucun travail sans votre accord", "Vous validez le prix, puis on commence. Jamais l'inverse."),
                  ("file", "Pas de frais cachés", "Le prix annoncé est celui qui figure sur la facture."),
                  ("shield", "Facture pour votre assurance", "Officielle, avec n° TVA et rapport technique.")],
        "r1": "Prix annoncé = prix facturé", "r2": "Surprise : 0,00 €", "r_aria": "Le prix annoncé est le prix facturé : aucune surprise"},
 "nl": {"kick": "Gegarandeerd bij elke interventie", "ring": "PRIJS VOORAF · GEEN VERRASSING · GARANTIE · ",
        "items": [("euro", "Prijs vooraf meegedeeld", "Telefonisch of via WhatsApp, voordat de technieker vertrekt."),
                  ("check", "Geen werk zonder je akkoord", "Jij keurt de prijs goed, dan beginnen we. Nooit andersom."),
                  ("file", "Geen verborgen kosten", "De meegedeelde prijs staat op de factuur."),
                  ("shield", "Factuur voor je verzekering", "Officieel, met btw-nummer en technisch verslag.")],
        "r1": "Meegedeelde prijs = gefactureerde prijs", "r2": "Verrassing: € 0,00", "r_aria": "De meegedeelde prijs is de gefactureerde prijs: geen verrassingen"},
}

def prices_section(L, cls=""):
    T = PRICE_TX[L]
    facts = "".join(f'<li class="reveal" data-d="{i}"><span class="pf-ic pf-{ic}">{PF_ICONS[ic]}</span><div><h4>{e(a)}</h4><p>{e(b)}</p></div></li>'
                    for i, (ic, a, b) in enumerate(T["factors"]))
    E = ENG_TX[L]
    eng = "".join(f'''<li style="--i:{i}"><span class="pe-ic" aria-hidden="true">{ico(ic)}</span><div><b>{e(t)}</b><small>{e(d)}</small></div></li>'''
                  for i, (ic, t, d) in enumerate(E["items"]))
    ring = E["ring"]
    seal = (f'''<svg class="pe-seal" viewBox="0 0 120 120" aria-hidden="true"><defs><path id="pe-ring" d="M60 60m-46 0a46 46 0 1 1 92 0a46 46 0 1 1-92 0"/></defs>'''
            f'''<circle cx="60" cy="60" r="57" fill="none" stroke="url(#pe-g)" stroke-width="2"/><linearGradient id="pe-g" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="#5488f7"/><stop offset="1" stop-color="#38bdf8"/></linearGradient>'''
            f'''<g class="pe-ringtxt"><text><textPath href="#pe-ring" startOffset="0" textLength="286" lengthAdjust="spacingAndGlyphs">{e(ring)}</textPath></text></g>'''
            f'''<circle cx="60" cy="60" r="31" fill="#0c1620" stroke="rgba(255,255,255,.12)"/><path d="M60 42l14 5v10c0 9-6 16-14 19-8-3-14-10-14-19V47z" fill="none" stroke="#5488f7" stroke-width="3" stroke-linejoin="round"/><path d="M53.5 59.5l4.5 4.5 8.5-9" fill="none" stroke="#4ade80" stroke-width="3" stroke-linecap="round" stroke-linejoin="round"/></svg>''')
    fr = L == "fr"
    kick, title, lead = (("Le résultat", "Avant / <em>après</em>", "Un écoulement rétabli, des tuyaux propres, et un rapport pour votre assurance.") if fr else
                         ("Het resultaat", "Voor / <em>na</em>", "Een vrije afvoer, propere leidingen en een verslag voor je verzekering."))
    return f'''<section class="section {cls}" id="resultat"><div class="wrap pricing">
 <div class="pr-left">
  {sh(kick, title, lead)}
  {btn_call(L, "btn-lg", UI[L]["call_now"])}
 </div>
 {compare_html(L, ico, T["cta"], PHONE_TEL, PHONE_DISPLAY, T["or"])}
</div></section>'''

PERI_CP = {"Zaventem": "1930", "Vilvorde": "1800", "Dilbeek": "1700", "Drogenbos": "1620", "Kraainem": "1950",
           "Wezembeek-Oppem": "1970", "Machelen": "1830", "Grimbergen": "1850"}

PROV_CP = {"bxl": [(1000, 1299)], "bw": [(1300, 1499)], "vb": [(1500, 1999), (3000, 3499)], "an": [(2000, 2999)],
           "li": [(3500, 3999)], "lg": [(4000, 4999)], "na": [(5000, 5999)], "ha": [(6000, 6599), (7000, 7999)],
           "lu": [(6600, 6999)], "wv": [(8000, 8999)], "ov": [(9000, 9999)]}

def zone_map(L):
    """Carte des provinces belges (toute la Belgique), dessinée dans la page."""
    from map_be import MAP_BE
    fr = L == "fr"
    paths = "".join(f'<path class="zm-bxl{" zm-home" if pid == "bxl" else ""}" d="{d}" data-z="{pid}" data-n="{e(nfr if fr else nnl)}" data-cp="{cp}" data-x="{x}" data-y="{y}" style="--i:{i}"/>'
                    for i, (pid, nfr, nnl, cp, d, (x, y)) in enumerate(MAP_BE["prov"]))
    from map_be import RIVERS, BXL
    hx, hy = BXL
    RLAB = {"Meuse": (372, 300), "Escaut": (226, 112)}
    lbl = "Carte de la zone d'intervention : toute la Belgique, Bruxelles, Wallonie et Flandre" if fr else "Kaart van het werkgebied: heel België, Brussel, Vlaanderen en Wallonië"
    return f'''<div class="zm-stage flat be"><svg class="zm-svg" viewBox="0 0 {MAP_BE["w"]} {MAP_BE["h"]}" role="img" aria-label="{e(lbl)}" preserveAspectRatio="xMidYMid meet">
<defs><clipPath id="be-clip">{"".join(f'<path d="{d}"/>' for pid, a, b2, cp, d, c in MAP_BE["prov"])}</clipPath></defs>
<g class="zm-shapes" aria-hidden="true">{paths}</g>
<g class="zm-rivers" clip-path="url(#be-clip)" aria-hidden="true">{"".join(f'<path class="rv rv{k}" d="{d}"/><path class="rv-f rv{k}" d="{d}" style="animation-delay:-{i*0.7:.1f}s"/>' for i, (n, d, k) in enumerate(RIVERS))}</g>
<g class="zm-rlab" aria-hidden="true"><text x="{RLAB["Meuse"][0]}" y="{RLAB["Meuse"][1]}">{"Meuse" if fr else "Maas"}</text><text x="{RLAB["Escaut"][0]}" y="{RLAB["Escaut"][1]}">{"Escaut" if fr else "Schelde"}</text></g>
<g class="zm-cap" aria-hidden="true" transform="translate({BXL[0]} {BXL[1]})"><path class="zc-star" d="M0-9l2.6 5.6 6.1.7-4.5 4.2 1.2 6.1L0 4.6l-5.4 3 1.2-6.1-4.5-4.2 6.1-.7z"/><text class="zc-t" x="12" y="-8">{"Bruxelles-Capitale" if fr else "Brussel-Hoofdstad"}</text></g>
<g class="zm-base" aria-hidden="true"><circle class="zb-r" cx="{hx}" cy="{hy}" r="8"/><circle class="zb-r r2" cx="{hx}" cy="{hy}" r="8"/><circle class="zb-d" cx="{hx}" cy="{hy}" r="5"/></g>
<g class="zm-pipe" aria-hidden="true"><path class="zm-pipe-c" pathLength="100"/><path class="zm-pipe-w"/></g>
<g class="zm-pin" aria-hidden="true" transform="translate({hx} {hy})"><ellipse class="zm-rip" rx="20" ry="7"/><ellipse class="zm-rip r2" rx="20" ry="7"/><g class="zm-drop"><g transform="scale(1.4)"><path d="M0 -2C-7 -11-10 -17-10 -22a10 10 0 0 1 20 0c0 5-3 11-10 20z"/><path class="zm-shine" d="M-4.5 -24a5 5 0 0 1 3-4"/></g></g><text class="zm-lbl" y="-56" text-anchor="middle"></text></g>
</svg></div>'''

def faq_html(items):
    return '<div class="faq">' + "".join(f'<details class="reveal"><summary>{e(q)}{ico("chev")}</summary><p>{e(a)}</p></details>' for q, a in items) + '</div>'

# FAQ de l'accueil : les questions qu'on pose vraiment au téléphone, rangées par thème
# phrase de prix des questions fréquentes (accueil et villes), vide si les prix sont masqués
_MINP = min((x["price"] for x in SERVICES if x["price"]), default=None)
FAQ_FROM = {"fr": f"À partir de {_MINP} €, TVA 6 % comprise, plus 50 € de déplacement. " if _MINP else "",
            "nl": f"Vanaf {_MINP} €, btw 6 % inbegrepen, plus 50 € verplaatsing. " if _MINP else ""}
HOME_FAQ = {
 "fr": [
  ("Prix et délai", [
   ("Combien coûte un débouchage ?", FAQ_FROM["fr"] + "Ça dépend de ce qui bouche et où : un siphon d'évier ne demande pas le même travail qu'une colonne d'immeuble. Décrivez-nous la situation au téléphone ou via le diagnostic : on vous annonce le prix avant de se déplacer, et c'est ce prix-là qui figure sur la facture."),
   ("Faites-vous aussi de la plomberie ?", "Oui. En plus du débouchage, nous faisons de la plomberie (fuites, robinetterie, sanitaires, chauffe-eau…), 7j/7 et dans les mêmes zones. Toujours sur devis gratuit, annoncé avant les travaux."),
   ("En combien de temps arrivez-vous ?", "Ça dépend de votre commune et de l'heure. Au téléphone, on vous donne une heure d'arrivée estimée, pas une promesse vague."),
  ]),
  ("Qui paie ?", [
   ("Je suis locataire : c'est à moi ou au propriétaire de payer ?", "En général, un bouchon causé par l'usage (cheveux, graisse, lingettes) est à charge du locataire. Si la cause vient de l'installation elle-même (tuyau cassé, pente insuffisante, racines), c'est plutôt au propriétaire. Notre rapport indique la cause du bouchon, ce qui aide à trancher."),
   ("Mon assurance rembourse-t-elle le débouchage ?", "Le plus souvent, l'assurance habitation couvre les dégâts causés par l'eau (sol, plafond, murs), pas le débouchage lui-même. Certains contrats incluent une assistance plomberie : vérifiez le vôtre. On vous remet une facture avec n° TVA et un rapport pour votre dossier."),
   ("En appartement, c'est à moi ou au syndic d'appeler ?", "Si le bouchon est dans votre logement (évier, WC, douche), c'est à vous. Si plusieurs appartements sont touchés ou si l'eau remonte chez vous depuis les étages, c'est souvent la colonne commune : prévenez le syndic. On intervient pour l'un comme pour l'autre."),
  ]),
  ("En attendant le technicien", [
   ("Je peux verser du déboucheur chimique en attendant ?", "On vous le déconseille. Ces produits abîment les joints et les tuyaux en PVC, ils viennent rarement à bout d'un vrai bouchon, et ils restent dans l'eau stagnante, ce qui est dangereux pour vous et pour le technicien. Une ventouse et de l'eau chaude, pas bouillante, font moins de dégâts."),
   ("Ça sent l'égout mais rien n'est bouché, c'est normal ?", "Souvent, c'est un siphon qui s'est vidé, par exemple un siphon de sol ou une douche peu utilisés : faites couler un peu d'eau pour le remplir. Si l'odeur revient vite ou s'accompagne de glouglous, il peut y avoir un bouchon plus loin ou un problème de ventilation, et un contrôle s'impose."),
  ]),
  ("Pendant et après", [
   ("Faudra-t-il casser quelque chose ?", "Presque jamais. On débouche au furet électrique ou à la haute pression, en passant par les accès existants : siphon, regard, bouchon de visite. Si la caméra montre un tuyau cassé, on vous montre les images et on vous explique avant de proposer quoi que ce soit."),
  ]),
 ],
 "nl": [
  ("Prijs en tijd", [
   ("Doen jullie ook loodgieterswerk?", "Ja. Naast ontstopping doen we ook loodgieterswerk (lekken, kranen, sanitair, boilers…), 7/7 en in dezelfde regio. Altijd op gratis offerte, vooraf meegedeeld."),
   ("Hoeveel kost een ontstopping?", FAQ_FROM["nl"] + "Dat hangt af van wat verstopt is en waar: een gootsteensifon is ander werk dan een afvoerkolom in een gebouw. Beschrijf de situatie aan de telefoon of via de diagnose: we geven je de prijs voor we vertrekken, en die prijs staat op de factuur."),
   ("Hoe snel zijn jullie ter plaatse?", "Dat hangt af van je gemeente en het uur. Aan de telefoon krijg je een geschat aankomstuur, geen vage belofte."),
  ]),
  ("Wie betaalt?", [
   ("Ik huur: betaal ik of de eigenaar?", "Meestal is een verstopping door gebruik (haren, vet, doekjes) ten laste van de huurder. Ligt de oorzaak bij de installatie zelf (gebroken buis, te weinig verval, wortels), dan is het eerder voor de eigenaar. Ons verslag vermeldt de oorzaak, wat helpt om te beslissen."),
   ("Betaalt mijn verzekering de ontstopping terug?", "Meestal dekt de woningverzekering de waterschade (vloer, plafond, muren), niet de ontstopping zelf. Sommige contracten bevatten loodgietersbijstand: kijk je polis na. Je krijgt een factuur met btw-nummer en een verslag voor je dossier."),
   ("In een appartement: bel ik of de syndicus?", "Zit de verstopping in je eigen woning (gootsteen, wc, douche), dan bel jij. Zijn meerdere appartementen getroffen of komt het water van boven, dan is het vaak de gemeenschappelijke kolom: verwittig de syndicus. We komen voor allebei."),
  ]),
  ("In afwachting van de technieker", [
   ("Mag ik intussen een chemische ontstopper gebruiken?", "Liever niet. Die producten beschadigen dichtingen en pvc-buizen, lossen een echte verstopping zelden op en blijven in het stilstaande water, wat gevaarlijk is voor jou en de technieker. Een ontstopper met zuignap en warm water, geen kokend water, doen minder schade."),
   ("Het ruikt naar riool maar niets is verstopt, is dat normaal?", "Vaak is een sifon drooggevallen, bijvoorbeeld een vloerputje of een weinig gebruikte douche: laat wat water lopen om hem te vullen. Komt de geur snel terug of hoor je geborrel, dan zit er misschien verderop een verstopping of een ventilatieprobleem, en is een controle nodig."),
  ]),
  ("Tijdens en na", [
   ("Moet er iets opengebroken worden?", "Bijna nooit. We ontstoppen met een elektrische veer of hogedruk, via de bestaande toegangen: sifon, putje, ontstoppingsstop. Toont de camera een gebroken buis, dan laten we je de beelden zien en leggen we het uit voor we iets voorstellen."),
  ]),
 ],
}

def faq_section(L, items, title=None, cls="", groups=None):
    """FAQ : liste des questions + réponse à côté (ordinateur), accordéon (mobile). Sans JS : accordéon."""
    u = UI[L]; fr = L == "fr"
    groups = groups or [(None, items)]
    n = 0; lst = ""
    for g, qs in groups:
        if g: lst += f'<p class="fq-g">{e(g)}</p>'
        for q, a in qs:
            n += 1
            lst += (f'<details class="fq-i" id="faq-{n}"{f' data-g="{e(g)}"' if g else ""}><summary><span class="fq-q">{e(q)}</span>{ico("chev")}</summary>'
                    f'<div class="fq-a"><p>{e(a)}</p></div></details>')
    lead = ("Ce qu'on veut savoir avant d'appeler, avec des réponses franches." if fr
            else "Wat je wilt weten voor je belt, met eerlijke antwoorden.")
    more_t = "Pas trouvé votre réponse ?" if fr else "Je antwoord niet gevonden?"
    more_p = "Posez-la directement à un technicien." if fr else "Vraag het rechtstreeks aan een technieker."
    more = (f'<div class="fq-more"><p><b>{more_t}</b> {more_p}</p><div class="fq-more-a">'
            f'<a class="fq-link" href="tel:{PHONE_TEL}">{ico("phone")}{"Appeler" if L == "fr" else "Bellen"}</a>'
            f'<a class="fq-link" href="https://wa.me/{WHATSAPP}" target="_blank" rel="noopener">{ico("wa")}WhatsApp</a></div></div>')
    return f'''<section class="section fq-sec {cls}" id="faq"><div class="wrap">
 <div class="fq-head reveal"><h2>{title or u["f_title"]}</h2><p>{lead}</p></div>
 <div class="fq" data-fq>
  <div class="fq-list">{lst}{f'<button type="button" class="fq-all" data-fqall>{"Voir les" if fr else "Bekijk de"} {n - 4} {"autres questions" if fr else "andere vragen"}{ico("chev")}</button>' if n > 5 else ""}</div>
  <div class="fq-side"><div class="fq-panel" aria-live="polite" hidden></div>{more}</div>
 </div>
</div></section>'''

def band(L):
    t = TX[L]; fr = L == "fr"
    waves = ('<div class="band-fx" aria-hidden="true"><svg class="w1" viewBox="0 0 2880 60" preserveAspectRatio="none"><path d="M0 30Q180 0 360 30T720 30T1080 30T1440 30T1800 30T2160 30T2520 30T2880 30V60H0Z" fill="rgba(255,255,255,.08)"/></svg>'
             '<svg class="w2" viewBox="0 0 2880 60" preserveAspectRatio="none"><path d="M0 30Q180 0 360 30T720 30T1080 30T1440 30T1800 30T2160 30T2520 30T2880 30V60H0Z" fill="rgba(22,65,127,.35)"/></svg></div>')
    facts = (("Prix annoncé avant", "Facture avec n° TVA", "Toute la Belgique") if fr else
             ("Prijs vooraf gekend", "Factuur met btw-nr.", "Heel België"))
    li = "".join(f'<li>{ico("check")}{e(x)}</li>' for x in facts)
    kick = "Ligne d'urgence 7j/7" if fr else "Spoedlijn 7/7"
    plate_k = "Appelez directement" if fr else "Bel ons rechtstreeks"
    plate_s = "Tous les jours de 6h à 21h, week-end compris." if fr else "Elke dag van 6 tot 21 uur, ook in het weekend."
    call = "Appeler maintenant" if fr else "Nu bellen"
    diag = "ou demandez un devis express (1 min)" if fr else "of vraag een snelle offerte aan (1 min)"
    k = "Toujours bouché ?" if fr else "Nog steeds verstopt?"
    h = "On se déplace partout en Belgique, 7j/7 de 6h à 21h." if fr else "We komen in heel België, elke dag van 6 tot 21 uur."
    sub = "Le prix vous est donné au téléphone, avant de partir." if fr else "Je krijgt de prijs aan de telefoon, voor we vertrekken."
    pipe = ('<svg class="b5-svg" viewBox="0 0 320 44" preserveAspectRatio="none" aria-hidden="true">'
            '<defs><linearGradient id="b5g" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#cbd5e1"/><stop offset=".45" stop-color="#94a3b8"/><stop offset="1" stop-color="#475569"/></linearGradient>'
            '<clipPath id="b5c"><rect x="0" y="15" width="320" height="14" rx="2"/></clipPath></defs>'
            '<rect x="0" y="12" width="320" height="20" rx="4" fill="url(#b5g)"/>'
            '<g clip-path="url(#b5c)"><rect x="0" y="15" width="320" height="14" fill="#0c1520"/>'
            '<rect class="b5-wl" x="0" y="17" width="150" height="12" fill="#38bdf8"/>'
            '<rect class="b5-wr" x="150" y="17" width="170" height="12" fill="#38bdf8"/>'
            '<path class="b5-sh" d="M0 19H320" stroke="#e0f2fe" stroke-width="1.4" stroke-dasharray="10 14" opacity=".8"/></g>'
            '<g class="b5-clog"><ellipse cx="156" cy="22" rx="9" ry="7.5" fill="#7c5a2e"/><circle cx="152" cy="19" r="2.6" fill="#5a3f1f"/><circle cx="160" cy="25" r="2" fill="#a07a43"/><path d="M149 17q4 3 0 7M163 18q-3 4 1 8" stroke="#3f2a12" stroke-width="1.1" fill="none"/></g>'
            '<g fill="#64748b"><rect x="48" y="8" width="10" height="28" rx="2"/><rect x="262" y="8" width="10" height="28" rx="2"/></g>'
            '</svg>')
    return f'''<section class="band band5"><div class="wrap b5">
 <div class="b5-txt"><h2>{h}</h2><p class="b5-s">{sub}</p></div>
 <a class="btn b5-call" href="tel:{PHONE_TEL}">{ico("phone")}<span>{PHONE_DISPLAY}</span></a>
</div></section>'''

# ---------------------------------------------------------------- fiche Google : avis + carte
STAR = '<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M12 2.8l2.8 5.9 6.4.8-4.7 4.4 1.2 6.4L12 17.2l-5.7 3.1 1.2-6.4L2.8 9.5l6.4-.8z"/></svg>'

# 20/12 : cœur qui se remplit comme un verre (bouton « Laisser un avis »)
LHEART = ('<svg class="lh" viewBox="0 0 64 60" aria-hidden="true"><defs><clipPath id="lhc"><path d="M32 54C32 54 6 38 6 20C6 11 13 5 21 5C26.5 5 30 8 32 12C34 8 37.5 5 43 5C51 5 58 11 58 20C58 38 32 54 32 54Z"/></clipPath></defs>'
          '<g clip-path="url(#lhc)"><path class="lh-w2" d=""/><path class="lh-w1" d=""/></g>'
          '<path d="M32 54C32 54 6 38 6 20C6 11 13 5 21 5C26.5 5 30 8 32 12C34 8 37.5 5 43 5C51 5 58 11 58 20C58 38 32 54 32 54Z" fill="none" stroke="currentColor" stroke-width="5" stroke-linejoin="round"/></svg>')

# 20/12 : avis réels relevés sur la fiche Google le 20/12/2026 (8 avis, 5,0). Seuls deux ont un texte.
# L'avis de Rayane (agence) n'est pas affiché. Nom affiché : prénom + initiale.
GBP_REVIEWS = [("Marxan G.", "Service au top"), ("Ibrahim B.", "Excellent"), ("Sara B.", ""),
               ("Younes B.", ""), ("Rania", ""), ("Sahin E.", "")]
LOGO_SM = '<svg viewBox="0 0 48 48" aria-hidden="true"><rect width="48" height="48" rx="14" fill="#1156c7"/><path d="M24 9.5c5.6 6.6 9.4 11.8 9.4 17a9.4 9.4 0 0 1-18.8 0c0-5.2 3.8-10.4 9.4-17z" fill="#fff"/><path d="M19.6 27.4a4.7 4.7 0 0 0 4.6 4.4" stroke="#1156c7" stroke-width="2.4" fill="none" stroke-linecap="round"/></svg>'

def gmb_section(L):
    """20/12 (22h) : résumé façon fiche Google (note, répartition réelle des étoiles), les deux avis écrits
    en grandes citations, les autres notes en pastilles. Tout vient de la fiche, rien n'est inventé."""
    fr = L == "fr"
    n = GBP_COUNT
    h = "Ce que disent nos clients" if fr else "Wat onze klanten zeggen"
    see = "Lire sur Google" if fr else "Lezen op Google"
    leave = "Laisser un avis" if fr else "Laat een review achter"
    star = lambda k=5: "".join(STAR for _ in range(k))
    bars = "".join(f'<li><span>{k}</span><i style="--w:{100 if k == 5 else 0}%"></i><b>{n if k == 5 else 0}</b></li>' for k in (5, 4, 3, 2, 1))
    texted = [(nm, tx) for nm, tx in GBP_REVIEWS if tx]
    silent = [nm for nm, tx in GBP_REVIEWS if not tx]
    quotes = "".join(f'''<figure class="rv-q" style="--i:{k}"><span class="rv-st" role="img" aria-label="{"5 étoiles sur 5" if fr else "5 sterren op 5"}">{star()}</span><blockquote>{e(tx)}</blockquote>
   <figcaption><span class="rv-av" aria-hidden="true">{e(nm[0])}</span><b>{e(nm)}</b><small>{"sur Google" if fr else "op Google"}</small></figcaption></figure>''' for k, (nm, tx) in enumerate(texted))
    pills = "".join(f'<li title="{e(nm)}"><span class="rv-av" aria-hidden="true">{e(nm[0])}</span>{e(nm)}</li>' for nm in silent)
    more = (f"{len(silent)} autres clients ont mis 5 étoiles" if fr else f"{len(silent)} andere klanten gaven 5 sterren")
    return f'''<section class="section rv2" id="avis"><div class="wrap rv2-g">
 <div class="rv2-sum gm-rev reveal">
  <div class="rv2-h"><span class="rv-brand" aria-hidden="true">{LOGO_SM}</span><h2>{h}</h2></div>
  <p class="rv2-big"><b>{GBP_RATING}</b><span><span class="rv-st" aria-hidden="true">{star()}</span><small>{n} {"avis Google" if fr else "Google-reviews"}</small></span></p>
  <ul class="rv2-bars" aria-label="{"Répartition des notes" if fr else "Verdeling van de scores"}">{bars}</ul>
  <div class="gm-btns"><a class="btn btn-call gm-like" href="{GBP_REVIEW_URL}" target="_blank" rel="noopener" data-lheart>{LHEART}<span>{leave}</span></a>
   <a class="rv2-link" href="{GBP_MAPS_URL}" target="_blank" rel="noopener">{see}{ico("arrow")}</a></div>
 </div>
 <div class="rv2-wall reveal" data-d="1">
  {quotes}
  <div class="rv2-more"><p>{more}</p><ul>{pills}</ul></div>
 </div>
</div></section>'''

# ---------------------------------------------------------------- pages
def plomberie_strip(L):
    s = svc_by_id("plomberie"); c = s[L]; fr = L == "fr"
    return f'''<a class="pl-strip reveal" href="{url(L, s["slug"][L])}">
 <span class="pl-ic" aria-hidden="true">{ico("wrench")}</span>
 <span class="pl-tx"><b>{"Et aussi : plomberie" if fr else "Ook: loodgieterswerk"}</b><span>{e(c["card"])}</span></span>
 <span class="pl-go" aria-hidden="true">{ico("arrow")}</span>
</a>'''

# Prix indicatifs « à partir de » (TVA 6 % comprise, hors déplacement). À faire valider par ABS.
TRAVEL_FEE = 50
PRICE_GRID = {
 "fr": [("Débouchage à la pompe", 197), ("Débouchage au furet électrique", 239),
        ("Débouchage au nettoyeur haute pression", 281), ("Débouchage à haute pression (égout, colonne)", 371),
        ("Curage de canalisation, garantie 6 mois", 292), ("Inspection caméra", 159)],
 "nl": [("Ontstopping met de pomp", 197), ("Ontstopping met elektrische veer", 239),
        ("Ontstopping met hogedrukreiniger", 281), ("Hogedrukontstopping (riool, kolom)", 371),
        ("Leidingreiniging, 6 maanden garantie", 292), ("Camera-inspectie", 159)],
}
PRICE_NOTE = {
 "fr": f"Prix indicatifs, TVA 6 % comprise (habitation de plus de 10 ans), hors déplacement ({TRAVEL_FEE} €). Le prix exact dépend de la situation, de l'accès et de l'heure : il vous est annoncé au téléphone avant l'intervention, et c'est ce prix qui figure sur la facture.",
 "nl": f"Richtprijzen, btw 6 % inbegrepen (woning ouder dan 10 jaar), exclusief verplaatsing ({TRAVEL_FEE} €). De exacte prijs hangt af van de situatie, de toegang en het uur: je krijgt hem telefonisch vóór de interventie, en die prijs staat op de factuur.",
}

def price_grid(L, cls="", hl=None):
    fr = L == "fr"
    frm = "dès" if fr else "vanaf"
    rows = "".join(('<li class="hl">' if hl == v else '<li>') + f'<span>{e(n)}</span><b><small>{frm}</small> {v} €</b></li>' for n, v in sorted(PRICE_GRID[L], key=lambda x: x[1]))
    rows += f'<li class="tr"><span>{"Déplacement" if fr else "Verplaatsing"}</span><b>{TRAVEL_FEE} €</b></li>'
    title = "Nos prix <em>à partir de</em>" if fr else "Onze prijzen <em>vanaf</em>"
    lead = "Pour vous faire une idée avant d'appeler." if fr else "Om je een idee te geven voor je belt."
    sid = "tarifs" if fr else "prijzen"
    return (f'<section class="section {cls}" id="{sid}"><div class="wrap pg-wrap">\n {sh("Tarifs" if fr else "Prijzen", title, lead)}\n'
            f' <div class="pg reveal"><ul class="pg-list">{rows}</ul><p class="pg-note">{e(PRICE_NOTE[L])}</p>\n'
            f' {btn_call(L, "btn-lg", UI[L]["call_now"])}</div>\n</div></section>')

def faq_with_price(L, faq, price):
    """Ajoute le prix « à partir de » au début de la réponse sur le coût."""
    if not price: return faq
    fr = L == "fr"
    pre = (f"À partir de {price} €, TVA 6 % comprise. " if fr else f"Vanaf {price} €, btw 6 % inbegrepen. ")
    out = []
    for q, a in faq:
        if (fr and q.lower().startswith("combien coûte")) or (not fr and q.lower().startswith("hoeveel kost")):
            a = pre + a
        out.append([q, a])
    return out

def page_home(L):
    u = UI[L]; t = TX[L]
    body = hero_home(L) + f'''
<section class="section soft" id="services"><div class="wrap">
 {sh(t["cards_chip"], t["cards_title"], t["cards_lead"])}
 {cards(L)}
</div></section>''' + (price_grid(L) if any(x["price"] for x in SERVICES) else "") + gmb_section(L) + diagnostic(L) + zones_section(L) + faq_section(L, None, groups=HOME_FAQ[L]) + band(L)
    schemas = [business_schema(L), faq_schema([qa for _, qs in HOME_FAQ[L] for qa in qs]),
               {"@context": "https://schema.org", "@type": "WebSite", "name": BRAND, "alternateName": ["AbsDebouchage", "ABS Debouchage", "absdebouchage.be"], "url": SITE_URL + "/", "inLanguage": f"{L}-BE"}]
    return layout(L, "", u["home_title"], u["home_desc"], body, "", schemas)

PT_ART = {
 "drain": '''<rect x="14" y="52" width="212" height="22" rx="4" fill="#cbd5e1"/><rect x="108" y="46" width="16" height="34" rx="3" fill="#94a3b8"/><rect x="14" y="58" width="212" height="6" fill="#0c1520" opacity=".35"/><path d="M158 52l6 9-6 6 6 9" fill="none" stroke="#ef4444" stroke-width="3" stroke-linecap="round"/><g fill="#38bdf8"><path class="pt-d" d="M161 80q-5 8 0 12q5-4 0-12z"/><path class="pt-d d2" d="M161 80q-5 8 0 12q5-4 0-12z"/></g><ellipse cx="161" cy="128" rx="44" ry="7" fill="#38bdf8" opacity=".5"/><circle cx="70" cy="30" r="3" fill="#475569"/><circle cx="190" cy="34" r="3" fill="#475569"/>''',
 "sink": '''<path d="M54 100h132v6a24 24 0 0 1-24 24H78a24 24 0 0 1-24-24z" fill="#e2e8f0"/><path d="M96 100V62q0-24 24-24h30v22" fill="none" stroke="#cbd5e1" stroke-width="11" stroke-linecap="round" stroke-linejoin="round"/><rect x="86" y="96" width="20" height="8" rx="3" fill="#94a3b8"/><circle cx="96" cy="30" r="7" fill="#1156c7"/><path class="pt-d" d="M150 66q-5 8 0 12q5-4 0-12z" fill="#38bdf8"/><ellipse cx="150" cy="104" rx="16" ry="3" fill="#38bdf8" opacity=".6"/>''',
 "toilet": '''<rect x="124" y="22" width="56" height="38" rx="7" fill="#e2e8f0"/><circle cx="170" cy="30" r="4" fill="#1156c7"/><path d="M54 62h126c0 24-18 42-44 42h-38c-26 0-44-18-44-42z" fill="#e2e8f0"/><ellipse cx="112" cy="66" rx="48" ry="6" fill="#38bdf8"/><rect x="104" y="102" width="30" height="24" rx="3" fill="#cbd5e1"/><rect x="86" y="124" width="66" height="8" rx="3" fill="#94a3b8"/>''',
 "gauge": '''<rect x="72" y="22" width="60" height="108" rx="16" fill="#e2e8f0"/><circle cx="102" cy="54" r="17" fill="#0c1520" stroke="#94a3b8" stroke-width="3"/><g class="pt-n"><path d="M102 54L112 44" stroke="#5c7df7" stroke-width="3" stroke-linecap="round"/></g><circle cx="102" cy="54" r="3" fill="#5c7df7"/><path d="M86 22V8M118 22V8" stroke="#38bdf8" stroke-width="6" stroke-linecap="round"/><path d="M118 8" stroke="#5c7df7"/><path d="M132 100h70" stroke="#5c7df7" stroke-width="9" stroke-linecap="round"/><path d="M102 112q-7-8 0-18q7 10 0 18z" fill="#5c7df7"/>''',
 "pipes": '''<path d="M14 40H108a22 22 0 0 1 22 22V112H228" fill="none" stroke="#cbd5e1" stroke-width="14" stroke-linecap="round" stroke-linejoin="round"/><path d="M130 66H196" fill="none" stroke="#cbd5e1" stroke-width="14" stroke-linecap="round"/><path class="pt-f" d="M14 40H108a22 22 0 0 1 22 22V112H228" fill="none" stroke="#38bdf8" stroke-width="5" stroke-linecap="round" stroke-linejoin="round"/><rect x="52" y="30" width="10" height="20" rx="2" fill="#94a3b8"/><path d="M48 26h18" stroke="#1156c7" stroke-width="5" stroke-linecap="round"/><rect x="164" y="104" width="10" height="16" rx="2" fill="#94a3b8"/>''',
 "wrench": '''<rect x="14" y="62" width="78" height="26" rx="4" fill="#cbd5e1"/><rect x="148" y="62" width="78" height="26" rx="4" fill="#cbd5e1"/><rect x="92" y="52" width="56" height="46" rx="6" fill="#94a3b8"/><path d="M104 52v46M136 52v46" stroke="#0c1520" stroke-width="2" opacity=".4"/><g transform="rotate(-38 120 75)"><rect x="113" y="6" width="14" height="56" rx="6" fill="#5c7df7"/><circle cx="120" cy="8" r="15" fill="#5c7df7"/><rect x="114" y="-12" width="12" height="16" fill="#0b151f"/></g>'''}

def plomberie_tiles(L):
    fr = L == "fr"
    T = ([("drain", "Fuites d'eau", "On localise la fuite et on répare."),
          ("sink", "Robinetterie", "Robinet qui goutte, mitigeur à remplacer."),
          ("toilet", "Sanitaires & WC", "Réparation ou installation."),
          ("gauge", "Chauffe-eau & pression", "Plus d'eau chaude, pression qui chute."),
          ("pipes", "Canalisations", "Tuyaux et raccords réparés ou remplacés."),
          ("wrench", "Installation & remplacement", "Nouveaux appareils, rénovation.")] if fr else
         [("drain", "Waterlekken", "We lokaliseren het lek en herstellen."),
          ("sink", "Kranen", "Druppelende kraan, mengkraan vervangen."),
          ("toilet", "Sanitair & wc", "Herstelling of installatie."),
          ("gauge", "Boiler & waterdruk", "Geen warm water, dalende druk."),
          ("pipes", "Leidingen", "Leidingen en koppelingen herstellen of vervangen."),
          ("wrench", "Installatie & vervanging", "Nieuwe toestellen, renovatie.")])
    li = "".join(f'<li class="reveal" data-d="{i % 3}"><a class="pt" href="#diagnostic"><span class="pt-art" aria-hidden="true"><svg viewBox="0 0 240 150" preserveAspectRatio="xMidYMid meet" focusable="false">{PT_ART[ic]}</svg></span><span class="pt-b"><b>{e(t)}</b><span>{e(d)}</span></span></a></li>' for i, (ic, t, d) in enumerate(T))
    return f'<ul class="pt-grid">{li}</ul>'

def plomberie_side(L):
    fr = L == "fr"
    items = ([("drain", "Fuites d'eau"), ("sink", "Robinetterie"), ("toilet", "Sanitaires & WC"), ("gauge", "Chauffe-eau & pression"), ("pipes", "Canalisations"), ("wrench", "Installation & remplacement")] if fr else
             [("drain", "Waterlekken"), ("sink", "Kranen"), ("toilet", "Sanitair & wc"), ("gauge", "Boiler & waterdruk"), ("pipes", "Leidingen"), ("wrench", "Installatie & vervanging")])
    li = "".join(f'<li>{ico(i)}<span>{e(t)}</span></li>' for i, t in items)
    return f'''<div class="pl-side"><p class="pl-side-t">{"Ce qu'on fait" if fr else "Wat we doen"}</p><ul>{li}</ul><p class="pl-side-s">{"7j/7 · 6h–21h" if fr else "7/7 · 6–21 u"}</p></div>'''

def quick_answer(L, s):
    """Réponse directe en tête de page de service (citable par Google et les IA)."""
    fr = L == "fr"; c = s[L]; n = c["name"]
    if fr:
        zone = "en Wallonie, à Bruxelles et en Flandre" if c.get("lead") else "en Wallonie (Charleroi, Namur, Mons, La Louvière, Tournai, Wavre, Nivelles…), à Bruxelles et en Flandre"
        t = (f"{BRAND} intervient pour : {n[0].lower() + n[1:]}, {zone}, tous les jours de 6h à 21h, week-end compris. "
             + (f"Prix indicatif : à partir de {s['price']} € TVA comprise, hors déplacement ({TRAVEL_FEE} €). " if s["price"] else "Le prix dépend de la situation. ")
             + f"Appelez le {PHONE_DISPLAY} ou envoyez une photo sur WhatsApp : on vous donne le prix et l'heure d'arrivée avant le départ du technicien, et on vient au plus vite.")
        h = "En bref"
    else:
        t = (f"{BRAND} komt voor: {n[0].lower() + n[1:]}, in Brussel, Vlaanderen en Wallonië, elke dag van 6 tot 21 uur, ook in het weekend. "
             + (f"Richtprijs: vanaf {s['price']} € btw inbegrepen, exclusief verplaatsing ({TRAVEL_FEE} €). " if s["price"] else "De prijs hangt af van de situatie. ")
             + f"Bel {PHONE_DISPLAY} of stuur een foto via WhatsApp: je krijgt de prijs en het aankomstuur voor de technieker vertrekt, en we komen zo snel mogelijk.")
        h = "In het kort"
    upd = "Page mise à jour en décembre 2026." if fr else "Pagina bijgewerkt in december 2026."
    # 17/12 : quand le haut de page a une phrase courte (« lead »), le texte complet passe ici
    intro = f'<p>{e(c["intro"])}</p>' if c.get("lead") else ""
    firm = (f"Entreprise belge enregistrée : {LEGAL_NAME}, TVA {VAT}. Facture avec TVA, paiement par Bancontact ou en cash, intervention garantie 6 mois."
            if fr else f"Ingeschreven Belgisch bedrijf: {LEGAL_NAME}, btw {VAT}. Factuur met btw, betalen met Bancontact of cash, 6 maanden garantie op de interventie.")
    return f'<section class="section-sm qa-sec"><div class="wrap"><div class="qa reveal"><h2>{h}</h2>{intro}<p>{e(t)}</p><p class="qa-firm">{e(firm)}</p><p class="qa-up">{upd}</p></div></div></section>'

def page_service(L, s):
    u = UI[L]; c = s[L]; other = u["other"]
    pfrom = u["on_quote"]
    price = ''
    signs = "".join(f'<li>{ico("alert")}<span>{e(x)}</span></li>' for x in c["signs"])
    causes = "".join(f'<li>{ico("help")}<span>{e(x)}</span></li>' for x in c["causes"])
    method = "".join(f'<li class="reveal" data-d="{i}"><span class="num">{ico(ic)}</span><h3>{e(a)}</h3><p>{e(b)}</p></li>' for i, ((a, b), ic) in enumerate(zip(c["method"], ["help", "zap", "check", "shield"])))
    tip = c["tip"]
    for pfx in ("En attendant le technicien : ", "In afwachting van de technieker: ", "En attendant : ", "In afwachting: "):
        if tip.startswith(pfx): tip = tip[len(pfx):]
    tip = tip[0].upper() + tip[1:]
    crumbs = [(u["home"], abs_url(L)), (c["name"], abs_url(L, s["slug"][L]))]
    communes = ", ".join(x[0] if L == "fr" else x[1] for x in COMMUNES)
    slide = [(SVC_PHOTO[s["id"]], ("Intervention 7j/7" if L == "fr" else "Interventie 7/7"), e(c["h1"]), c.get("lead", c["intro"]), c["name"])]
    body = hero(L, slide, crumbs=[(u["home"], url(L)), (c["name"], None)], extra=price, h1=("Intervention 7j/7 · Wallonie, Flandre, Bruxelles" if L == "fr" else "Interventie 7/7 · Vlaanderen, Wallonië, Brussel"), cls="sv-hero", big_h1=True, side=(plomberie_side(L) if s["id"] == "plomberie" else scene(L, s["id"], ico("pause"), ico("play")))) + f'''
''' + (price_grid(L, hl=s["price"]) if s["price"] else "") + quick_answer(L, s) + f'''<section class="section"><div class="wrap">
 <div class="cols2">
  <div class="box reveal"><h2><span class="ic">{ico("alert")}</span>{u["sv_signs"]}</h2><ul class="list">{signs}</ul></div>
  <div class="box reveal" data-d="1"><h2><span class="ic b">{ico("help")}</span>{u["sv_causes"]}</h2><ul class="list b">{causes}</ul></div>
 </div>
 <div class="tip reveal"><span class="ic">{ico("alert")}</span><div><h3>{u["sv_tip"]}</h3><p>{e(tip)}</p></div></div>
</div></section>''' + diagnostic(L, pre=s["id"]) + gmb_section(L) + faq_section(L, faq_with_price(L, c["faq"], s["price"])) + f'''
<section class="section soft"><div class="wrap">
 {sh(u["s_kick"], u["sv_other"], u["sv_zone"] + ".")}
 {cards(L, exclude=s["id"])}
 <p class="sv-communes"><b>{"Tous nos services" if L == "fr" else "Al onze diensten"} :</b> {service_links(L, s["id"])}.</p>
 <p class="sv-communes"><b>{"Wallonie" if L == "fr" else "Vlaanderen"} :</b> {ville_links(L, region=("wal" if L == "fr" else "vl"))}.</p>
 <p class="sv-communes"><b>{"Bruxelles" if L == "fr" else "Brussel"} :</b> {commune_links(L)}.</p>
 <p class="sv-communes"><b>{"Guides pratiques" if L == "fr" else "Praktische gidsen"} :</b> {guide_links(L)}.</p>
</div></section>''' + band(L)
    if s["id"] == "plomberie":
        # page compacte : on aide d'abord (tuiles + diagnostic), le détail reste lisible par Google dans des volets fermés
        fr = L == "fr"
        chev = ico("chev")
        call = f'<a class="pa-cta" href="tel:{PHONE_TEL}">{u["call"]} · {PHONE_DISPLAY}{ico("arrow")}</a>'
        def row(rid, title, inner):
            return f'<details class="pa-i" id="{rid}"><summary><h3 class="pa-q">{e(title)}</h3>{chev}</summary><div class="pa-a">{inner}{call}</div></details>'
        rows = "".join(row(did, t, f'<p>{e(tx)}</p><ul class="list ok">{"".join(f"<li>{ico(chr(99)+chr(104)+chr(101)+chr(99)+chr(107))}<span>{e(x)}</span></li>" for x in items)}</ul>') for did, t, tx, items in c["details"])
        rows += row("signes" if fr else "signalen", "Signes d'alerte et causes fréquentes" if fr else "Signalen en vaakste oorzaken",
                    f'<h4>{u["sv_signs"]}</h4><ul class="list">{signs}</ul><h4>{u["sv_causes"]}</h4><ul class="list b">{causes}</ul>')
        others = ", ".join(f'<a href="{url(L, x["slug"][L])}">{e(x[L]["name"])}</a>' for x in SERVICES if x["id"] != "plomberie")
        cut = body.index('<section class="section"><div class="wrap">\n <div class="cols2">')
        body = body[:cut] + f'''<section class="section"><div class="wrap">
 {sh("Plomberie" if fr else "Loodgieterij", "On s'occupe de tout" if fr else "Wij doen alles", "Cliquez sur votre problème, ou appelez-nous : devis gratuit, 7j/7." if fr else "Klik op uw probleem of bel ons: gratis offerte, 7/7.", center=True)}
 {plomberie_tiles(L)}
</div></section>''' + diagnostic(L, pre=s["id"]) + f'''<section class="section soft"><div class="wrap">
 {sh("Nos interventions" if fr else "Onze interventies", "Plomberie&nbsp;: le détail, si vous en avez besoin" if fr else "Loodgieterij: de details, als je ze nodig hebt", "Ouvrez la ligne qui vous concerne." if fr else "Open de lijn die bij jouw probleem past.")}
 <div class="pa-grid">{rows}</div>
</div></section>''' + gmb_section(L) + faq_section(L, c["faq"]) + f'''<section class="section-sm"><div class="wrap">
 <p class="sv-communes"><b>{u["sv_other"]} :</b> {others}.</p>
 <p class="sv-communes"><b>{"Bruxelles" if fr else "Brussel"} :</b> {commune_links(L)}.</p>
 <p class="sv-communes"><b>{"Guides pratiques" if fr else "Praktische gidsen"} :</b> {guide_links(L)}.</p>
</div></section>''' + band(L)
    svc_schema = {"@context": "https://schema.org", "@type": "Service", "name": c["name"], "serviceType": c["name"],
                  "description": c["desc"], "url": abs_url(L, s["slug"][L]), "image": photo_url(SVC_PHOTO[s["id"]], 1200),
                  "provider": {"@id": SITE_URL + "/#business"},
                  "areaServed": {"@type": "Country", "name": "Belgique" if L == "fr" else "België"},
                  "availableChannel": {"@type": "ServiceChannel", "servicePhone": PHONE_TEL}}
    if c.get("details"):
        svc_schema["hasOfferCatalog"] = {"@type": "OfferCatalog", "name": c["name"],
            "itemListElement": [{"@type": "Offer", "itemOffered": {"@type": "Service", "name": d[1], "description": d[2]}} for d in c["details"]]}
    if s["price"]:
        svc_schema["offers"] = {"@type": "Offer", "priceCurrency": "EUR", "price": s["price"],
                                "priceSpecification": {"@type": "PriceSpecification", "minPrice": s["price"], "priceCurrency": "EUR"}}
    return layout(L, s["slug"][L], c["title"], c["desc"], body, s["slug"][other], [business_schema(L), svc_schema, faq_schema(faq_with_price(L, c["faq"], s["price"])), crumbs_schema(crumbs)])

def page_about(L):
    u = UI[L]; a = ABOUT[L]; other = u["other"]
    blocks = "".join(f'<div class="box reveal" data-d="{i}"><h2>{e(t)}</h2><ul class="list ok">{"".join(f"<li>{ico(chr(99)+chr(104)+chr(101)+chr(99)+chr(107))}<span>{e(x)}</span></li>" for x in items)}</ul></div>'
                     for i, (t, items) in enumerate(a["blocks"]))
    slide = [("tools", "ABS", e(a["h1"]), a["lead"], a["h1"])]
    body = hero(L, slide, crumbs=[(u["home"], url(L)), (u["nav_about"], None)], h1=u["nav_about"], cls="sv-hero", big_h1=True) + \
        f'<section class="section"><div class="wrap"><div class="blocks">{blocks}</div></div></section>' + \
        steps_section(L) + band(L)
    crumbs = [(u["home"], abs_url(L)), (u["nav_about"], abs_url(L, u["about_slug"]))]
    return layout(L, u["about_slug"], a["title"], a["desc"], body, UI[other]["about_slug"], [business_schema(L), crumbs_schema(crumbs)], current="about")

def page_contact(L):
    u = UI[L]; other = u["other"]
    title = ("Contact – Débouchage 7j/7 en Belgique | ABS Débouchage" if L == "fr" else "Contact – Ontstopping 7/7 in België | ABS Débouchage")
    desc = (f"Contactez ABS Débouchage 7j/7, de 6h à 21h : appelez le {PHONE_DISPLAY} ou écrivez sur WhatsApp. Prix annoncé avant l'intervention, Bruxelles et Belgique." if L == "fr"
            else f"Contacteer ABS Débouchage 7/7, van 6 tot 21 uur: bel {PHONE_DISPLAY} of stuur een WhatsApp. Prijs vooraf gekend, in Brussel en heel België.")
    h = "Contactez-nous, <em>7j/7.</em>" if L == "fr" else "Contacteer ons, <em>7/7.</em>"
    lead = ("Le plus rapide : appelez-nous ou demandez un devis express. Un technicien part ensuite chez vous." if L == "fr"
            else "Het snelst: bel ons of vraag een snelle offerte aan. Daarna vertrekt een technieker naar je toe.")
    cards_ = [("phone", u["call"], PHONE_DISPLAY, f"tel:{PHONE_TEL}"), ("wa", "WhatsApp", PHONE_DISPLAY, f"https://wa.me/{WHATSAPP}"),
              ("mail", "E-mail", EMAIL, f"mailto:{EMAIL}"),
              ("clock", "Horaires" if L == "fr" else "Openingsuren", "Tous les jours, 6h–21h" if L == "fr" else "Elke dag, 6–21 uur", None)]
    ch = "".join((f'<a class="c-card" href="{hh}"' + (' target="_blank" rel="noopener"' if hh.startswith("http") else "") + '>' if hh else '<div class="c-card">') +
                 f'<span class="ic">{ico(ic)}</span><small>{e(l)}</small><b>{e(v)}</b>' + ('</a>' if hh else '</div>') for ic, l, v, hh in cards_)
    slide = [("sink", u["nav_contact"], h, lead, u["nav_contact"])]
    body = hero(L, slide, crumbs=[(u["home"], url(L)), (u["nav_contact"], None)], h1="7j/7 · 6h–21h" if L=="fr" else "7/7 · 6–21 uur", cls="sv-hero", big_h1=True) + \
        f'<section class="section-sm soft"><div class="wrap"><div class="contact-grid reveal">{ch}</div></div></section>' + \
        diagnostic(L) + zones_section(L, "") + band(L)
    crumbs = [(u["home"], abs_url(L)), (u["nav_contact"], abs_url(L, u["contact_slug"]))]
    return layout(L, u["contact_slug"], title, desc, body, UI[other]["contact_slug"], [business_schema(L), crumbs_schema(crumbs)], current="contact")

def page_privacy(L):
    u = UI[L]; other = u["other"]; t, paras = PRIVACY[L]
    body = f'''<section class="section page-top"><div class="wrap">
 <h1 style="font-size:clamp(32px,4vw,46px);margin-bottom:28px">{e(t)}</h1>
 <div class="prose">{"".join(f"<p>{e(p)}</p>" for p in paras)}<p><small>{"Mise à jour" if L=="fr" else "Bijgewerkt"} : {PRIVACY_UPDATED}</small></p></div></div></section>'''
    pdesc = ("Politique de confidentialité d'ABS Débouchage : données collectées via téléphone et WhatsApp, durée de conservation, cookies et vos droits (RGPD)." if L == "fr"
             else "Privacybeleid van ABS Débouchage: gegevens via telefoon en WhatsApp, bewaartermijn, cookies en je rechten volgens de AVG (GDPR).")
    return layout(L, u["privacy_slug"], f"{t} | {BRAND}", pdesc, body, UI[other]["privacy_slug"], current="solid")

def page_legal(L):
    """Mentions légales (Code de droit économique, livre XII) : uniquement les informations confirmées."""
    u = UI[L]; other = u["other"]; fr = L == "fr"
    bce = VAT.replace("BE ", "")
    if fr:
        t = "Mentions légales"
        rows = [("Éditeur du site", f"{LEGAL_NAME}, exploitant la marque {BRAND}"),
                ("Siège", f"{STREET}, {POSTCODE} {CITY[L]}, Belgique"),
                ("Numéro d'entreprise (BCE)", bce),
                ("Numéro de TVA", VAT),
                ("Téléphone", f'<a href="tel:{PHONE_TEL}">{PHONE_DISPLAY}</a>'),
                ("E-mail", f'<a href="mailto:{EMAIL}">{EMAIL}</a>'),
                ("Activité", "Débouchage de canalisations et petits travaux de plomberie"),
                ("Hébergement", "Cloudflare, Inc. (cloudflare.com)")]
        extra = ["Photos d'illustration : Unsplash. Les textes et le logo appartiennent à ABS Débouchage ; toute reproduction demande notre accord.",
                 "Les informations du site sont données à titre indicatif ; le prix exact est annoncé avant chaque intervention."]
        desc = "Mentions légales d'ABS Débouchage : éditeur, siège, numéro d'entreprise, TVA, contact et hébergement du site."
        priv = f'Pour vos données personnelles, voir notre <a href="{url(L, u["privacy_slug"])}">politique de confidentialité</a>.'
    else:
        t = "Wettelijke vermeldingen"
        rows = [("Uitgever van de site", f"{LEGAL_NAME}, uitbater van het merk {BRAND}"),
                ("Maatschappelijke zetel", f"{STREET}, {POSTCODE} {CITY[L]}, België"),
                ("Ondernemingsnummer (KBO)", bce),
                ("Btw-nummer", VAT),
                ("Telefoon", f'<a href="tel:{PHONE_TEL}">{PHONE_DISPLAY}</a>'),
                ("E-mail", f'<a href="mailto:{EMAIL}">{EMAIL}</a>'),
                ("Activiteit", "Ontstopping van leidingen en kleine loodgieterswerken"),
                ("Hosting", "Cloudflare, Inc. (cloudflare.com)")]
        extra = ["Illustratiefoto's: Unsplash. De teksten en het logo zijn eigendom van ABS Débouchage; overname alleen met onze toestemming.",
                 "De informatie op de site is indicatief; de juiste prijs wordt vóór elke interventie meegedeeld."]
        desc = "Wettelijke vermeldingen van ABS Débouchage: uitgever, zetel, ondernemingsnummer, btw, contact en hosting van de site."
        priv = f'Voor je persoonsgegevens, zie ons <a href="{url(L, u["privacy_slug"])}">privacybeleid</a>.'
    dl = "".join(f"<dt>{e(k)}</dt><dd>{v if v.startswith('<a ') else e(v)}</dd>" for k, v in rows)
    body = f'''<section class="section page-top"><div class="wrap">
 <h1 style="font-size:clamp(32px,4vw,46px);margin-bottom:28px">{e(t)}</h1>
 <div class="prose"><dl class="legal-dl">{dl}</dl>{"".join(f"<p>{e(x)}</p>" for x in extra)}<p>{priv}</p></div></div></section>'''
    return layout(L, u["legal_slug"], f"{t} | {BRAND}", desc, body, UI[other]["legal_slug"], current="solid")

# ---------------------------------------------------------------- pages locales et guides
import unicodedata
from local_data import LOCAL, HABITAT, GUIDES

def slugify(t):
    t = unicodedata.normalize("NFKD", t).encode("ascii", "ignore").decode().lower()
    return "-".join("".join(ch if ch.isalnum() else " " for ch in t).split())

def commune_slug(L, c):
    return ("debouchage-" + slugify(c[0])) if L == "fr" else ("ontstopping-" + slugify(c[1]))

def commune_by_fr(n):
    return next(c for c in COMMUNES if c[0] == n)

def commune_links(L):
    return ", ".join(f'<a href="{url(L, commune_slug(L, c))}">{e(c[0] if L == "fr" else c[1])}</a>' for c in COMMUNES)

def service_links(L, cur=None, sep=" · "):
    """26/12 : lien vers chaque page de service (lavabo, baignoire, siphon, sanibroyeur, cuisine et caméra n'en recevaient presque aucun)."""
    return sep.join(f'<a href="{url(L, x["slug"][L])}">{e(x[L]["name"])}</a>' for x in SERVICES if x["id"] != cur)

def guide_links(L, sep=" · "):
    return sep.join(f'<a href="{url(L, g["slug"][L])}">{e(g[L]["nav"])}</a>' for g in GUIDES)

def commune_faq(L, name, d):
    fr = L == "fr"; q = ", ".join(d["q"][0 if fr else 1]); cp = ", ".join(d["cp"])
    spec = {"A": (("Ma maison à %s est ancienne : est-ce un problème ?", "Non. Nous adaptons la pression et l'outil à l'état des tuyaux. Dans les canalisations anciennes en grès ou en fonte, une inspection caméra permet de voir une fissure ou un affaissement avant de proposer une solution."),
                  ("Mijn huis in %s is oud: is dat een probleem?", "Nee. We passen de druk en het gereedschap aan de staat van de leidingen aan. In oude leidingen van gres of gietijzer toont een camera-inspectie een barst of verzakking voor we een oplossing voorstellen.")),
            "B": (("Le bouchon vient de la colonne commune de mon immeuble à %s : que faire ?", "Prévenez votre syndic : une colonne commune relève en principe de la copropriété. Nous pouvons intervenir à sa demande et indiquer sur la facture où se trouvait le bouchon."),
                  ("De verstopping zit in de gemeenschappelijke kolom van mijn gebouw in %s: wat nu?", "Verwittig je syndicus: een gemeenschappelijke kolom valt in principe onder de mede-eigendom. We kunnen op zijn vraag komen en op de factuur vermelden waar de verstopping zat.")),
            "C": (("Des racines peuvent-elles boucher mon égout à %s ?", "Oui, c'est fréquent dans les jardins arborés. Les racines entrent par les joints et retiennent les déchets. Nous les coupons avec une tête adaptée, puis une inspection caméra montre l'état du tuyau."),
                  ("Kunnen wortels mijn riool in %s verstoppen?", "Ja, dat komt vaak voor in tuinen met bomen. Wortels dringen via de voegen binnen en houden afval tegen. We snijden ze weg met een aangepaste kop, daarna toont een camera-inspectie de staat van de leiding."))}[d["t"]][0 if fr else 1]
    if fr:
        return [(f"Intervenez-vous partout à {name} ?", f"Oui, dans tous les quartiers de {name} ({cp}) : {q}."),
                (f"Combien coûte un débouchage à {name} ?", FAQ_FROM["fr"] + "Le devis est gratuit et le prix vous est annoncé avant l'intervention. Il dépend de l'endroit du bouchon et du matériel nécessaire. Appelez-nous ou demandez un devis express pour une première estimation."),
                (spec[0] % name, spec[1]),
                (f"Venez-vous le week-end à {name} ?", "Nous intervenons tous les jours de 6h à 21h, dimanche compris. Pas d'intervention la nuit.")]
    return [(f"Komen jullie overal in {name}?", f"Ja, in alle wijken van {name} ({cp}): {q}."),
            (f"Hoeveel kost een ontstopping in {name}?", FAQ_FROM["nl"] + "De offerte is gratis en de prijs wordt je vooraf meegedeeld. Hij hangt af van de plaats van de verstopping en het nodige materiaal. Bel ons of vraag een snelle offerte aan voor een eerste schatting."),
            (spec[0] % name, spec[1]),
            (f"Komen jullie in het weekend naar {name}?", "We komen elke dag van 6 tot 21 uur, ook op zondag. Niet 's nachts.")]

def commune_meta(L, c):
    fr = L == "fr"; name = c[0] if fr else c[1]; d = LOCAL[c[0]]; cp = d["cp"][0]
    if fr:
        title = f"Débouchage {name} 7j/7 – Déboucheur {cp} | ABS Débouchage"
        if len(title) > 62: title = f"Débouchage {name} ({cp}) 7j/7 | ABS Débouchage"
        if len(title) > 62: title = f"Débouchage {name} 7j/7 | ABS"
        desc = f"Déboucheur à {name} ({', '.join(d['cp'])}) 7j/7 : WC, évier, égout, canalisation. Devis gratuit, prix annoncé avant l'intervention. {PHONE_DISPLAY}."
    else:
        title = f"Ontstopping {name} 7/7 – Ontstopper {cp} | ABS Débouchage"
        if len(title) > 62: title = f"Ontstopping {name} ({cp}) 7/7 | ABS Débouchage"
        if len(title) > 62: title = f"Ontstopping {name} 7/7 | ABS"
        desc = f"Ontstopper in {name} ({', '.join(d['cp'])}) 7/7: wc, gootsteen, riool, leiding. Gratis offerte, prijs vooraf meegedeeld. {PHONE_DISPLAY}."
    return title, desc

def page_commune(L, c):
    u = UI[L]; fr = L == "fr"; other = u["other"]
    name = c[0] if fr else c[1]; d = LOCAL[c[0]]
    title, desc = commune_meta(L, c)
    slug = commune_slug(L, c)
    quart = d["q"][0 if fr else 1]; cps = ", ".join(d["cp"])
    hab = HABITAT[d["t"]][0 if fr else 1]
    faq = commune_faq(L, name, d)
    h1 = (f"Débouchage à {name}, <em>7j/7.</em>" if fr else f"Ontstopping in {name}, <em>7/7.</em>")
    lead = (f"WC, évier, égout ou canalisation bouchés à {name} ? Un technicien part chez vous, tous les jours de 6h à 21h. Devis gratuit." if fr
            else f"Wc, gootsteen, riool of leiding verstopt in {name}? Een technieker vertrekt naar je toe, elke dag van 6 tot 21 uur. Gratis offerte.")
    slide = [("sewer" if d["t"] == "C" else "pipes" if d["t"] == "B" else "sink", name, h1, lead, name)]
    near = ", ".join(f'<a href="{url(L, commune_slug(L, n))}">{e(n[0] if fr else n[1])}</a>' for n in map(commune_by_fr, d["v"]))
    chips = "".join(f"<li>{e(x)}</li>" for x in quart)
    habl = "".join(f'<li>{ico("alert")}<span>{e(x)}</span></li>' for x in hab)
    body = hero(L, slide, crumbs=[(u["home"], url(L)), (name, None)], h1=(f"Déboucheur {cps.split(', ')[0]} · Intervention 7j/7" if fr else f"Ontstopper {cps.split(', ')[0]} · Interventie 7/7"), cls="sv-hero", big_h1=True) + f"""
<section class="section soft" id="services"><div class="wrap">
 {sh(name, ("Quel est votre problème ?" if fr else "Wat is je probleem?"), ("Choisissez, ou appelez-nous directement." if fr else "Kies, of bel ons meteen."), center=True)}
 {cards(L)}
</div></section>
<section class="section" id="zones"><div class="wrap">
 <div class="cols2">
  <div class="box reveal"><h2><span class="ic b">{ico("pin")}</span>{("Nos interventions à " + e(name)) if fr else ("Onze interventies in " + e(name))}</h2>
   <p class="lc-p">{e(d["i"][0 if fr else 1])}</p>
   <ul class="lc-q">{chips}</ul>
   <p class="lc-cp"><b>{"Codes postaux" if fr else "Postcodes"} :</b> {e(cps)}</p></div>
  <div class="box reveal" data-d="1"><h2><span class="ic">{ico("alert")}</span>{("Ce qu'on y rencontre souvent" if fr else "Wat we er vaak tegenkomen")}</h2><ul class="list">{habl}</ul></div>
 </div>
</div></section>""" + diagnostic(L) + gmb_section(L) + faq_section(L, faq, title=(f"Débouchage à {e(name)} : vos questions" if fr else f"Ontstopping in {e(name)}: je vragen")) + f"""
<section class="section-sm"><div class="wrap">
 <p class="sv-communes"><b>{"Communes voisines" if fr else "Buurgemeenten"} :</b> {near}.</p>
 <p class="sv-communes"><b>{"Guides pratiques" if fr else "Praktische gidsen"} :</b> {guide_links(L)}.</p>
</div></section>""" + band(L)
    crumbs = [(u["home"], abs_url(L)), (name, abs_url(L, slug))]
    svc = {"@context": "https://schema.org", "@type": "Service", "name": ("Débouchage à " if fr else "Ontstopping in ") + name,
           "serviceType": "Débouchage de canalisations" if fr else "Ontstopping van leidingen", "description": desc, "url": abs_url(L, slug),
           "provider": {"@id": SITE_URL + "/#business"},
           "areaServed": {"@type": "City", "name": name, "address": {"@type": "PostalAddress", "postalCode": d["cp"][0], "addressRegion": "Bruxelles-Capitale" if fr else "Brussels Hoofdstedelijk Gewest", "addressCountry": "BE"}},
           "availableChannel": {"@type": "ServiceChannel", "servicePhone": PHONE_TEL}}
    return layout(L, slug, title, desc, body, commune_slug(other, c), [business_schema(L), svc, faq_schema(faq), crumbs_schema(crumbs)])


# ---------------------------------------------------------------- pages villes (Wallonie, Flandre) : atterrissage des annonces
from villes import VILLES, LOCALITES

def ville_slug(L, v):
    return ("debouchage-" + slugify(v[0])) if L == "fr" else ("ontstopping-" + slugify(v[1]))

def ville_links(L, region=None, exclude=None):
    fr = L == "fr"
    return ", ".join(f'<a href="{url(L, ville_slug(L, v))}">{e(v[0] if fr else v[1])}</a>'
                     for v in VILLES if (region is None or v[2] == region) and v is not exclude)

def ville_faq(L, v):
    fr = L == "fr"; name = v[0] if fr else v[1]; near = ", ".join(v[6] if fr else v[7])
    if fr:
        return [(f"Venez-vous vraiment à {name} ?", f"Oui. Nous intervenons à {name} et dans les communes voisines ({near}). Au téléphone, on vous donne l'heure d'arrivée estimée avant de partir."),
                (f"Combien coûte un débouchage à {name} ?", FAQ_FROM["fr"] + "Le prix dépend de l'endroit du bouchon et du matériel nécessaire. Le total vous est annoncé au téléphone, déplacement compris, avant que le technicien parte. C'est ce prix qui figure sur la facture."),
                ("Quels sont vos horaires ?", "Tous les jours, de 6h à 21h, week-end compris."),
                ("Mon assurance peut-elle rembourser ?", "Souvent, en cas de dégât des eaux. Vous recevez une facture officielle avec numéro de TVA et, si besoin, un rapport technique pour votre dossier."),
                ("Que faire en attendant le technicien ?", "Arrêtez d'utiliser l'eau (chasse, lave-linge, lave-vaisselle), coupez l'arrivée d'eau si ça déborde et évitez les déboucheurs chimiques, qui abîment les joints.")]
    return [(f"Komen jullie echt naar {name}?", f"Ja. We komen in {name} en de buurgemeenten ({near}). Aan de telefoon krijg je het geschatte aankomstuur voor we vertrekken."),
            (f"Hoeveel kost een ontstopping in {name}?", FAQ_FROM["nl"] + "De prijs hangt af van de plaats van de verstopping en het nodige materiaal. Je krijgt het totaal aan de telefoon, verplaatsing inbegrepen, voor de technieker vertrekt. Die prijs staat op de factuur."),
            ("Wat zijn jullie uren?", "Elke dag van 6 tot 21 uur, ook in het weekend."),
            ("Betaalt mijn verzekering terug?", "Vaak wel, bij waterschade. Je krijgt een officiële factuur met btw-nummer en, indien nodig, een technisch verslag voor je dossier."),
            ("Wat doe ik in afwachting van de technieker?", "Gebruik geen water meer (spoelbak, wasmachine, vaatwasser), sluit de watertoevoer af als het overloopt en gebruik geen chemische ontstoppers: die beschadigen de dichtingen.")]

def ville_local(L, v):
    """30/12/2026 : bloc propre à la ville : ses localités et la question « chez vous ou dans la rue ? »."""
    d = LOCALITES.get(v[0])
    if not d: return ""
    locs, oaa, t_fr, t_nl = d; fr = L == "fr"; name = v[0] if fr else v[1]
    lis = "".join(f'<li>{e(name if n == v[0] else n)} <span>{cp}</span></li>' for n, cp in locs)
    if fr:
        h1, p1 = f"Les localités de {name} où on intervient", t_fr
        h2 = f"Égout bouché à {name} : chez vous ou dans la rue ?"
        li = ["<b>Un seul endroit est bouché</b> (WC, évier, douche) : le bouchon est presque toujours dans vos tuyaux. Appelez-nous.",
              "<b>Tout refoule en même temps</b>, surtout quand il pleut : le problème peut venir de l'égout de la rue. Demandez aux voisins s'ils ont la même chose.",
              f"<b>Qui s'occupe de quoi ?</b> En général, les tuyaux de votre maison sont à votre charge et l'égout de la rue dépend de la Ville. À {e(name)}, l'épuration des eaux usées est gérée par {oaa}."]
        end = "Vous ne savez pas d'où ça vient ? Décrivez-nous ce que vous voyez au téléphone, on vous dit si on peut vous aider."
    else:
        h1, p1 = f"De deelgemeenten van {name} waar we komen", t_nl
        h2 = f"Riool verstopt in {name}: bij jou of in de straat?"
        li = ["<b>Eén plaats is verstopt</b> (wc, gootsteen, douche): de verstopping zit bijna altijd in je eigen leidingen. Bel ons.",
              "<b>Alles komt tegelijk terug</b>, vooral als het regent: het probleem kan in de straatriool zitten. Vraag de buren of zij hetzelfde hebben.",
              f"<b>Wie doet wat?</b> Meestal zijn de leidingen van je huis voor jouw rekening en hangt de straatriool af van de stad. In {e(name)} beheert {oaa} de zuivering van het afvalwater."]
        end = "Weet je niet waar het vandaan komt? Beschrijf aan de telefoon wat je ziet, dan zeggen we of we kunnen helpen."
    return f''' <div class="cols2 vl-local">
  <div class="box reveal"><h2><span class="ic b">{ico("pin")}</span>{e(h1)}</h2><p class="lc-p">{e(p1)}</p><ul class="vl-locs">{lis}</ul></div>
  <div class="box reveal" data-d="1"><h2><span class="ic">{ico("help")}</span>{e(h2)}</h2><ul class="vl-who">{"".join(f"<li>{x}</li>" for x in li)}</ul><p class="lc-p">{e(end)}</p></div>
 </div>
'''

def page_ville(L, v):
    u = UI[L]; fr = L == "fr"; other = u["other"]
    name = v[0] if fr else v[1]; prov = v[3] if fr else v[4]; cps = ", ".join(v[5]); near = v[6] if fr else v[7]
    slug = ville_slug(L, v)
    if fr:
        title = f"Débouchage {name} 7j/7 – Déboucheur {v[5][0]} | ABS Débouchage"
        if len(title) > 62: title = f"Débouchage {name} 7j/7 | ABS Débouchage"
        desc = f"WC, évier ou égout bouché à {name} ? Déboucheur disponible 7j/7, de 6h à 21h. Prix annoncé avant de partir, devis gratuit. Appelez le {PHONE_DISPLAY}."
        h1 = f"Débouchage à {e(name)}, <em>7j/7.</em>"
        lead = f"WC, évier, douche ou égout bouché à {name} ? Appelez : on vous donne le prix et l'heure d'arrivée avant de partir."
        label = f"Déboucheur {e(name)} · {v[5][0]}"
    else:
        title = f"Ontstopping {name} 7/7 – Ontstopper {v[5][0]} | ABS Débouchage"
        if len(title) > 62: title = f"Ontstopping {name} 7/7 | ABS Débouchage"
        desc = f"Wc, gootsteen of riool verstopt in {name}? Ontstopper 7/7. Prijs aan de telefoon voor we vertrekken, gratis offerte. Bel {PHONE_DISPLAY}."
        h1 = f"Ontstopping in {e(name)}, <em>7/7.</em>"
        lead = f"Wc, gootsteen, douche of riool verstopt in {name}? Bel ons: je krijgt de prijs en het aankomstuur voor we vertrekken."
        label = f"Ontstopper {e(name)} · {v[5][0]}"
    checks = ('<ul class="lp-checks">' + "".join(f'<li>{ico("check")}{e(c)}</li>' for c in u["chk"]) + '</ul>') if u["chk"] else ""
    slide = [("sewer" if v[2] == "wal" else "pipes", name, h1, lead, name)]
    faq = ville_faq(L, v)
    zone_t = (f"À {e(name)} et autour" if fr else f"In {e(name)} en omgeving")
    zone_p = (f"Nous intervenons à {name} ({cps}) et dans les communes proches : {', '.join(near)}. Au téléphone, vous connaissez l'heure d'arrivée estimée et le prix complet, déplacement compris, avant que le technicien parte. Vous décidez ensuite."
              if fr else
              f"We komen in {name} ({cps}) en de gemeenten in de buurt: {', '.join(near)}. Aan de telefoon ken je het geschatte aankomstuur en de volledige prijs, verplaatsing inbegrepen, voor de technieker vertrekt. Daarna beslis jij.")
    how = TX[L]["steps"]
    how_li = "".join(f'<li>{ico(ic)}<span><b>{e(a)}</b> {e(b)}</span></li>' for ic, a, b in how)
    body = hero(L, slide, crumbs=[(u["home"], url(L)), (name, None)], h1=label, cls="sv-hero", big_h1=True, extra=checks) + f"""
<section class="section soft" id="services"><div class="wrap">
 {sh(name, ("Quel est votre problème ?" if fr else "Wat is je probleem?"), ("Choisissez, ou appelez-nous directement." if fr else "Kies, of bel ons meteen."), center=True)}
 {cards(L)}
</div></section>
<section class="section" id="zones"><div class="wrap">
 <div class="cols2">
  <div class="box reveal"><h2><span class="ic b">{ico("pin")}</span>{zone_t}</h2>
   <p class="lc-p">{e(zone_p)}</p>
   <p class="lc-cp"><b>{"Codes postaux" if fr else "Postcodes"} :</b> {e(cps)} · {e(prov)}</p>
   <a class="btn btn-call btn-lg lp-call" href="tel:{PHONE_TEL}">{ico("phone")}<span>{u["call"]} · {PHONE_DISPLAY}</span></a></div>
  <div class="box reveal" data-d="1"><h2><span class="ic">{ico("euro")}</span>{("Comment ça se passe" if fr else "Hoe het werkt")}</h2><ul class="list lp-how">{how_li}</ul></div>
 </div>
{ville_local(L, v)}</div></section>""" + diagnostic(L) + gmb_section(L) + faq_section(L, faq, title=(f"Débouchage à {e(name)} : vos questions" if fr else f"Ontstopping in {e(name)}: je vragen")) + f"""
<section class="section-sm"><div class="wrap">
 <p class="sv-communes"><b>{"Tous nos services" if L == "fr" else "Al onze diensten"} :</b> {service_links(L)}.</p>
 <p class="sv-communes"><b>{("Wallonie" if fr else "Wallonië") if v[2] == "wal" else ("Flandre" if fr else "Vlaanderen")} :</b> {ville_links(L, v[2], v)}.</p>
 <p class="sv-communes"><b>{"Bruxelles" if fr else "Brussel"} :</b> {commune_links(L)}.</p>
</div></section>""" + band(L)
    crumbs = [(u["home"], abs_url(L)), (name, abs_url(L, slug))]
    svc = {"@context": "https://schema.org", "@type": "Service", "name": ("Débouchage à " if fr else "Ontstopping in ") + name,
           "serviceType": "Débouchage de canalisations" if fr else "Ontstopping van leidingen", "description": desc, "url": abs_url(L, slug),
           "provider": {"@id": SITE_URL + "/#business"},
           "areaServed": [{"@type": "City", "name": name, "address": {"@type": "PostalAddress", "postalCode": v[5][0], "addressRegion": prov, "addressCountry": "BE"}}] + [{"@type": "City", "name": n} for n in near],
           "availableChannel": {"@type": "ServiceChannel", "servicePhone": PHONE_TEL}}
    return layout(L, slug, title, desc, body, ville_slug(other, v), [business_schema(L), svc, faq_schema(faq), crumbs_schema(crumbs)])

def page_guide(L, g):
    u = UI[L]; fr = L == "fr"; other = u["other"]; c = g[L]
    out = []
    for b in c["blocks"]:
        k = b[0]
        if k == "h2": out.append(f"<h2>{e(b[1])}</h2>")
        elif k == "p": out.append(f"<p>{e(b[1])}</p>")
        elif k in ("ol", "ul"): out.append(f"<{k}>" + "".join(f"<li>{e(x)}</li>" for x in b[1]) + f"</{k}>")
        elif k == "link": out.append(f'<p><a class="more" href="{b[2]}" target="_blank" rel="noopener">{e(b[1])}{ico("arrow")}</a></p>')
        elif k == "note": out.append(f'<p class="gd-note">{e(b[1])}</p>')
    svc_link = ""
    if g["svc"]:
        sv = svc_by_id(g["svc"])
        svc_link = f'<a class="more" href="{url(L, sv["slug"][L])}">{e(sv[L]["name"])}{ico("arrow")}</a>'
    others = " · ".join(f'<a href="{url(L, x["slug"][L])}">{e(x[L]["nav"])}</a>' for x in GUIDES if x is not g)
    slide = [(g["photo"], "Guide" if fr else "Gids", e(c["h1"]), c["lead"], c["nav"])]
    body = hero(L, slide, crumbs=[(u["home"], url(L)), (c["nav"], None)], h1=("Guide pratique" if fr else "Praktische gids"), cls="sv-hero", big_h1=True) + f"""
<section class="section"><div class="wrap gd">
 <article class="gd-body">{"".join(out)}</article>
 <aside class="gd-side"><div class="box">
  <h2>{"Ça ne passe pas ?" if fr else "Lukt het niet?"}</h2>
  <p>{"Un technicien part chez vous, 7j/7, de 6h à 21h." if fr else "Een technieker vertrekt naar je toe, 7/7, van 6 tot 21 uur."}</p>
  {btn_call(L, "btn-lg", u["call"] + " · " + PHONE_DISPLAY)}
  {svc_link}
 </div></aside>
</div></section>""" + diagnostic(L, pre=g["svc"]) + f"""
<section class="section-sm"><div class="wrap">
 <p class="sv-communes"><b>{"Autres guides" if fr else "Andere gidsen"} :</b> {others}.</p>
 <p class="sv-communes"><b>{"Tous nos services" if L == "fr" else "Al onze diensten"} :</b> {service_links(L)}.</p>
 <p class="sv-communes"><b>{"Bruxelles" if fr else "Brussel"} :</b> {commune_links(L)}.</p>
</div></section>""" + band(L)
    crumbs = [(u["home"], abs_url(L)), (c["nav"], abs_url(L, g["slug"][L]))]
    art = {"@context": "https://schema.org", "@type": "Article", "headline": c["h1"], "description": c["desc"], "inLanguage": "fr-BE" if fr else "nl-BE",
           "mainEntityOfPage": abs_url(L, g["slug"][L]), "image": photo_url(g["photo"], 1200), "datePublished": "2026-11-17",
           "author": {"@id": SITE_URL + "/#business"}, "publisher": {"@id": SITE_URL + "/#business"}}
    return layout(L, g["slug"][L], c["title"], c["desc"], body, g["slug"][other], [business_schema(L), art, crumbs_schema(crumbs)])


def page_404():
    L = "fr"; u = UI[L]
    art = '''<svg viewBox="0 0 300 300" role="img" aria-label="Une ventouse débouche un tuyau">
 <rect x="20" y="236" width="260" height="14" rx="7" fill="#e5e9ef"/>
 <path d="M110 236V214Q110 200 124 200H176Q190 200 190 214V236" fill="#cfd6e0"/>
 <ellipse cx="150" cy="202" rx="40" ry="7" fill="#9fb0c4"/>
 <ellipse cx="150" cy="203" rx="30" ry="4" fill="#38bdf8"/>
 <circle class="nf-bub" cx="140" cy="196" r="5" fill="none" stroke="#38bdf8" stroke-width="2"/>
 <circle class="nf-bub" cx="162" cy="192" r="4" fill="none" stroke="#38bdf8" stroke-width="2"/>
 <circle class="nf-bub" cx="150" cy="190" r="6" fill="none" stroke="#38bdf8" stroke-width="2"/>
 <g class="nf-plunger"><rect x="144" y="40" width="12" height="130" rx="6" fill="#1156c7"/><rect x="138" y="34" width="24" height="14" rx="7" fill="#164f9e"/>
 <path class="nf-cup" d="M114 196Q114 164 150 164Q186 164 186 196Z" fill="#0a111a"/></g>
 <text x="150" y="285" text-anchor="middle" font-size="40" font-weight="800" fill="#cfd6e0" font-family="Plus Jakarta Sans, sans-serif">404</text>
</svg>'''
    body = f'''<section class="section page-top"><div class="wrap nf">
 <div>
 {chip("Erreur 404")}
 <h1 style="font-size:clamp(34px,4.4vw,52px);margin:18px 0 16px">Oups, cette page est bouchée.</h1>
 <p style="font-size:18px;max-width:620px;margin-bottom:28px">{u["notfound_lead"]}</p>
 <div class="cta-row"><a class="btn btn-call btn-lg" href="/">{ico("zap")}<span>Déboucher : retour à l’accueil</span></a>{btn_call(L, "btn-lg btn-line")}</div>
 <p style="margin-top:24px"><a class="more" href="/nl/">Nederlands – {UI["nl"]["notfound"]}{ico("arrow")}</a></p>
 </div>
 <div class="nf-art">{art}</div>
</div></section>'''
    return layout(L, "404", f'{u["notfound"]} | {BRAND}', u["notfound_lead"], body, "", noindex=True, current="solid")


# ---------------------------------------------------------------- écriture
# Sous-dossier d'hébergement (ex. GitHub Pages sans domaine : BASE_PATH=/abs-debouchage).
# Vide quand le site est servi à la racine d'un domaine (absdebouchage.be).
BASE = os.environ.get("BASE_PATH", "").rstrip("/")

# 25/12/2026 : offre « déplacement offert si on débouche », PRÊTE MAIS PAS CONFIRMÉE par ABS (Houssam).
# Mettre True seulement après son accord : ABS renonce alors vraiment aux 50 € sur la facture, sans augmenter le prix du débouchage
# (un service annoncé gratuit ne peut pas être caché dans le prix). Activer pour un essai : OFFRE_DEPLACEMENT=1 python3 src/build.py
OFFRE_DEPLACEMENT = os.environ.get("OFFRE_DEPLACEMENT") == "1" or False
OFFRE_TEXTES = [
    ("Déplacement 50 €, garantie 6 mois", "Déplacement offert si on débouche, garantie 6 mois"),
    ("Le déplacement est de 50 €.", "Le déplacement est offert si on débouche. Si le technicien est venu et que vous refusez le prix, seul le déplacement de 50 € est dû."),
    ("Déplacement 50 €", "Déplacement offert si on débouche"),
    ("Verplaatsing € 50", "Verplaatsing gratis bij ontstopping"),
]

def write(rel, content):
    if OFFRE_DEPLACEMENT and isinstance(content, str):
        for x, y in OFFRE_TEXTES:
            content = content.replace(x, y)
    p = os.path.join(OUT, rel)
    os.makedirs(os.path.dirname(p), exist_ok=True)
    if BASE and rel.endswith((".html", ".webmanifest")):
        import re
        content = re.sub(r'((?:href|src|action|content)=")/(?!/)', r"\1" + BASE + "/", content)
        content = re.sub(r'(srcset="[^"]*)', lambda m: re.sub(r'(^|, )/(?!/)', r"\1" + BASE + "/", m.group(1)), content)
        content = content.replace('"start_url": "/"', '"start_url": "' + BASE + '/"')
    if rel.endswith(".html") and not rel.startswith("nl/"):
        content = fr_typo(content)
    with open(p, "w", encoding="utf-8") as f:
        f.write(content)

_TYPO_SPLIT = re.compile(r'(<script\b.*?</script>|<style\b.*?</style>|<[^>]+>)', re.S)
_TYPO_BEFORE = re.compile(r'(?<!\s) ([?!:;»])')
def fr_typo(html):
    """Typographie française : espace insécable avant ? ! : ; » et après «, pour qu'une ponctuation
    ne tombe jamais seule en début de ligne. Ne touche ni aux balises, ni aux scripts, ni aux styles."""
    parts = _TYPO_SPLIT.split(html)
    for i in range(0, len(parts), 2):
        t = _TYPO_BEFORE.sub("\u00a0\\1", parts[i])
        parts[i] = t.replace("\u00ab ", "\u00ab\u00a0")
    return "".join(parts)

def build():
    # on garde les images générées (og, favicon) si elles existent
    keep = {}
    for k in ("assets/og.png", "assets/og-nl.png", "assets/logo.png", "apple-touch-icon.png", "favicon.ico", "icon-192.png", "icon-512.png"):
        p = os.path.join(OUT, k)
        if os.path.exists(p):
            keep[k] = open(p, "rb").read()
    if os.path.exists(OUT): shutil.rmtree(OUT)
    os.makedirs(OUT)
    for k, v in keep.items():
        os.makedirs(os.path.dirname(os.path.join(OUT, k)), exist_ok=True)
        open(os.path.join(OUT, k), "wb").write(v)
    os.makedirs(os.path.join(OUT, "assets"), exist_ok=True)
    from scenes import scene_css
    with open(os.path.join(OUT, "assets", "styles.css"), "w") as f:   # styles + animations des scènes services
        f.write(open(os.path.join(ROOT, "assets", "styles.css")).read() + "\n/* ---------- Scènes animées des services (généré par scenes.py) ---------- */\n" + scene_css() + "\n" + open(os.path.join(ROOT, "assets", "refonte.css")).read() + "\n")
    shutil.copy(os.path.join(ROOT, "assets", "app.js"), os.path.join(OUT, "assets", "app.js"))
    shutil.copy(os.path.join(ROOT, "assets", "fx.js"), os.path.join(OUT, "assets", "fx.js"))
    # police hébergée sur le site (pas de Google Fonts : rien n'est envoyé à Google, conforme RGPD)
    os.makedirs(os.path.join(OUT, "assets", "fonts"), exist_ok=True)
    os.makedirs(os.path.join(OUT, "assets", "video"), exist_ok=True)
    for f in ("hero-v2.jpg", "hero-v2-480.webp", "hero-v2-800.webp", "hero-v2-941.webp", "hero-v2-1400.webp", "hero-v2-480.avif", "hero-v2-800.avif", "hero-v2-941.avif", "hero-v2-1400.avif"):
        shutil.copy(os.path.join(ROOT, "assets", "video", f), os.path.join(OUT, "assets", "video", f))
    for f in ("plus-jakarta-sans.woff2", "OFL.txt"):
        shutil.copy(os.path.join(ROOT, "assets", "fonts", f), os.path.join(OUT, "assets", "fonts", f))
    shutil.copy(os.path.join(ROOT, "assets", "hero-pipe.js"), os.path.join(OUT, "assets", "hero-pipe.js"))
    # 23/12 : illustrations dessinées (technicien ABS vu de dos)
    os.makedirs(os.path.join(OUT, "assets", "img"), exist_ok=True)
    for f in sorted(os.listdir(os.path.join(ROOT, "assets", "img"))):
        shutil.copy(os.path.join(ROOT, "assets", "img", f), os.path.join(OUT, "assets", "img", f))

    urls = []  # (fr_page, nl_page, priority)
    for L in ("fr", "nl"):
        pre = "" if L == "fr" else "nl/"
        write(pre + "index.html", page_home(L))
        for s in SERVICES:
            write(pre + s["slug"][L] + ".html", page_service(L, s))
        u = UI[L]
        write(pre + u["about_slug"] + ".html", page_about(L))
        write(pre + u["contact_slug"] + ".html", page_contact(L))
        write(pre + u["privacy_slug"] + ".html", page_privacy(L))
        write(pre + u["legal_slug"] + ".html", page_legal(L))
        for c in COMMUNES:
            write(pre + commune_slug(L, c) + ".html", page_commune(L, c))
        for g in GUIDES:
            write(pre + g["slug"][L] + ".html", page_guide(L, g))
        for v in VILLES:
            write(pre + ville_slug(L, v) + ".html", page_ville(L, v))
    write("404.html", page_404())

    pairs = [("", "", "1.0")] + [(s["slug"]["fr"], s["slug"]["nl"], "0.9") for s in SERVICES] + \
            [(UI["fr"]["contact_slug"], UI["nl"]["contact_slug"], "0.7"), (UI["fr"]["about_slug"], UI["nl"]["about_slug"], "0.6"),
             (UI["fr"]["privacy_slug"], UI["nl"]["privacy_slug"], "0.2"), (UI["fr"]["legal_slug"], UI["nl"]["legal_slug"], "0.2")]
    pairs += [(commune_slug("fr", c), commune_slug("nl", c), "0.8") for c in COMMUNES] + [(ville_slug("fr", v), ville_slug("nl", v), "0.8") for v in VILLES] + [(g["slug"]["fr"], g["slug"]["nl"], "0.6") for g in GUIDES]
    sm = ['<?xml version="1.0" encoding="UTF-8"?>', '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9" xmlns:xhtml="http://www.w3.org/1999/xhtml">']
    for fr, nl, pr in pairs:
        for L, pg in (("fr", fr), ("nl", nl)):
            sm.append(f'<url><loc>{abs_url(L, pg)}</loc><lastmod>{TODAY}</lastmod><priority>{pr}</priority>'
                      f'<xhtml:link rel="alternate" hreflang="fr-BE" href="{abs_url("fr", fr)}"/>'
                      f'<xhtml:link rel="alternate" hreflang="nl-BE" href="{abs_url("nl", nl)}"/>'
                      f'<xhtml:link rel="alternate" hreflang="x-default" href="{abs_url("fr", fr)}"/></url>')
    sm.append("</urlset>")
    write("sitemap.xml", "\n".join(sm))
    llms = ["# ABS Débouchage", "",
            "> Entreprise de débouchage d'urgence basée à Bruxelles, active dans toute la Belgique, 7j/7. Devis gratuit, prix annoncé avant l'intervention. Site en français et en néerlandais.", "",
            f"- Téléphone : {PHONE_DISPLAY} (aussi sur WhatsApp)",
            "- Zone : toute la Belgique (Bruxelles, Wallonie, Flandre), base à Bruxelles",
            "- Méthodes : furet électrique, hydrocurage haute pression, inspection caméra HD avec rapport vidéo ; pas de produits chimiques corrosifs.", "",
            "## Services (FR)"] + [f"- [{s['fr']['name']}]({abs_url('fr', s['slug']['fr'])}): {s['fr']['card']}" for s in SERVICES] + ["",
            "## Diensten (NL)"] + [f"- [{s['nl']['name']}]({abs_url('nl', s['slug']['nl'])}): {s['nl']['card']}" for s in SERVICES] + ["",
"## Communes de Bruxelles"] + [f"- [Débouchage {c[0]}]({abs_url('fr', commune_slug('fr', c))})" for c in COMMUNES] + ["",
            "## Wallonie et Flandre"] + [f"- [Débouchage {v[0]}]({abs_url('fr', ville_slug('fr', v))}) · [Ontstopping {v[1]}]({abs_url('nl', ville_slug('nl', v))})" for v in VILLES] + ["",
            "## Guides"] + [f"- [{g['fr']['nav']}]({abs_url('fr', g['slug']['fr'])}): {g['fr']['desc']}" for g in GUIDES] + ["",
            "## Pages", f"- [Accueil]({abs_url('fr')})", f"- [Contact]({abs_url('fr', UI['fr']['contact_slug'])})", f"- [À propos]({abs_url('fr', UI['fr']['about_slug'])})", f"- [Nederlands]({abs_url('nl')})"]
    write("llms.txt", "\n".join(llms) + "\n")
    write("robots.txt", f"User-agent: *\nAllow: /\n\nSitemap: {SITE_URL}/sitemap.xml\n")
    write("favicon.svg", LOGO.replace('aria-hidden="true"', 'xmlns="http://www.w3.org/2000/svg"'))
    # Cloudflare Pages : en-têtes de cache et redirections (équivalent de netlify.toml)
    write("_headers", """/*
  Cache-Control: public, max-age=0, must-revalidate
  X-Content-Type-Options: nosniff
  Referrer-Policy: strict-origin-when-cross-origin
  X-Frame-Options: SAMEORIGIN
  Strict-Transport-Security: max-age=31536000; includeSubDomains
  Content-Security-Policy: default-src 'self'; script-src 'self' 'unsafe-inline' https://*.googletagmanager.com https://*.googleadservices.com https://*.google.com https://*.gstatic.com https://*.doubleclick.net https://*.googlesyndication.com https://static.cloudflareinsights.com https://www.clarity.ms https://*.clarity.ms; connect-src 'self' https://*.clarity.ms https://c.bing.com https://*.googletagmanager.com https://*.googleadservices.com https://*.google.com https://*.google.be https://google.com https://*.gstatic.com https://*.doubleclick.net https://*.googlesyndication.com https://*.google-analytics.com https://*.analytics.google.com https://cloudflareinsights.com; img-src 'self' data: https:; style-src 'self' 'unsafe-inline'; font-src 'self'; media-src 'self'; manifest-src 'self'; frame-src https://*.google.com https://maps.google.com https://*.doubleclick.net https://*.googletagmanager.com; object-src 'none'; base-uri 'self'; form-action 'self'; frame-ancestors 'self'; upgrade-insecure-requests

/favicon.svg
  ! Cache-Control
  Cache-Control: public, max-age=604800

/favicon.ico
  ! Cache-Control
  Cache-Control: public, max-age=604800

/apple-touch-icon.png
  ! Cache-Control
  Cache-Control: public, max-age=604800

/site.webmanifest
  ! Cache-Control
  Cache-Control: public, max-age=604800

/assets/*
  ! Cache-Control
  Cache-Control: public, max-age=31536000, immutable

/api/*
  ! Cache-Control
  Cache-Control: no-store
  X-Robots-Tag: noindex
""")
    # Fichier de vérification Google Search Console (compte absdebouchage@gmail.com) : ne pas supprimer
    write("google2196b988844a437f.html", "google-site-verification: google2196b988844a437f.html")
    # Fichier de vérification Bing Webmaster Tools (compte absdebouchage@gmail.com) : ne pas supprimer
    write("BingSiteAuth.xml", '<?xml version="1.0"?>\n<users>\n\t<user>8420E670895D3757EB23A544A1AE15D4</user>\n</users>\n')
    write("_redirects", "/fr/* /:splat 301\n/debouchage-toilette /debouchage-sanibroyeur 301\n/debouchage-toilette.html /debouchage-sanibroyeur 301\n")
    write("site.webmanifest", json.dumps({"name": BRAND, "short_name": "ABS", "start_url": "/", "display": "standalone",
          "background_color": "#0b131f", "theme_color": "#0b131f",
          "icons": [{"src": "/icon-192.png", "sizes": "192x192", "type": "image/png"}, {"src": "/icon-512.png", "sizes": "512x512", "type": "image/png"}]}))
    from optimize import optimize
    a, b = optimize(OUT)
    print(f"CSS : {a//1024} Ko -> {b//1024} Ko (intégré dans les pages)")
    print("OK –", sum(len(f) for _, _, f in os.walk(OUT)), "fichiers dans public/")

if __name__ == "__main__":
    build()
