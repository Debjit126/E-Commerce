#!/usr/bin/env python3
"""Information and policy pages: About, Contact, Shipping, Returns & Refunds, Privacy and Terms.
They are linked from the footer, get their own browser-tab titles, and use the shop details in client/src/siteConfig.js.
Razorpay asks for these pages (plus real contact details) before it will switch your account to live payments.
Usage (from the project folder):  python3 add_info_pages.py        Run improve_storefront_polish.py first. Safe to run twice."""
import datetime, os, re, sys

ROOT = os.getcwd()
SRC = os.path.join(ROOT, "client", "src")
for need in (os.path.join(SRC, "App.js"), os.path.join(SRC, "siteConfig.js"), os.path.join(SRC, "Components", "Footer", "index.js")):
    if not os.path.exists(need):
        sys.exit("Run improve_storefront_polish.py first (it creates the footer and siteConfig.js), from the project folder.")

CONTENT = r'''import { SITE } from "../../siteConfig";

// Plain-language starting texts. Read them, change anything that does not match how your shop really works,
// and have them checked by a legal professional before you rely on them.
export const LAST_UPDATED = "__DATE__";

// Optional: add a  policy: { ... }  block to siteConfig.js to change these without touching this file.
const P = {
  returnDays: 7,
  deliveryTime: "3 to 6 days",
  shippingFee: "free", // "free", or text such as "Rs. 49 per order"
  shipsTo: "India",
  refundTime: "5 to 7 working days",
  jurisdiction: "India",
  ...(SITE.policy || {}),
};

const name = SITE.name;
const delivery = P.shippingFee === "free" ? "Delivery is free on every order." : `Delivery charge: ${P.shippingFee}.`;

export const PAGES = {
  about: {
    title: "About Us",
    intro: `${name} is an online store built around quality products, fair prices and a smooth shopping experience.`,
    sections: [
      { heading: "What we do", body: [
        `${SITE.tagline || "We bring you a wide range of products at fair prices."} You can browse our categories, compare products, save favourites to your wishlist and check out securely online.`,
      ] },
      { heading: "Why shop with us", body: [[
        "Clear prices, with the discount shown on every product.",
        `${P.shippingFee === "free" ? "Free delivery on every order" : "Fast delivery"}, with an estimated delivery date on each product page.`,
        `Easy returns within ${P.returnDays} days of delivery.`,
        "Secure online payments through Razorpay.",
        "Order tracking from your My Orders page.",
      ]] },
    ],
    contact: true,
  },

  contact: {
    title: "Contact Us",
    intro: "We are happy to help with your orders, payments, returns or anything else.",
    sections: [
      { heading: "Before you write", body: [[
        "Have your order number ready. You can find it on the My Orders page.",
        "For a payment problem, include the payment ID shown in your order details.",
      ]] },
    ],
    contact: true,
  },

  "shipping-policy": {
    title: "Shipping Policy",
    intro: "This page explains where and how we deliver your orders.",
    sections: [
      { heading: "Where we deliver", body: [`We currently deliver to addresses in ${P.shipsTo}. Please enter your full address and PIN code carefully at checkout so your order reaches you without delay.`] },
      { heading: "Delivery charges", body: [delivery] },
      { heading: "Delivery time", body: [
        `Orders are usually delivered within ${P.deliveryTime} after they are confirmed. The estimated delivery window is shown on each product page.`,
        "Delivery can take longer because of weather, public holidays, courier delays or events outside our control. We will do our best to keep you informed.",
      ] },
      { heading: "Tracking your order", body: ["Sign in and open My Orders to see where your order is: Order placed, Confirmed, Shipped or Delivered."] },
      { heading: "Delivery problems", body: [
        "If nobody is available to receive the parcel, the courier may try again or contact you. If the address is wrong or incomplete, we may need to contact you to correct it.",
        "If your order arrives damaged or is not what you ordered, please contact us as soon as possible (see Returns & Refunds).",
      ] },
    ],
    contact: true,
  },

  "refund-policy": {
    title: "Returns, Cancellation & Refunds",
    intro: "We want you to be happy with what you buy. This page explains how to cancel an order, return a product and get your money back.",
    sections: [
      { heading: "Cancelling an order", body: [
        "You can cancel an order before it is shipped. Please contact us as soon as possible with your order number. If the order has already shipped, you can refuse the delivery or return it once it arrives.",
      ] },
      { heading: "Returning a product", body: [
        `You can return most products within ${P.returnDays} days of delivery if:`,
        [
          "the product is unused and in its original condition and packaging, with all accessories and invoice;",
          "the product is not damaged by use, misuse or accident after delivery.",
        ],
        "Some products cannot be returned for hygiene or safety reasons, for example opened personal-care and beauty items. This will be mentioned on the product page where it applies.",
      ] },
      { heading: "Damaged, defective or wrong items", body: [
        "If your product arrives damaged, does not work, or is not what you ordered, contact us as soon as possible and within the return window, with your order number and clear photos where possible. We will arrange a replacement or a refund.",
      ] },
      { heading: "How refunds work", body: [
        `After we receive and check a returned product, your refund is sent to the original payment method. It usually reaches you within ${P.refundTime}, depending on your bank or card issuer.`,
        "If money was taken from your account but your order was not placed, the amount is normally returned automatically by the payment provider. If you do not receive it, contact us with the payment ID.",
      ] },
    ],
    contact: true,
  },

  "privacy-policy": {
    title: "Privacy Policy",
    intro: `This policy explains what information ${name} collects, why we collect it and how it is used.`,
    sections: [
      { heading: "Information we collect", body: [[
        "Account details: your name, email address, phone number and password (stored in a protected, scrambled form), or your basic Google profile if you sign in with Google.",
        "Order details: delivery name, phone number, address and PIN code, the items you bought, and your payment reference.",
        "Shopping activity: your cart, wishlist, recently viewed products and recent searches.",
        "Newsletter: your email address, if you subscribe.",
      ]] },
      { heading: "How we use it", body: [[
        "To create your account, process and deliver your orders and keep you updated about them.",
        "To handle payments, returns, refunds and customer support.",
        "To send our newsletter, only if you subscribed. You can ask us to remove you at any time.",
        "To keep the website secure and working properly.",
      ]] },
      { heading: "Payments", body: ["Payments are processed by Razorpay. Your card, UPI or bank details are entered on Razorpay's secure payment screen. We never see or store them."] },
      { heading: "Who we share information with", body: [
        "We share only what is needed with the services that help us run the shop: the payment provider (Razorpay), delivery partners, our website and database hosting providers, our image hosting provider, and Google (Firebase) if you choose to sign in with Google.",
        "We do not sell your personal information.",
      ] },
      { heading: "Cookies and local storage", body: ["Your browser stores a few items so the site works: your login, your chosen location, your recently viewed products and recent searches. You can clear these at any time in your browser settings."] },
      { heading: "Your choices", body: ["You can ask us to show, correct or delete the personal information we hold about you, or to remove you from our newsletter, by contacting us using the details below."] },
      { heading: "Children", body: ["Our shop is meant for adults. We do not knowingly collect information from children."] },
      { heading: "Changes to this policy", body: ["We may update this policy from time to time. The date at the top shows when it was last changed."] },
    ],
    contact: true,
  },

  terms: {
    title: "Terms & Conditions",
    intro: `By using ${name} and placing an order, you agree to these terms. Please read them carefully.`,
    sections: [
      { heading: "Using our website", body: ["You agree to use the website lawfully and not to misuse it, interfere with it, or try to access areas you are not allowed to."] },
      { heading: "Your account", body: ["You are responsible for keeping your login details safe and for activity on your account. Please give accurate information and tell us if you think your account has been misused."] },
      { heading: "Products and prices", body: [
        "We try to describe and price products accurately. Prices are in Indian rupees (INR). Product pictures are for illustration and may differ slightly from the item.",
        "If we find a pricing or listing error, we may cancel the affected order and refund you in full.",
      ] },
      { heading: "Orders and payment", body: [
        "Placing an order is an offer to buy. An order is confirmed once payment is successful and we have accepted it. We may decline or cancel an order, for example if an item is out of stock or the details look incorrect, and refund any payment made.",
        "Payments are handled securely by Razorpay.",
      ] },
      { heading: "Delivery, returns and refunds", body: ["Delivery, returns, cancellation and refunds are explained in our Shipping Policy and Returns, Cancellation & Refunds pages, which form part of these terms."] },
      { heading: "Our content", body: [`The ${name} name, logo, text, images and design belong to us or our licensors. You may not copy or reuse them without permission.`] },
      { heading: "Limits on our responsibility", body: ["We do our best to keep the website available and accurate, but we cannot promise it will always be error-free or uninterrupted. To the extent the law allows, we are not responsible for indirect or consequential losses arising from your use of the website."] },
      { heading: "Changes", body: ["We may update these terms from time to time. Using the website after a change means you accept the updated terms."] },
      { heading: "Governing law", body: [`These terms are governed by the laws of ${P.jurisdiction}.`] },
    ],
    contact: true,
  },
};

export const FOOTER_LINKS = [
  ["about", "About us"],
  ["contact", "Contact us"],
  ["shipping-policy", "Shipping"],
  ["refund-policy", "Returns & refunds"],
  ["privacy-policy", "Privacy"],
  ["terms", "Terms"],
];
'''

