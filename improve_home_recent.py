#!/usr/bin/env python3
"""Home page sections and a "Recently viewed" strip.
  * Home: New Arrivals, Top Deals and Top Rated rows (replacing the old "NEW PRODUCTS" block), with loading
    placeholders, and the stale "offers until the end of March" text fixed
  * Recently viewed: remembered in each visitor's own browser, shown on the home page and the product page
Usage (from the project folder):  python3 improve_home_recent.py
Run improve_listing_orders.py first (it adds the server endpoint these rows use). Safe to run twice."""
import os, re, shutil, sys

ROOT = os.getcwd()
SRC = os.path.join(ROOT, "client", "src")
PRODUCTS_ROUTE = os.path.join(ROOT, "server", "routes", "products.js")
if not os.path.isdir(SRC) or not os.path.exists(PRODUCTS_ROUTE):
    sys.exit("Run this from the project folder (the one containing client, admin and server).")
if 'router.get("/browse"' not in open(PRODUCTS_ROUTE, newline="").read():
    sys.exit("The server has no /browse endpoint yet. Run improve_listing_orders.py first, then this script.")

RECENT_JS = r'''// "Recently viewed" is remembered in this browser only (nothing is sent to the server).
const KEY = "recentlyViewed";
const MAX = 12;

export const slimProduct = (p) => ({
  id: p.id,
  name: p.name,
  images: (p.images || []).slice(0, 2),
  price: p.price,
  oldPrice: p.oldPrice,
  rating: p.rating,
  discount: p.discount,
  countInStock: p.countInStock,
  brand: p.brand,
  catName: p.catName,
  subCatName: p.subCatName,
});

export const readRecent = () => {
  try {
    const saved = JSON.parse(localStorage.getItem(KEY));
    return Array.isArray(saved) ? saved.filter((p) => p && p.id) : [];
  } catch (e) {
    return [];
  }
};

export const saveRecent = (list) => {
  try {
    localStorage.setItem(KEY, JSON.stringify(list));
  } catch (e) {
    /* storage can be unavailable (private mode); this feature is optional */
  }
};

export const recordView = (product) => {
  if (!product || !product.id) return;
  saveRecent([slimProduct(product), ...readRecent().filter((p) => p.id !== product.id)].slice(0, MAX));
};

export const clearRecent = () => saveRecent([]);
'''

RECENTLY_VIEWED = r'''import { useEffect, useState } from "react";
import ProductItem from "../ProductItem";
import { fetchDataFromApi } from "../../utils/api";
import { clearRecent, readRecent, saveRecent, slimProduct } from "../../utils/recent";

// A strip of the products this visitor looked at lately. `excludeId` hides the product being viewed.
const RecentlyViewed = ({ excludeId }) => {
  const [items, setItems] = useState(() => readRecent());

  // Show what is saved straight away, then refresh price/stock and drop products that were deleted.
  useEffect(() => {
    let ignore = false;
    const stored = readRecent();
    setItems(stored);
    if (stored.length === 0) return undefined;

    Promise.all(stored.slice(0, 10).map((p) => fetchDataFromApi(`/api/products/${p.id}`))).then((results) => {
      if (ignore) return;
      const live = results.filter((r) => r && !Array.isArray(r) && r.id);
      // If nothing came back (offline, server asleep) keep what we have instead of wiping the list.
      if (live.length === 0) return;
      setItems(live);
      saveRecent(live.map(slimProduct));
    });
    return () => {
      ignore = true;
    };
  }, []);

  const shown = items.filter((p) => p.id !== excludeId);
  if (shown.length === 0) return null;

  return (
    <section className="recentlyViewed">
      <div className="d-flex align-items-center mb-2">
        <div className="info">
          <h3 className="mb-0 hd">Recently viewed</h3>
          <p className="text-light text-sml mb-0">Pick up where you left off.</p>
        </div>
        <button
          type="button"
          className="clearRecent ml-auto"
          onClick={() => {
            clearRecent();
            setItems([]);
          }}
        >
          Clear
        </button>
      </div>
      <div className="product_row productRow2 w-100 d-flex productScroller ml-0 mr-0">
        {shown.map((item) => (
          <ProductItem key={item.id} item={item} />
        ))}
      </div>
    </section>
  );
};

export default RecentlyViewed;
'''

