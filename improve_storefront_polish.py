#!/usr/bin/env python3
"""Storefront polish: footer, "page not found" page, browser tab titles, and fixes found by testing in a browser.
  * Footer: the leftover grocery-store template (fruit & vegetables, "$70", dead links, a newsletter box that did
    nothing) is replaced with a real footer: trust points, links to your categories and account pages, contact
    details and social icons (shown only when filled in), and a newsletter that saves emails.
  * A friendly 404 page with a search box, instead of a blank screen for unknown addresses.
  * Browser tab titles that follow the page, e.g. "Sony WH-1000XM5 | Elite Bazaar".
  * Fixes: the phone's bottom icon bar and search panel were pinned to the wrong place by the blurred header;
    product names were cut at 20 characters; prices were cut off on phones; the home page left a blank quarter-width
    gap without side banners; invisible view-toggle and wishlist remove buttons; the whole site could go blank if the
    country-list service replied with something unexpected.
  * Your shop details live in client/src/siteConfig.js (email, phone, address, social links).
Usage (from the project folder):  python3 improve_storefront_polish.py        Safe to run twice; the old footer is kept as .bak."""
import json, os, re, shutil, sys

ROOT = os.getcwd()
SRC = os.path.join(ROOT, "client", "src")
SERVER = os.path.join(ROOT, "server")
for need in (SRC, os.path.join(SERVER, "index.js"), os.path.join(SRC, "App.js")):
    if not os.path.exists(need):
        sys.exit("Run this from the project folder (the one containing client, admin and server).")

SITE_CONFIG = r'''// One place for your shop's details. Edit the values below, save, and the footer updates.
// Leave a value empty ("") to hide it.
export const SITE = {
  name: "Elite Bazaar",
  tagline: "Quality products, fair prices and fast delivery.",
  supportEmail: "", // for example "support@yourdomain.com"
  supportPhone: "", // for example "+91 98765 43210"
  address: "", // for example "Kolkata, West Bengal, India"
  // Full web addresses, for example "https://instagram.com/yourshop". Empty icons are hidden.
  social: { facebook: "", instagram: "", twitter: "", youtube: "" },
};
'''

