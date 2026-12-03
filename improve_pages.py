#!/usr/bin/env python3
"""Improves the storefront product page, cart and checkout. Safe to run twice.
Usage (from the project folder):  python3 improve_pages.py"""
import os, re, sys
ROOT = os.getcwd()
SRC = os.path.join(ROOT, "client", "src")
if not os.path.isdir(SRC):
    sys.exit("Run this from the project folder (the one containing client, admin and server).")

def read(p):
    s = open(p, newline="").read()
    return s, "\r\n" in s, s.replace("\r\n", "\n")
def write(p, t, crlf):
    open(p, "w", newline="").write(t.replace("\n", "\r\n") if crlf else t)
def edit(rel, fn, label):
    p = os.path.join(SRC, rel)
    if not os.path.exists(p):
        print("  MISSING:", rel); return
    s, crlf, t = read(p)
    t2 = fn(t)
    if t2 != t:
        write(p, t2, crlf); print("  updated:", rel, "-", label)
    else:
        print("  unchanged:", rel, "-", label)

# ---------------------------------------------------------------- helpers
MONEY = '''// Indian-rupee formatting used across the storefront, e.g. 79900 -> "₹79,900".
export const inr = (value) => "₹" + Number(value || 0).toLocaleString("en-IN");

// Estimated delivery window, e.g. "Tue, 3 Dec - Fri, 6 Dec" (3 to 6 days from today).
export const deliveryRange = (fromDays = 3, toDays = 6) => {
  const fmt = (offset) => {
    const d = new Date();
    d.setDate(d.getDate() + offset);
    return d.toLocaleDateString("en-IN", { weekday: "short", day: "numeric", month: "short" });
  };
  return `${fmt(fromDays)} - ${fmt(toDays)}`;
};
'''
os.makedirs(os.path.join(SRC, "utils"), exist_ok=True)
open(os.path.join(SRC, "utils", "money.js"), "w").write(MONEY)
print("wrote: client/src/utils/money.js")

def add_import(t, names, rel):
    line = f'import {{ {names} }} from "{rel}";\n'
    return t if "utils/money" in t else line + t

# ---------------------------------------------------------------- product card
def card(t):
    t = add_import(t, "inr", "../../utils/money")
    t = re.sub(r"Rs \{props\?\.item\?\.oldPrice\}", "{inr(props?.item?.oldPrice)}", t)
    t = re.sub(r"Rs \{props\?\.item\?\.price\}", "{inr(props?.item?.price)}", t)
    return t
edit("Components/ProductItem/index.js", card, "prices in rupees")

# ---------------------------------------------------------------- product page
def details(t):
    t = add_import(t, "inr, deliveryRange", "../../utils/money")
    old_price = re.search(r'<div className="d-flex info mb-3">\s*<span className="oldPrice">Rs: \{productData\?\.oldPrice\}</span>\s*<span className="netPrice text-danger ml-2">\s*Rs: \{productData\?\.price\}\s*</span>\s*</div>', t)
    if old_price:
        t = t[:old_price.start()] + '''<div className="d-flex info mb-1 align-items-center flex-wrap">
                  <span className="netPrice text-danger">{inr(productData?.price)}</span>
                  {productData?.oldPrice > productData?.price && (
                    <>
                      <span className="oldPrice ml-3">{inr(productData?.oldPrice)}</span>
                      <span className="saveBadge ml-2">
                        {Math.round(((productData?.oldPrice - productData?.price) / productData?.oldPrice) * 100)}% off
                      </span>
                    </>
                  )}
                </div>
                {productData?.oldPrice > productData?.price && (
                  <p className="youSave">You save {inr(productData?.oldPrice - productData?.price)}</p>
                )}''' + t[old_price.end():]
    # IN STOCK badge plus a low-stock note, wrapped in a fragment (a ternary branch needs one parent).
    t = re.sub(r'\{productData\?\.countInStock >= 1 \? \(\s*.*?\s*\) : \(', """{productData?.countInStock >= 1 ? (
                  <>
                    <span className="badge badge-success">IN STOCK</span>
                    {productData?.countInStock <= 10 && (
                      <span className="lowStock">Only {productData?.countInStock} left - order soon</span>
                    )}
                  </>
                ) : (""", t, count=1, flags=re.S)
    t = t.replace('<p className="mt-3">Rs: {productData?.description}</p>', '''<p className="mt-3">{productData?.description}</p>

                <div className="trustStrip">
                  <div><span>🚚</span><b>Free delivery</b><small>Estimated {deliveryRange()}</small></div>
                  <div><span>↩️</span><b>7-day returns</b><small>Easy, no-fuss returns</small></div>
                  <div><span>🔒</span><b>Secure payment</b><small>Processed by Razorpay</small></div>
                </div>''', 1)
    return t
