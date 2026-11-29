#!/usr/bin/env python3
"""Renames the whole site: logos, favicon, page titles, checkout popup, admin screens, footer.
Usage:  python3 rebrand.py "Elite Bazaar"      (run from the project folder; safe to run again with a new name)"""
import re, sys, os, glob

if len(sys.argv) < 2:
    sys.exit('Usage: python3 rebrand.py "Your Site Name"')
NAME = sys.argv[1].strip()
if not re.fullmatch(r"[A-Za-z0-9 &'.\-]{2,30}", NAME):
    sys.exit("Use 2-30 characters: letters, numbers, spaces and & ' . - only")
UPPER = NAME.upper()
H = NAME.replace("&", "&amp;")          # for HTML / JSX text
HU = UPPER.replace("&", "&amp;")
ROOT = os.getcwd()
for d in ("client", "admin"):
    if not os.path.isdir(os.path.join(ROOT, d)):
        sys.exit("Run this from the project folder (the one containing client, admin and server).")

def read(p):
    s = open(p, newline="").read()
    return s, "\r\n" in s, s.replace("\r\n", "\n")
def write(p, t, crlf):
    open(p, "w", newline="").write(t.replace("\n", "\r\n") if crlf else t)
def edit(path, fn, label):
    p = os.path.join(ROOT, path)
    if not os.path.exists(p):
        print("  skipped (missing):", path); return
    s, crlf, t = read(p)
    t2 = fn(t)
    if t2 != t:
        write(p, t2, crlf); print("  updated:", path, "-", label)
    else:
        print("  unchanged:", path, "-", label)

# ------------------------------------------------------------------ logos
FONT = "Inter, 'Segoe UI', Roboto, Arial, Helvetica, sans-serif"
def svg_wordmark():
    parts = NAME.split(" ", 1)
    first, rest = parts[0], (parts[1] if len(parts) > 1 else "")
    fs = max(18, min(40, int(222 / (max(len(NAME), 1) * 0.6))))
    tail = f'<tspan fill="#d97706">&#160;{rest.replace("&", "&amp;")}</tspan>' if rest else ""
    return f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 306 100" role="img" aria-label="{H}">
  <defs>
    <linearGradient id="b" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="#0f172a"/><stop offset="1" stop-color="#334155"/></linearGradient>
    <linearGradient id="a" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="#fbbf24"/><stop offset="1" stop-color="#d97706"/></linearGradient>
  </defs>
  <rect x="4" y="14" width="72" height="72" rx="20" fill="url(#b)"/>
  <text x="40" y="67" text-anchor="middle" font-family="{FONT}" font-size="48" font-weight="800" fill="url(#a)">{H[0].upper()}</text>
  <text x="88" y="{50 + fs // 3}" font-family="{FONT}" font-size="{fs}" font-weight="800" letter-spacing="-0.5" fill="#0f172a">{first.replace("&", "&amp;")}{tail}</text>
</svg>
'''
def svg_monogram(w=100, h=96, fs=62):
    return f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" role="img" aria-label="{H}">
  <defs>
    <linearGradient id="b" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="#0f172a"/><stop offset="1" stop-color="#334155"/></linearGradient>
    <linearGradient id="a" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="#fbbf24"/><stop offset="1" stop-color="#d97706"/></linearGradient>
  </defs>
  <rect width="{w}" height="{h}" rx="{int(min(w, h) * 0.26)}" fill="url(#b)"/>
  <text x="{w / 2}" y="{h * 0.7}" text-anchor="middle" font-family="{FONT}" font-size="{fs}" font-weight="800" fill="url(#a)">{H[0].upper()}</text>
</svg>
'''
def put(path, text):
    p = os.path.join(ROOT, path)
    os.makedirs(os.path.dirname(p), exist_ok=True)
    open(p, "w").write(text); print("  wrote:", path)

print("Logos and favicons")
put("client/src/assets/images/logo.svg", svg_wordmark())
put("admin/src/assets/images/logo.svg", svg_monogram())
put("client/public/favicon.svg", svg_monogram(64, 64, 42))
put("admin/public/favicon.svg", svg_monogram(64, 64, 42))