FOOTER = r'''import { useContext, useState } from "react";
import { Link } from "react-router-dom";
import Button from "@mui/material/Button";
import { FaTruck, FaUndoAlt, FaLock, FaHeadset, FaFacebookF, FaTwitter, FaInstagram, FaYoutube } from "react-icons/fa";
import { IoMailOutline, IoCallOutline, IoLocationOutline } from "react-icons/io5";

import { MyContext } from "../../App";
import { postData } from "../../utils/api";
import { SITE } from "../../siteConfig";
import logo from "../../assets/images/logo.svg";

// Edit these four lines to match your real policies.
const TRUST = [
  { icon: <FaTruck />, title: "Free delivery", text: "On every order" },
  { icon: <FaUndoAlt />, title: "Easy returns", text: "7-day return window" },
  { icon: <FaLock />, title: "Secure payments", text: "Protected by Razorpay" },
  { icon: <FaHeadset />, title: "Friendly support", text: "We're here to help" },
];

const SOCIALS = [
  ["facebook", <FaFacebookF />, "Facebook"],
  ["instagram", <FaInstagram />, "Instagram"],
  ["twitter", <FaTwitter />, "X (Twitter)"],
  ["youtube", <FaYoutube />, "YouTube"],
];

const Footer = () => {
  const context = useContext(MyContext);
  const [email, setEmail] = useState("");
  const [website, setWebsite] = useState(""); // hidden field: only bots fill it in
  const [busy, setBusy] = useState(false);

  const categories = Array.isArray(context.categoryData) ? context.categoryData.slice(0, 7) : [];
  const socials = SOCIALS.filter(([key]) => SITE.social && SITE.social[key]);

  const notify = (msg, error = false) => context.setAlertBox({ open: true, error, msg });

  const subscribe = async (e) => {
    e.preventDefault();
    if (busy) return;
    if (!email.trim()) {
      notify("Please enter your email address.", true);
      return;
    }
    setBusy(true);
    const res = await postData("/api/newsletter", { email, website });
    setBusy(false);
    if (res && res.success) {
      setEmail("");
      notify(res.msg || "Thanks for subscribing!");
    } else {
      notify((res && res.msg) || "Could not subscribe right now. Please try again.", true);
    }
  };

  return (
    <footer className="siteFooter">
      <div className="footTrust">
        <div className="container">
          {TRUST.map((item) => (
            <div className="footTrustItem" key={item.title}>
              {item.icon}
              <div>
                <b>{item.title}</b>
                <span>{item.text}</span>
              </div>
            </div>
          ))}
        </div>
      </div>

      <div className="container footMain">
        <div className="footBrand">
          <Link to="/"><img src={logo} alt={SITE.name} className="footLogo" /></Link>
          <p>{SITE.tagline}</p>
          <ul className="footContact">
            {SITE.supportEmail && <li><IoMailOutline /> <a href={`mailto:${SITE.supportEmail}`}>{SITE.supportEmail}</a></li>}
            {SITE.supportPhone && <li><IoCallOutline /> <a href={`tel:${SITE.supportPhone.replace(/\s+/g, "")}`}>{SITE.supportPhone}</a></li>}
            {SITE.address && <li><IoLocationOutline /> <span>{SITE.address}</span></li>}
          </ul>
          {socials.length > 0 && (
            <div className="footSocials">
              {socials.map(([key, icon, label]) => (
                <a key={key} href={SITE.social[key]} target="_blank" rel="noopener noreferrer" aria-label={label}>{icon}</a>
              ))}
            </div>
          )}
        </div>

        <div>
          <h5>Shop</h5>
          <ul>
            {categories.length === 0 && <li><Link to="/">All products</Link></li>}
            {categories.map((cat) => (
              <li key={cat.id || cat._id}><Link to={`/products/category/${cat.id || cat._id}`}>{cat.name}</Link></li>
            ))}
          </ul>
        </div>

        <div>
          <h5>My account</h5>
          <ul>
            <li><Link to="/orders">My orders</Link></li>
            <li><Link to="/my-list">Wishlist</Link></li>
            <li><Link to="/cart">Cart</Link></li>
            <li><Link to="/my-account">Account settings</Link></li>
            <li><Link to="/signIn">Sign in</Link></li>
          </ul>
        </div>

        <div className="footNews">
          <h5>Stay in the loop</h5>
          <p>Get updates on new arrivals and offers. No spam, unsubscribe any time.</p>
          <form onSubmit={subscribe} noValidate>
            <input
              type="email"
              placeholder="Your email address"
              aria-label="Email address"
              autoComplete="email"
              value={email}
              onChange={(e) => setEmail(e.target.value)}
            />
            <input
              type="text"
              name="website"
              tabIndex={-1}
              autoComplete="off"
              aria-hidden="true"
              className="hpField"
              value={website}
              onChange={(e) => setWebsite(e.target.value)}
            />
            <Button type="submit" className="btn-blue" disabled={busy}>{busy ? "..." : "Subscribe"}</Button>
          </form>
        </div>
      </div>

      <div className="footBottom">
        <div className="container">
          <span>&copy; {new Date().getFullYear()} {SITE.name}. All rights reserved.</span>
          <span>Payments secured by Razorpay</span>
        </div>
      </div>
    </footer>
  );
};

export default Footer;
'''