edit("Pages/ProductDetails/index.js", details, "price, savings, stock note, trust strip, description fix")

# ---------------------------------------------------------------- cart
def cart(t):
    t = add_import(t, "inr", "../../utils/money")
    t = t.replace("Rs {item?.price}", "{inr(item?.price)}").replace("Rs. {item?.subTotal}", "{inr(item?.subTotal)}")
    t = re.sub(r'\s*<div className="d-flex align-items-center mb-3">\s*<span>Estimate for</span>\s*<span className="ml-auto"><b>United Kingdom</b></span>\s*</div>\n?', "\n", t)
    if "cartTrust" not in t:
        t = re.sub(r'(<Link to="/checkout">.*?</Link>)', r'''\1
                                        <ul className="cartTrust">
                                            <li>🔒 Secure checkout</li>
                                            <li>🚚 Free delivery on every order</li>
                                            <li>↩️ 7-day easy returns</li>
                                        </ul>''', t, count=1, flags=re.S)
    return t
edit("Pages/Cart/index.js", cart, "rupees, removed 'United Kingdom' row, trust list")

# ---------------------------------------------------------------- checkout
def checkout(t):
    if "checkoutSteps" not in t:
        t = t.replace('<form className="checkoutForm"', '''<ol className="checkoutSteps">
          <li className="done">Cart</li>
          <li className="active">Delivery details</li>
          <li>Payment</li>
        </ol>
        <form className="checkoutForm"''', 1)
    if "secureNote" not in t:
        t = re.sub(r'(\{isPaying \? "Processing\.\.\." : "Checkout"\}\s*</Button>)', r'''\1
                <p className="secureNote">
                  🔒 Payments are processed securely by Razorpay. Your card details never touch our servers.
                </p>''', t, count=1)
    return t
edit("Pages/Checkout/index.js", checkout, "step indicator, secure-payment note")