HOME_SHOWCASE = r'''import { useEffect, useState } from "react";
import ProductItem from "../ProductItem";
import { fetchDataFromApi } from "../../utils/api";

const SECTIONS = [
  { key: "new", title: "New Arrivals", sub: "Recently added to the store.", sort: "newest" },
  { key: "deals", title: "Top Deals", sub: "The biggest discounts right now.", sort: "discount" },
  { key: "rated", title: "Top Rated", sub: "Loved by our customers.", sort: "rating" },
];

const Row = ({ section }) => {
  const [items, setItems] = useState(null); // null = still loading

  useEffect(() => {
    let ignore = false;
    const location = localStorage.getItem("location") || "All";
    fetchDataFromApi(
      `/api/products/browse?sort=${section.sort}&perPage=12&location=${encodeURIComponent(location)}`
    ).then((res) => {
      if (!ignore) setItems(res && Array.isArray(res.products) ? res.products : []);
    });
    return () => {
      ignore = true;
    };
  }, [section.sort]);

  if (items && items.length === 0) return null;
  const maxOff = items ? Math.max(0, ...items.map((p) => Number(p.discount) || 0)) : 0;

  return (
    <div className="showcaseRow">
      <div className="d-flex align-items-center mt-4">
        <div className="info w-75">
          <h3 className="mb-0 hd">{section.title}</h3>
          <p className="text-light text-sml mb-0">{section.sub}</p>
        </div>
        {section.key === "deals" && maxOff > 0 && <span className="dealPill ml-auto">Up to {maxOff}% off</span>}
      </div>

      <div className="product_row productRow2 w-100 mt-3 d-flex productScroller ml-0 mr-0">
        {items === null
          ? Array.from({ length: 4 }).map((_, i) => <div className="skeletonCard" key={i} />)
          : items.map((item) => <ProductItem key={item._id || item.id} item={item} />)}
      </div>
    </div>
  );
};

const HomeShowcase = () => (
  <>
    {SECTIONS.map((section) => (
      <Row key={section.key} section={section} />
    ))}
  </>
);

export default HomeShowcase;
'''

HOME_CSS = r'''/* Home page sections and the recently-viewed strip. Loaded after theme-search.css. Delete this file and its import to undo. */
.showcaseRow, .recentlyViewed { animation: fadeUp 0.6s var(--ease) backwards; }
.dealPill { background: linear-gradient(135deg, #ef4444, #f97316); color: #fff; font-weight: 700; font-size: 13px; padding: 7px 14px; border-radius: 999px; box-shadow: 0 8px 16px -8px rgba(239, 68, 68, 0.7); white-space: nowrap; }
.skeletonCard { flex: 0 0 calc(25% - 12px); min-width: 200px; height: 330px; border-radius: 16px; margin-right: 12px; background: linear-gradient(110deg, #eef2f7 8%, #e2e8f0 18%, #eef2f7 33%); background-size: 200% 100%; animation: shimmer 1.3s linear infinite; }
@keyframes shimmer { to { background-position-x: -200%; } }
.recentlyViewed { margin: 36px 0 20px; }
.clearRecent { border: none; background: none; color: var(--accent-dark); font-weight: 700; font-size: 13px; cursor: pointer; text-decoration: underline; }
'''

def read(p):
    s = open(p, newline="").read()
    return s, "\r\n" in s, s.replace("\r\n", "\n")

def write(p, t, crlf=False):
    open(p, "w", newline="").write(t.replace("\n", "\r\n") if crlf else t)

def put(rel, text):
    p = os.path.join(SRC, rel)
    os.makedirs(os.path.dirname(p), exist_ok=True)
    write(p, text)
    print("  wrote:", rel)

print("New files")
put("utils/recent.js", RECENT_JS)
put("Components/RecentlyViewed/index.js", RECENTLY_VIEWED)
put("Components/HomeShowcase/index.js", HOME_SHOWCASE)
put("theme-home.css", HOME_CSS)