NOT_FOUND = r'''import { useContext, useEffect, useState } from "react";
import { Link, useNavigate } from "react-router-dom";
import Button from "@mui/material/Button";
import { IoIosSearch } from "react-icons/io";

import { MyContext } from "../../App";

const NotFound = () => {
  const [query, setQuery] = useState("");
  const history = useNavigate();
  const context = useContext(MyContext);

  useEffect(() => {
    window.scrollTo(0, 0);
    if (context.setEnableFilterTab) context.setEnableFilterTab(false);
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, []);

  const search = (e) => {
    e.preventDefault();
    if (query.trim()) history(`/search?q=${encodeURIComponent(query.trim())}`);
  };

  return (
    <section className="section notFound">
      <div className="container text-center">
        <div className="nfCode">404</div>
        <h2>We can't find that page</h2>
        <p>The link may be broken, or the page may have moved. Try searching, or head back to the shop.</p>
        <form className="nfSearch" onSubmit={search}>
          <input
            type="text"
            placeholder="Search for products..."
            aria-label="Search products"
            value={query}
            onChange={(e) => setQuery(e.target.value)}
          />
          <Button type="submit" aria-label="Search"><IoIosSearch /></Button>
        </form>
        <div className="nfActions">
          <Link to="/"><Button className="btn-blue btn-lg btn-big btn-round">Back to home</Button></Link>
        </div>
      </div>
    </section>
  );
};

export default NotFound;
'''

PAGE_TITLE = r'''import { useEffect } from "react";
import { useLocation } from "react-router-dom";
import { SITE } from "../../siteConfig";

const TITLES = {
  "/cart": "Your Cart",
  "/checkout": "Checkout",
  "/orders": "My Orders",
  "/my-list": "My Wishlist",
  "/my-account": "My Account",
  "/signIn": "Sign In",
  "/signUp": "Create Account",
  "/verifyOTP": "Verify Your Email",
  "/changePassword": "Reset Password",
};

// Keeps the browser tab title in step with the page. Product and category pages set their own title.
const PageTitle = () => {
  const { pathname, search } = useLocation();

  useEffect(() => {
    if (pathname.startsWith("/products/") || pathname.startsWith("/product/")) return;
    let title;
    if (pathname === "/") {
      document.title = `${SITE.name} | Online Shopping`;
      return;
    }
    if (pathname === "/search") {
      const q = (new URLSearchParams(search).get("q") || "").trim();
      title = q ? `Results for "${q}"` : "Search";
    } else {
      title = TITLES[pathname] || "Page not found";
    }
    document.title = `${title} | ${SITE.name}`;
  }, [pathname, search]);

  return null;
};

export default PageTitle;
'''