INFO_PAGE = r'''import { useContext, useEffect } from "react";
import { Link } from "react-router-dom";
import { IoMailOutline, IoCallOutline, IoLocationOutline } from "react-icons/io5";

import { MyContext } from "../../App";
import { SITE } from "../../siteConfig";
import { PAGES, LAST_UPDATED } from "./content";

// One component shows all the information pages; the text itself lives in ./content.js.
const InfoPage = ({ page }) => {
  const context = useContext(MyContext);
  const content = PAGES[page];

  useEffect(() => {
    window.scrollTo(0, 0);
    if (context.setEnableFilterTab) context.setEnableFilterTab(false);
    if (content) document.title = `${content.title} | ${SITE.name}`;
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [page]);

  if (!content) return null;
  const hasContact = SITE.supportEmail || SITE.supportPhone || SITE.address;

  return (
    <section className="section infoPage">
      <div className="container">
        <nav className="infoCrumbs"><Link to="/">Home</Link> / <span>{content.title}</span></nav>
        <h1>{content.title}</h1>
        {page !== "about" && page !== "contact" && <p className="infoUpdated">Last updated: {LAST_UPDATED}</p>}
        {content.intro && <p className="infoIntro">{content.intro}</p>}

        {content.sections.map((section) => (
          <div className="infoSection" key={section.heading}>
            <h2>{section.heading}</h2>
            {section.body.map((block, i) =>
              Array.isArray(block) ? (
                <ul key={i}>{block.map((item, j) => <li key={j}>{item}</li>)}</ul>
              ) : (
                <p key={i}>{block}</p>
              )
            )}
          </div>
        ))}

        {content.contact && (
          <div className="infoContact">
            <h2>{page === "contact" ? "Get in touch" : "Questions? Contact us"}</h2>
            {hasContact ? (
              <ul>
                {SITE.supportEmail && <li><IoMailOutline /> <a href={`mailto:${SITE.supportEmail}`}>{SITE.supportEmail}</a></li>}
                {SITE.supportPhone && <li><IoCallOutline /> <a href={`tel:${SITE.supportPhone.replace(/\s+/g, "")}`}>{SITE.supportPhone}</a></li>}
                {SITE.address && <li><IoLocationOutline /> <span>{SITE.address}</span></li>}
              </ul>
            ) : (
              <p>Our contact details are being set up. Please check back soon.</p>
            )}
          </div>
        )}
      </div>
    </section>
  );
};

export default InfoPage;
'''