# point every import of the old image logo at the new SVG
print("Logo imports")
for app, old in (("client", "logo.jpg"), ("admin", "logo.png")):
    for f in glob.glob(f"{ROOT}/{app}/src/**/*.js", recursive=True):
        s, crlf, t = read(f)
        t2 = re.sub(r'(assets/images/)' + re.escape(old) + r'(")', r"\1logo.svg\2", t)
        if t2 != t:
            write(f, t2, crlf); print("  updated:", os.path.relpath(f, ROOT))

# ------------------------------------------------------------------ html head
def head(title, desc):
    def fn(t):
        t = re.sub(r"<title>[^<]*</title>", f"<title>{title}</title>", t, count=1)
        t = re.sub(r'(<meta\s+name="description"\s+content=")[^"]*(")', r"\g<1>" + desc.replace("\\", "") + r"\2", t, count=1)
        t = re.sub(r'(<meta\s+name="theme-color"\s+content=")[^"]*(")', r"\g<1>#0f172a\2", t, count=1)
        if "favicon.svg" not in t:
            t = t.replace('<link rel="icon"', '<link rel="icon" type="image/svg+xml" href="%PUBLIC_URL%/favicon.svg" />\n    <link rel="icon"', 1)
        return t
    return fn
print("Page titles")
edit("client/public/index.html", head(f"{H} | Online Shopping", f"{H} - shop electronics, fashion, home and more with fast delivery and secure payments."), "title, description, favicon")
edit("admin/public/index.html", head(f"{H} Admin", f"{H} admin dashboard."), "title, favicon")

# ------------------------------------------------------------------ storefront text
print("Storefront text")
edit("client/src/Pages/Checkout/index.js",
     lambda t: re.sub(r'(\n\s+name: ")[^"]*(",\s*\n\s+description: "Order payment")', lambda m: m.group(1) + NAME.replace('"', "") + m.group(2), t, count=1),
     "Razorpay popup name")
edit("client/src/Components/Footer/index.js",
     lambda t: re.sub(r'<p className="mb-0"(?: data-brand="copy")?>(?:Copyright 2024\. All rights reserved|&copy;[^<]*|©[^<]*)</p>',
                      f'<p className="mb-0" data-brand="copy">&copy; {{new Date().getFullYear()}} {H}. All rights reserved.</p>', t, count=1),
     "footer copyright")
edit("client/src/Components/Header/index.js",
     lambda t: re.sub(r"Due to the <b>COVID 19</b> epidemic, orders may be processed\s+with a slight delay",
                      "<b>Free delivery</b> on orders above ₹999 &nbsp;•&nbsp; Easy 7-day returns &nbsp;•&nbsp; 100% secure payments", t, count=1),
     "top announcement strip")

# ------------------------------------------------------------------ admin text
print("Admin text")
for f in ("admin/src/components/Header/index.js", "admin/src/pages/Login/index.js", "admin/src/pages/SignUp/index.js", "admin/src/pages/OtpVerify/index.js"):
    def fn(t):
        t = t.replace('<span className="ml-2">ECOMMERCE</span>', f'<span className="ml-2" data-brand="name">{HU}</span>')
        t = re.sub(r'<span className="ml-2" data-brand="name">[^<]*</span>', f'<span className="ml-2" data-brand="name">{HU}</span>', t)
        t = t.replace('<span className="text-sky">ECOMMERCE DASHBOARD</span>', f'<span className="text-sky" data-brand="dash">{HU} DASHBOARD</span>')
        t = re.sub(r'<span className="text-sky" data-brand="dash">[^<]*</span>', f'<span className="text-sky" data-brand="dash">{HU} DASHBOARD</span>', t)
        return t
    edit(f, fn, "brand name")

open(os.path.join(ROOT, ".brand"), "w").write(NAME + "\n")
print(f'\nDone. The site is now called "{NAME}".')