FOOTER_CSS = r'''/* Footer, 404 page and newsletter form. Loaded after theme-home.css. Delete this file and its import to undo. */

/* Phones and tablets: no frosted-glass header. A blurred header makes the browser pin the bottom icon bar and the
   full-screen search panel (position: fixed) to the header instead of the screen, which moved the bar to the top. */
@media (max-width: 992px) {
  .headerWrapper, .headerWrapperFixed { backdrop-filter: none !important; -webkit-backdrop-filter: none !important; background: #fff !important; }
}
footer.siteFooter { height: auto !important; background: #fff; border-top: 1px solid var(--border); padding: 0 !important; margin-top: 40px; }
.footTrust { background: #f8fafc; border-bottom: 1px solid var(--border); }
.footTrust .container { display: grid; grid-template-columns: repeat(4, 1fr); gap: 18px; padding: 22px 15px; }
.footTrustItem { display: flex; align-items: center; gap: 12px; }
.footTrustItem svg { flex-shrink: 0; font-size: 26px; color: var(--accent-dark); }
.footTrustItem b { display: block; font-size: 14px; color: var(--text); }
.footTrustItem span { font-size: 12.5px; color: var(--muted); }
.footMain { display: grid; grid-template-columns: 1.5fr 1fr 1fr 1.5fr; gap: 36px; padding: 42px 15px 28px; }
footer.siteFooter h5 { font-size: 13px; font-weight: 800; letter-spacing: 0.08em; text-transform: uppercase; color: var(--text) !important; margin: 0 0 16px; }
footer.siteFooter ul { list-style: none; padding: 0; margin: 0; }
footer.siteFooter ul li { margin-bottom: 10px; }
footer.siteFooter ul a { color: var(--muted); font-size: 14px; text-decoration: none; }
footer.siteFooter ul a:hover { color: var(--accent-dark); }
.footLogo { width: 170px; max-width: 100%; margin-bottom: 12px; }
.footBrand p { color: var(--muted); font-size: 14px; max-width: 320px; }
.footContact li { display: flex; align-items: center; gap: 8px; color: var(--muted); font-size: 14px; }
.footContact svg { color: var(--accent-dark); flex-shrink: 0; }
.footSocials { display: flex; gap: 10px; margin-top: 14px; }
.footSocials a { width: 38px; height: 38px; border-radius: 50%; border: 1px solid var(--border); display: flex; align-items: center; justify-content: center; color: var(--text); transition: all 0.25s var(--ease); }
.footSocials a:hover { background: var(--brand); color: #fff; border-color: var(--brand); transform: translateY(-3px); }
.footNews p { color: var(--muted); font-size: 14px; }
.footNews form { position: relative; display: flex; gap: 8px; margin-top: 12px; }
.footNews input[type="email"] { flex: 1; min-width: 0; border: 1.5px solid var(--border); border-radius: 12px; padding: 11px 14px; font-size: 14px; transition: border-color 0.2s, box-shadow 0.2s; }
.footNews input[type="email"]:focus { outline: none; border-color: var(--accent); box-shadow: 0 0 0 4px rgba(245, 158, 11, 0.18); }
.footNews .hpField { position: absolute; left: -9999px; width: 1px; height: 1px; opacity: 0; }
.footBottom { border-top: 1px solid var(--border); background: #f8fafc; }
.footBottom .container { display: flex; justify-content: space-between; flex-wrap: wrap; gap: 8px; padding: 16px 15px; font-size: 13px; color: var(--muted); }
@media (max-width: 992px) { .footTrust .container { grid-template-columns: repeat(2, 1fr); } .footMain { grid-template-columns: 1fr 1fr; } }
@media (max-width: 576px) { .footTrust .container, .footMain { grid-template-columns: 1fr; } .footBottom .container { justify-content: center; text-align: center; } }

/* ---- fixes found by checking the pages in a browser ---- */
.listingControls .btnWrapper { gap: 4px; }
.listingControls .btnWrapper .MuiButton-root { min-width: 38px !important; width: 38px; height: 38px; border-radius: 10px !important; color: var(--muted) !important; background: transparent; }
.listingControls .btnWrapper .MuiButton-root svg { color: inherit !important; font-size: 21px; }
.listingControls .btnWrapper .MuiButton-root:hover { background: #f1f5f9; }
.listingControls .btnWrapper .MuiButton-root.act { background: var(--brand) !important; color: #fff !important; }
.wishRemove, .wishRemove svg { color: #475569 !important; }
.wishRemove:hover, .wishRemove:hover svg { color: #dc2626 !important; }

/* phones: let the old and new price wrap instead of being cut off at the card edge */
@media (max-width: 576px) {
  .productItem .info .d-flex { flex-wrap: wrap; gap: 0 8px; }
  .productItem .netPrice { font-size: 15px; }
  .productItem .oldPrice { font-size: 12px; }
}

/* phones: compact rows for the three trust boxes on the product page */
@media (max-width: 768px) {
  .trustStrip { gap: 8px; margin: 14px 0; }
  .trustStrip > div { flex-direction: row; align-items: center; flex-wrap: wrap; gap: 0 10px; padding: 10px 14px; }
  .trustStrip > div span { font-size: 20px; }
  .trustStrip > div small { flex-basis: 100%; padding-left: 32px; margin-top: -2px; }
}

/* ---- page not found ---- */
.notFound { padding: 70px 0 50px; animation: fadeUp 0.6s var(--ease) both; }
.notFound .nfCode { font-size: clamp(80px, 18vw, 150px); font-weight: 800; line-height: 1; letter-spacing: -0.04em; background: linear-gradient(135deg, var(--accent), var(--accent-dark)); -webkit-background-clip: text; background-clip: text; color: transparent; }
.notFound h2 { font-weight: 800; margin: 10px 0 6px; }
.notFound p { color: var(--muted); max-width: 460px; margin: 0 auto 22px; }
.nfSearch { display: flex; max-width: 460px; margin: 0 auto 22px; background: #f1f5f9; border: 1.5px solid transparent; border-radius: 14px; overflow: hidden; transition: all 0.2s; }
.nfSearch:focus-within { background: #fff; border-color: var(--accent); box-shadow: 0 0 0 4px rgba(245, 158, 11, 0.18); }
.nfSearch input { flex: 1; border: none; background: transparent; padding: 13px 16px; outline: none; }
.nfSearch button { background: var(--accent) !important; color: #111 !important; border-radius: 0 !important; min-width: 56px; }
'''