INFO_CSS = r'''/* Information pages (About, Contact, policies) and the footer link row. Delete this file and its import to undo. */
.infoPage { padding: 34px 0 20px; animation: fadeUp 0.5s var(--ease) both; }
.infoPage .container { max-width: 860px; }
.infoCrumbs { font-size: 13px; color: var(--muted); margin-bottom: 14px; }
.infoCrumbs a { color: var(--muted); }
.infoCrumbs a:hover { color: var(--accent-dark); }
.infoPage h1 { font-size: 32px; font-weight: 800; margin: 0 0 4px; }
.infoUpdated { color: var(--muted); font-size: 13px; margin: 0 0 14px; }
.infoIntro { font-size: 17px; color: var(--text); margin: 10px 0 22px; }
.infoSection { background: #fff; border: 1px solid var(--border); border-radius: 16px; padding: 20px 24px; margin-bottom: 14px; box-shadow: var(--shadow-sm); }
.infoSection h2 { font-size: 18px; font-weight: 800; margin: 0 0 8px; }
.infoSection p { color: #334155; line-height: 1.7; margin: 0 0 10px; }
.infoSection ul { padding-left: 20px; margin: 0 0 6px; color: #334155; line-height: 1.7; }
.infoSection li { margin-bottom: 4px; }
.infoContact { background: linear-gradient(135deg, #fffbeb, #fff); border: 1px solid #fde68a; border-radius: 16px; padding: 20px 24px; margin-top: 18px; }
.infoContact h2 { font-size: 18px; font-weight: 800; margin: 0 0 10px; }
.infoContact ul { list-style: none; padding: 0; margin: 0; }
.infoContact li { display: flex; align-items: center; gap: 10px; margin-bottom: 8px; color: #334155; }
.infoContact svg { color: var(--accent-dark); font-size: 20px; flex-shrink: 0; }
.infoContact a { color: var(--text); font-weight: 600; }
.infoContact p { margin: 0; color: var(--muted); }
.footLinks { display: flex; flex-wrap: wrap; gap: 6px 18px; }
.footLinks a { color: var(--muted); font-size: 13px; text-decoration: none; }
.footLinks a:hover { color: var(--accent-dark); }
@media (max-width: 576px) { .infoPage h1 { font-size: 26px; } .infoSection, .infoContact { padding: 16px 18px; } .footLinks { justify-content: center; } }
'''