idx = os.path.join(SRC, "index.js")
s, crlf, t = read(idx)
if "theme-home.css" not in t:
    for name in ("theme-search.css", "theme-listing.css", "theme-pages.css", "theme.css"):
        m = re.search(r"import ['\"]\./" + re.escape(name) + r"['\"];\n", t)
        if m:
            t = t[:m.end()] + "import './theme-home.css';\n" + t[m.end():]
            break
    else:
        t = t.replace("import App from './App';", "import App from './App';\nimport './theme-home.css';", 1)
    write(idx, t, crlf); print("  updated: index.js")

# ------------------------------------------------------------------ home page
print("Home page")
p = os.path.join(SRC, "Pages", "Home", "index.js")
s, crlf, t = read(p)
orig = t
if "Components/HomeShowcase" not in t:
    anchor = 'import ProductItem from "../../Components/ProductItem";\n'
    if anchor not in t:
        sys.exit("Pages/Home/index.js: could not find the ProductItem import")
    t = t.replace(anchor, anchor + 'import HomeShowcase from "../../Components/HomeShowcase";\nimport RecentlyViewed from "../../Components/RecentlyViewed";\n', 1)

if "<HomeShowcase />" not in t:
    pat = re.compile(r'<div className="d-flex align-items-center mt-2">\s*<div className="info w-75">\s*<h3 className="mb-0 hd">NEW PRODUCTS</h3>.*?(?=\{bannerList\?\.length !== 0 && \(\s*<Banners data=\{bannerList\} col=\{3\} />)', re.S)
    if not pat.search(t):
        sys.exit("Pages/Home/index.js: could not find the NEW PRODUCTS block (has the page been changed?)")
    t = pat.sub("<HomeShowcase />\n\n              ", t, count=1)

texts = iter(["Trending right now in every category.", "Hand-picked favourites from our collection.", "Fresh picks from this category."])
def reword(m):
    try:
        return next(texts)
    except StopIteration:
        return m.group(0)
t = re.sub(r"Do not miss the current offers until the end of March\.", reword, t)

if "<RecentlyViewed />" not in t:
    pat = re.compile(r"(      </div>\n)(    </>\n  \);\n\};\n\nexport default Home;)")
    if not pat.search(t):
        sys.exit("Pages/Home/index.js: could not find the end of the page")
    t = pat.sub(r'\1\n      <div className="container">\n        <RecentlyViewed />\n      </div>\n\2', t, count=1)

if t != orig:
    write(p, t, crlf); print("  updated: Pages/Home/index.js")
else:
    print("  unchanged: Pages/Home/index.js")

# ------------------------------------------------------------------ product page
print("Product page")
p = os.path.join(SRC, "Pages", "ProductDetails", "index.js")
s, crlf, t = read(p)
orig = t
if "utils/recent" not in t:
    t = 'import { recordView } from "../../utils/recent";\nimport RecentlyViewed from "../../Components/RecentlyViewed";\n' + t
if "recordView(productData)" not in t:
    anchor = "  const context = useContext(MyContext);\n"
    if anchor not in t:
        sys.exit("Pages/ProductDetails/index.js: could not find where to remember the viewed product")
    t = t.replace(anchor, anchor + """
  // Remember this product for the "Recently viewed" strip (kept in this browser only).
  useEffect(() => {
    if (productData?.id) recordView(productData);
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [productData?.id]);
""", 1)
if "<RecentlyViewed excludeId" not in t:
    pat = re.compile(r'(<RelatedProducts\s+title="RELATED PRODUCTS"\s+data=\{relatedProductData\}\s*/>\s*\)\})')
    if not pat.search(t):
        sys.exit("Pages/ProductDetails/index.js: could not find the related-products block")
    t = pat.sub(r"\1\n\n          <RecentlyViewed excludeId={productData?.id} />", t, count=1)
if t != orig:
    write(p, t, crlf); print("  updated: Pages/ProductDetails/index.js")
else:
    print("  unchanged: Pages/ProductDetails/index.js")
print("\nDone.")