SUBSCRIBER_MODEL = r'''const mongoose = require('mongoose');

// People who signed up with the newsletter box in the website footer.
const subscriberSchema = mongoose.Schema({
    email: { type: String, required: true, unique: true, lowercase: true, trim: true, maxlength: 254 },
    dateCreated: { type: Date, default: Date.now },
});

exports.Subscriber = mongoose.model('Subscriber', subscriberSchema);
'''

NEWSLETTER_ROUTE = r'''const express = require('express');
const rateLimit = require('express-rate-limit');
const { Subscriber } = require('../models/subscriber');

const router = express.Router();

const limiter = rateLimit({
    windowMs: 60 * 60 * 1000,
    max: 20,
    standardHeaders: true,
    legacyHeaders: false,
    message: { success: false, msg: 'Too many attempts. Please try again later.' },
});
const EMAIL = /^[^\s@]+@[^\s@]+\.[^\s@]{2,}$/;
const THANKS = 'Thanks for subscribing!';
const ALREADY = 'You are already subscribed. Thank you!';

// POST /api/newsletter   { email, website }   ("website" is a hidden field that only bots fill in)
router.post('/', limiter, async (req, res) => {
    try {
        const { email, website } = req.body || {};
        if (website) return res.status(200).json({ success: true, msg: THANKS });

        const clean = typeof email === 'string' ? email.trim().toLowerCase() : '';
        if (clean.length > 254 || !EMAIL.test(clean)) {
            return res.status(400).json({ success: false, msg: 'Please enter a valid email address.' });
        }

        const existing = await Subscriber.findOne({ email: clean });
        if (!existing) await Subscriber.create({ email: clean });
        return res.status(200).json({ success: true, msg: existing ? ALREADY : THANKS });
    } catch (err) {
        if (err && err.code === 11000) return res.status(200).json({ success: true, msg: ALREADY });
        console.error(err);
        return res.status(500).json({ success: false, msg: 'Something went wrong. Please try again.' });
    }
});

module.exports = router;
'''

SUBSCRIBERS_CLI = r'''// Lists everyone who subscribed to the newsletter:  npm run subscribers   (add  -- --csv  for a plain list)
require('dotenv/config');
const mongoose = require('mongoose');
const { Subscriber } = require('../models/subscriber');

(async () => {
    await mongoose.connect(process.env.CONNECTION_STRING);
    const people = await Subscriber.find().sort({ dateCreated: 1 });
    if (process.argv.includes('--csv')) {
        console.log('email,date');
        people.forEach((p) => console.log(`${p.email},${p.dateCreated.toISOString().slice(0, 10)}`));
    } else {
        console.log(`${people.length} subscriber(s)`);
        people.forEach((p) => console.log(`- ${p.email}  (${p.dateCreated.toISOString().slice(0, 10)})`));
    }
    await mongoose.disconnect();
})().catch((e) => { console.error(e); process.exit(1); });
'''

def read(p):
    s = open(p, newline="").read()
    return s, "\r\n" in s, s.replace("\r\n", "\n")

def write(p, t, crlf=False):
    open(p, "w", newline="").write(t.replace("\n", "\r\n") if crlf else t)

def put(path, text, label, keep_existing=False):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    if os.path.exists(path):
        if keep_existing:
            print("  kept your version:", label); return
        if read(path)[2].strip() == text.strip():
            print("  unchanged:", label); return
        if not os.path.exists(path + ".bak"):
            shutil.copy(path, path + ".bak")
    write(path, text)
    print("  wrote:", label)