def read(p):
    s = open(p, newline="").read()
    return s, "\r\n" in s, s.replace("\r\n", "\n")

def write(p, t, crlf=False):
    open(p, "w", newline="").write(t.replace("\n", "\r\n") if crlf else t)

today = datetime.date.today()
stamp = f"{today.day} {today.strftime('%B %Y')}"

print("New files")
p = os.path.join(SRC, "Pages", "Info", "content.js")
os.makedirs(os.path.dirname(p), exist_ok=True)
if os.path.exists(p):
    # keep the date and any wording you edited; only refresh when the file is untouched
    existing = read(p)[2]
    print("  kept your version: Pages/Info/content.js")
else:
    write(p, CONTENT.replace("__DATE__", stamp)); print("  wrote: Pages/Info/content.js (dated " + stamp + ")")
write(os.path.join(SRC, "Pages", "Info", "index.js"), INFO_PAGE); print("  wrote: Pages/Info/index.js")
write(os.path.join(SRC, "theme-info.css"), INFO_CSS); print("  wrote: theme-info.css")

idx = os.path.join(SRC, "index.js")
s, crlf, t = read(idx)
if "theme-info.css" not in t:
    for name in ("theme-footer.css", "theme-home.css", "theme-search.css", "theme-listing.css", "theme-pages.css", "theme.css"):
        m = re.search(r"import ['\"]\./" + re.escape(name) + r"['\"];\n", t)
        if m:
            t = t[:m.end()] + "import './theme-info.css';\n" + t[m.end():]
            break
    else:
        t = t.replace("import App from './App';", "import App from './App';\nimport './theme-info.css';", 1)
    write(idx, t, crlf); print("  updated: index.js")