# ---------------------------------------------------------------- styles
CSS = '''/* Product page, cart and checkout polish. Loaded after theme.css. Delete this file and its import to undo. */

/* ---- product page ---- */
.productDetails .info .netPrice { font-size: 30px; font-weight: 800; color: var(--brand) !important; }
.productDetails .info .oldPrice { font-size: 17px; color: var(--muted); text-decoration: line-through; }
.productDetails .saveBadge { background: #dcfce7; color: #166534; font-weight: 700; font-size: 13px; padding: 4px 10px; border-radius: 999px; }
.productDetails .youSave { color: #166534; font-weight: 600; margin: 2px 0 12px; }
.productDetails .lowStock { color: #b45309; font-weight: 600; font-size: 13px; margin-left: 10px; }
.productDetails .badge-success { background: #dcfce7; color: #166534; border-radius: 999px; padding: 6px 12px; font-weight: 700; }
.productDetails .badge-danger { background: #fee2e2; color: #991b1b; border-radius: 999px; padding: 6px 12px; font-weight: 700; }
.productDetails .btnActions .btn-blue { transition: transform 0.25s var(--ease), box-shadow 0.25s; }
.trustStrip { display: grid; grid-template-columns: repeat(3, 1fr); gap: 12px; margin: 18px 0; }
.trustStrip > div { background: #fff; border: 1px solid var(--border); border-radius: 14px; padding: 12px 14px; display: flex; flex-direction: column; gap: 2px; font-size: 13px; transition: transform 0.3s var(--ease), box-shadow 0.3s; }
.trustStrip > div:hover { transform: translateY(-3px); box-shadow: var(--shadow-sm); }
.trustStrip span { font-size: 22px; line-height: 1.2; }
.trustStrip small { color: var(--muted); }
@media (max-width: 768px) { .trustStrip { grid-template-columns: 1fr; } }
.detailsPageTabs { border-radius: 18px !important; border: 1px solid var(--border) !important; box-shadow: var(--shadow-sm); }
.reviewBox { border-radius: 12px; transition: background 0.2s; }
.reviewBox:hover { background: #fffbeb; }

/* ---- cart ---- */
.cartPage .table { background: #fff; border-radius: 16px; overflow: hidden; box-shadow: var(--shadow-sm); }
.cartPage .table thead th { background: #f8fafc; border-bottom: 1px solid var(--border); font-size: 12px; text-transform: uppercase; letter-spacing: 0.05em; color: var(--muted); }
.cartPage .table tbody tr { transition: background 0.2s; }
.cartPage .table tbody tr:hover { background: #fffbeb; }
.cartPage .remove { cursor: pointer; transition: transform 0.2s, color 0.2s; }
.cartPage .remove:hover { color: #dc2626; transform: scale(1.2); }
.cartDetails { border-radius: 18px !important; border: 1px solid var(--border) !important; box-shadow: var(--shadow-sm); position: sticky; top: 100px; }
.cartDetails h4 { font-weight: 800; font-size: 15px; letter-spacing: 0.06em; }
.cartTrust { list-style: none; padding: 0; margin: 16px 0 0; display: grid; gap: 8px; font-size: 13px; color: var(--muted); }
.cartPage .empty { padding: 60px 0; animation: fadeUp 0.6s var(--ease) both; }

/* ---- checkout ---- */
.checkoutSteps { display: flex; gap: 8px; list-style: none; padding: 0; margin: 0 0 28px; counter-reset: step; }
.checkoutSteps li { flex: 1; text-align: center; font-weight: 600; font-size: 13px; color: var(--muted); position: relative; padding-top: 36px; }
.checkoutSteps li::before { counter-increment: step; content: counter(step); position: absolute; top: 0; left: 50%; transform: translateX(-50%); width: 26px; height: 26px; border-radius: 50%; background: #e2e8f0; color: var(--muted); display: flex; align-items: center; justify-content: center; font-weight: 700; z-index: 1; }
.checkoutSteps li::after { content: ""; position: absolute; top: 12px; left: calc(50% + 20px); right: calc(-50% + 20px); height: 2px; background: #e2e8f0; }
.checkoutSteps li:last-child::after { display: none; }
.checkoutSteps li.done::before { content: "✓"; background: #16a34a; color: #fff; }
.checkoutSteps li.done::after { background: #16a34a; }
.checkoutSteps li.active { color: var(--text); }
.checkoutSteps li.active::before { background: var(--accent); color: #111827; box-shadow: 0 0 0 5px rgba(245, 158, 11, 0.2); }
.checkoutForm .form-control { border-radius: 12px; border: 1.5px solid var(--border); transition: border-color 0.2s, box-shadow 0.2s; }
.checkoutForm .form-control:focus { border-color: var(--accent); box-shadow: 0 0 0 4px rgba(245, 158, 11, 0.18); }
.orderInfo { border-radius: 18px !important; border: 1px solid var(--border) !important; box-shadow: var(--shadow-sm); }
.secureNote { margin: 14px 0 0; font-size: 13px; color: var(--muted); }
'''
open(os.path.join(SRC, "theme-pages.css"), "w").write(CSS)
print("wrote: client/src/theme-pages.css")

p = os.path.join(SRC, "index.js")
s, crlf, t = read(p)
if "theme-pages.css" not in t:
    if "theme.css" in t:
        t = re.sub(r"(import ['\"]\./theme\.css['\"];\n)", r"\1import './theme-pages.css';\n", t, count=1)
    else:
        print("  NOTE: theme.css is not imported yet; run step 3 of the theme setup first, then run this again.")
        t = t.replace("import App from './App';", "import App from './App';\nimport './theme.css';\nimport './theme-pages.css';", 1)
    write(p, t, crlf); print("  updated: client/src/index.js - imports theme-pages.css")
else:
    print("  unchanged: client/src/index.js")
print("\nDone.")