# ------------------------------------------------------------------ server: newsletter sign-ups
print("Server")
put(os.path.join(SERVER, "models", "subscriber.js"), SUBSCRIBER_MODEL, "models/subscriber.js")
put(os.path.join(SERVER, "routes", "newsletter.js"), NEWSLETTER_ROUTE, "routes/newsletter.js")
put(os.path.join(SERVER, "scripts", "subscribers.js"), SUBSCRIBERS_CLI, "scripts/subscribers.js")

p = os.path.join(SERVER, "index.js")
s, crlf, t = read(p)
if "newsletterRoutes" in t:
    print("  unchanged: index.js")
else:
    a1 = "const searchRoutes = require('./routes/search.js');\n"
    a2 = "app.use('/api/search', searchRoutes);\n"
    if a1 in t and a2 in t:
        t = t.replace(a1, a1 + "const newsletterRoutes = require('./routes/newsletter.js');\n", 1)
        t = t.replace(a2, a2 + "app.use('/api/newsletter', newsletterRoutes);\n", 1)
        write(p, t, crlf); print("  updated: index.js (newsletter route added)")
    else:
        print("  WARNING: server/index.js is different from expected. Add these two lines yourself:\n"
              "    const newsletterRoutes = require('./routes/newsletter.js');   (with the other requires)\n"
              "    app.use('/api/newsletter', newsletterRoutes);                 (with the other app.use lines)")

p = os.path.join(SERVER, "package.json")
pkg = json.load(open(p))
if "subscribers" not in pkg.get("scripts", {}):
    pkg.setdefault("scripts", {})["subscribers"] = "node scripts/subscribers.js"
    open(p, "w").write(json.dumps(pkg, indent=2) + "\n"); print("  updated: package.json (npm run subscribers)")

# ------------------------------------------------------------------ storefront
print("Storefront")
put(os.path.join(SRC, "siteConfig.js"), SITE_CONFIG, "siteConfig.js", keep_existing=True)
put(os.path.join(SRC, "Components", "Footer", "index.js"), FOOTER, "Components/Footer/index.js")
put(os.path.join(SRC, "Pages", "NotFound", "index.js"), NOT_FOUND, "Pages/NotFound/index.js")
put(os.path.join(SRC, "Components", "PageTitle", "index.js"), PAGE_TITLE, "Components/PageTitle/index.js")
put(os.path.join(SRC, "theme-footer.css"), FOOTER_CSS, "theme-footer.css")

idx = os.path.join(SRC, "index.js")
s, crlf, t = read(idx)
if "theme-footer.css" not in t:
    for name in ("theme-home.css", "theme-search.css", "theme-listing.css", "theme-pages.css", "theme.css"):
        m = re.search(r"import ['\"]\./" + re.escape(name) + r"['\"];\n", t)
        if m:
            t = t[:m.end()] + "import './theme-footer.css';\n" + t[m.end():]
            break
    else:
        t = t.replace("import App from './App';", "import App from './App';\nimport './theme-footer.css';", 1)
    write(idx, t, crlf); print("  updated: index.js")

# App.js: the 404 route and the tab-title component
p = os.path.join(SRC, "App.js")
s, crlf, t = read(p)
orig = t
if "Pages/NotFound" not in t:
    anchor = 'import ChangePassword from "./Pages/ChangePassword";\n'
    if anchor not in t:
        sys.exit("App.js: could not find the ChangePassword import")
    t = t.replace(anchor, anchor + 'import NotFound from "./Pages/NotFound";\nimport PageTitle from "./Components/PageTitle";\n', 1)
if "<NotFound />" not in t:
    m = re.search(r'(\n\s*)(<Route exact=\{true\} path="/changePassword" element=\{<ChangePassword />\} />)', t)
    if not m:
        sys.exit("App.js: could not find the last route")
    t = t[:m.end()] + m.group(1) + '<Route path="*" element={<NotFound />} />' + t[m.end():]