print("Wiring")
# routes
p = os.path.join(SRC, "App.js")
s, crlf, t = read(p)
orig = t
if "Pages/Info" not in t:
    anchor = 'import NotFound from "./Pages/NotFound";\n'
    if anchor not in t:
        sys.exit("App.js: could not find the NotFound import (run improve_storefront_polish.py first)")
    t = t.replace(anchor, anchor + 'import InfoPage from "./Pages/Info";\n', 1)
if '<InfoPage page="about"' not in t:
    routes = "".join(f'<Route path="/{slug}" element={{<InfoPage page="{slug}" />}} />\n          ' for slug in ("about", "contact", "shipping-policy", "refund-policy", "privacy-policy", "terms"))
    m = re.search(r'<Route path="\*" element=\{<NotFound />\} />', t)
    if not m:
        sys.exit("App.js: could not find the 404 route (run improve_storefront_polish.py first)")
    t = t[:m.start()] + routes + t[m.start():]
if t != orig:
    write(p, t, crlf); print("  updated: App.js (six page routes)")
else:
    print("  unchanged: App.js")

# footer links
p = os.path.join(SRC, "Components", "Footer", "index.js")
s, crlf, t = read(p)
orig = t
if "FOOTER_LINKS" not in t:
    imp = 'import { SITE } from "../../siteConfig";\n'
    old = "<span>Payments secured by Razorpay</span>"
    if imp in t and old in t:
        t = t.replace(imp, imp + 'import { FOOTER_LINKS } from "../../Pages/Info/content";\n', 1)
        t = t.replace(old, """<nav className="footLinks" aria-label="Shop information">
            {FOOTER_LINKS.map(([slug, label]) => (
              <Link key={slug} to={`/${slug}`}>{label}</Link>
            ))}
          </nav>""", 1)
    else:
        print("  WARNING: the footer is different from expected; add links to /about, /contact, /shipping-policy, /refund-policy, /privacy-policy and /terms yourself")
if t != orig:
    write(p, t, crlf); print("  updated: Footer (links to the new pages)")
else:
    print("  unchanged: Footer")

# tab titles
p = os.path.join(SRC, "Components", "PageTitle", "index.js")
s, crlf, t = read(p)
if '"/privacy-policy"' not in t:
    anchor = '  "/changePassword": "Reset Password",\n'
    if anchor in t:
        t = t.replace(anchor, anchor + '''  "/about": "About Us",
  "/contact": "Contact Us",
  "/shipping-policy": "Shipping Policy",
  "/refund-policy": "Returns, Cancellation & Refunds",
  "/privacy-policy": "Privacy Policy",
  "/terms": "Terms & Conditions",
''', 1)
        write(p, t, crlf); print("  updated: PageTitle")
    else:
        print("  note: PageTitle not updated (the pages set their own title anyway)")
else:
    print("  unchanged: PageTitle")

cfg = read(os.path.join(SRC, "siteConfig.js"))[2]
missing = [k for k in ("supportEmail", "supportPhone", "address") if re.search(k + r':\s*""', cfg)]
print("\nDone.")
if missing:
    print("\nIMPORTANT: fill in " + ", ".join(missing) + " in client/src/siteConfig.js.")
    print("The Contact page and every policy page show these details, and Razorpay needs them before it will approve live payments.")
print("Please read the texts in client/src/Pages/Info/content.js and change anything that does not match how your shop works.")
print("They are general starting points, not legal advice: have a legal professional check them before you rely on them.")