if "<PageTitle />" not in t:
    m = re.search(r"\n(\s*)<Routes>", t)
    if not m:
        sys.exit("App.js: could not find <Routes>")
    t = t[:m.start()] + "\n" + m.group(1) + "<PageTitle />" + t[m.start():]
if t != orig:
    write(p, t, crlf); print("  updated: App.js (404 page and tab titles)")
else:
    print("  unchanged: App.js")


# the country list must never be undefined (an unexpected reply from the outside service used to blank the whole site)
p = os.path.join(SRC, "App.js")
s, crlf, t = read(p)
old_line = "setCountryList(res.data.data);"
if old_line in t:
    t = t.replace(old_line, "setCountryList(Array.isArray(res.data && res.data.data) ? res.data.data : []);", 1)
    write(p, t, crlf); print("  updated: App.js (country list can no longer crash the site)")
else:
    print("  unchanged: App.js (country list already safe)")


# product cards: show the whole name (it is limited to two lines by the stylesheet) instead of cutting it at 20 characters
p = os.path.join(SRC, "Components", "ProductItem", "index.js")
s, crlf, t = read(p)
old_name = '<h4>{props?.item?.name?.substr(0, 20) + "..."}</h4>'
if old_name in t:
    write(p, t.replace(old_name, "<h4>{props?.item?.name}</h4>", 1), crlf); print("  updated: ProductItem (full product names)")
else:
    print("  unchanged: ProductItem (names already in full)")

# home page: no empty quarter-width gap when there are no side banners
p = os.path.join(SRC, "Pages", "Home", "index.js")
s, crlf, t = read(p)
orig = t
t = t.replace('<div className="col-md-3">\n              <div className="sticky">',
              '<div className={homeSideBanners?.length ? "col-md-3" : "d-none"}>\n              <div className="sticky">', 1)
t = t.replace('<div className="col-md-9 productRow">',
              '<div className={`${homeSideBanners?.length ? "col-md-9" : "col-md-12"} productRow`}>', 1)
if t != orig:
    write(p, t, crlf); print("  updated: Pages/Home/index.js (full width without side banners)")
else:
    print("  unchanged: Pages/Home/index.js (layout)")

# product and category pages name their own tab
p = os.path.join(SRC, "Pages", "ProductDetails", "index.js")
s, crlf, t = read(p)
if "siteConfig" not in t:
    anchor = "  }, [productData?.id]);\n"
    if anchor in t:
        t = 'import { SITE } from "../../siteConfig";\n' + t.replace(anchor, anchor + """
  // Name the browser tab after the product.
  useEffect(() => {
    if (productData?.name) document.title = `${productData.name} | ${SITE.name}`;
  }, [productData?.name]);
""", 1)
        write(p, t, crlf); print("  updated: Pages/ProductDetails/index.js (tab title)")
    else:
        print("  note: ProductDetails tab title not added (run improve_home_recent.py first, then this script again)")
else:
    print("  unchanged: Pages/ProductDetails/index.js")

p = os.path.join(SRC, "Pages", "Listing", "index.js")
s, crlf, t = read(p)
if "siteConfig" not in t:
    anchor = '  const kind = pathname.includes("/subCat/") ? "subCatId" : "catId";\n'
    if anchor in t:
        t = 'import { SITE } from "../../siteConfig";\n' + t.replace(anchor, anchor + """
  // Name the browser tab after the category.
  useEffect(() => {
    const first = data.products[0];
    const name = first ? (kind === "subCatId" ? first.subCatName : first.catName) : "";
    document.title = `${name || "Products"} | ${SITE.name}`;
  }, [data.products, kind]);
""", 1)
        write(p, t, crlf); print("  updated: Pages/Listing/index.js (tab title)")
    else:
        print("  note: Listing tab title not added (run improve_listing_orders.py first, then this script again)")
else:
    print("  unchanged: Pages/Listing/index.js")
print("\nDone.")
