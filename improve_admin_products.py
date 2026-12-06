#!/usr/bin/env python3
"""Admin product forms (Add and Edit):
  1. Discount is calculated automatically from OLD PRICE and PRICE (read-only in the form, and also worked
     out on the server, so it is always right - including when you edit a product's price).
  2. A "None" choice in the RAM, weight and size dropdowns.
  3. Reorder product pictures: ‹ moves left, ★ makes it the main picture, › moves right.
Usage (from the project folder):  python3 improve_admin_products.py        Safe to run twice."""
import os, re, sys

ROOT = os.getcwd()
FORMS = [os.path.join(ROOT, "admin", "src", "pages", "Products", n) for n in ("addProduct.js", "editProduct.js")]
PRODUCTS_ROUTE = os.path.join(ROOT, "server", "routes", "products.js")
for need in FORMS + [PRODUCTS_ROUTE]:
    if not os.path.exists(need):
        sys.exit("Run this from the project folder (the one containing client, admin and server).")

def read(p):
    s = open(p, newline="").read()
    return s, "\r\n" in s, s.replace("\r\n", "\n")
def write(p, t, crlf):
    open(p, "w", newline="").write(t.replace("\n", "\r\n") if crlf else t)

# ============================================================ server
print("Server")
p = PRODUCTS_ROUTE
s, crlf, t = read(p)
orig = t

HELPER = '''
// Discount is always worked out from the two prices, never trusted from the browser.
const computeDiscount = (price, oldPrice) => {
  const p = Number(price);
  const o = Number(oldPrice);
  return o > 0 && p >= 0 && o > p ? Math.round(((o - p) / o) * 100) : 0;
};
'''
if "const computeDiscount" not in t:
    anchor = "const router = express.Router();\n"
    if anchor not in t:
        sys.exit("routes/products.js: could not find where to add the discount helper")
    t = t.replace(anchor, anchor + HELPER, 1)

# create: discount from the prices
m = re.search(r"router\.post\(`/create`.*?(?=\nrouter\.)", t, re.S)
if not m:
    sys.exit("routes/products.js: create route not found")
block = m.group(0)
if "computeDiscount(req.body.price, req.body.oldPrice)" not in block:
    if "    discount: req.body.discount," not in block:
        sys.exit("routes/products.js: could not find the discount line in the create route")
    block = block.replace("    discount: req.body.discount,", "    discount: computeDiscount(req.body.price, req.body.oldPrice),", 1)
    t = t[:m.start()] + block + t[m.end():]

# create: use the pictures (and their order) that the form sends
old_imgs = '''  const images_Array = [];
  const uploadedImages = await ImageUpload.find();

  const images_Arr = uploadedImages?.map((item) => {
    item.images?.map((image) => {
      images_Array.push(image);
      console.log(image);
    });
  });
'''
new_imgs = '''  // Use the images the admin form sends (in the order it shows them), without repeats.
  // Fall back to the temporary upload records only if the form sent none.
  let images_Array = Array.isArray(req.body.images)
    ? req.body.images.filter((url) => typeof url === "string" && url.trim() !== "")
    : [];
  if (images_Array.length === 0) {
    const uploadedImages = await ImageUpload.find();
    uploadedImages.forEach((item) => {
      (item.images || []).forEach((image) => images_Array.push(image));
    });
  }
  images_Array = [...new Set(images_Array)];
'''
if "[...new Set(images_Array)]" not in t:
    if old_imgs in t:
        t = t.replace(old_imgs, new_imgs, 1)
        print("  create route now keeps the picture order sent by the form")
    else:
        print("  WARNING: create route picture code is different from expected; picture order may not be kept for NEW products")

# update: discount follows the prices
m = re.search(r'router\.put\("/:id".*?(?=\nrouter\.|\nmodule\.exports)', t, re.S)
if not m:
    sys.exit("routes/products.js: update route not found")
block = m.group(0)
if "computeDiscount(req.body.price, req.body.oldPrice) }" not in block:
    old = "      oldPrice: req.body.oldPrice,\n"
    if old not in block:
        sys.exit("routes/products.js: could not find oldPrice in the update route")
    block = block.replace(old, old + "      ...(req.body.price !== undefined && req.body.oldPrice !== undefined\n        ? { discount: computeDiscount(req.body.price, req.body.oldPrice) }\n        : {}),\n", 1)
    t = t[:m.start()] + block + t[m.end():]

if t != orig:
    write(p, t, crlf); print("  updated: routes/products.js (discount calculated on create and update)")
else:
    print("  unchanged: routes/products.js")

# ============================================================ admin forms
CSS = '''/* Product form: picture ordering and read-only calculated fields. */
.imgUploadBox .uploadBox .mainBadge { position: absolute; left: 8px; top: 8px; z-index: 3; background: #16a34a; color: #fff !important; font-size: 11px; font-weight: 700; padding: 2px 9px; border-radius: 999px; pointer-events: none; }
.imgUploadBox .uploadBox .imgOrder { position: absolute; left: 0; right: 0; bottom: 0; z-index: 3; display: flex; justify-content: center; gap: 8px; padding: 18px 6px 6px; background: linear-gradient(transparent, rgba(0, 0, 0, 0.6)); border-radius: 0 0 10px 10px; opacity: 0; transition: opacity 0.2s; }
.imgUploadBox .uploadBox:hover .imgOrder { opacity: 1; }
@media (hover: none) { .imgUploadBox .uploadBox .imgOrder { opacity: 1; } }
.imgUploadBox .uploadBox .imgOrder button { width: 30px; height: 30px; border: none; border-radius: 50%; background: #fff; color: #111 !important; font-size: 17px; font-weight: 700; line-height: 1; cursor: pointer; display: flex; align-items: center; justify-content: center; transition: transform 0.15s; }
.imgUploadBox .uploadBox .imgOrder button:hover:not(:disabled) { transform: scale(1.12); }
.imgUploadBox .uploadBox .imgOrder button:disabled { opacity: 0.35; cursor: default; }
body.dark .imgUploadBox .uploadBox .imgOrder button { background: #1e293b; color: #fff !important; }
.autoField { background: #f1f5f9 !important; color: #475569; cursor: not-allowed; }
body.dark .autoField { background: #243352 !important; color: #cbd5e1 !important; }
'''
css_path = os.path.join(ROOT, "admin", "src", "pages", "Products", "productForm.css")
open(css_path, "w").write(CSS)
print("Admin forms\n  wrote: admin/src/pages/Products/productForm.css")

EFFECT = '''  // Discount is never typed by hand: it is worked out from OLD PRICE and PRICE.
  const calcDiscount = (price, oldPrice) => {
    const p = Number(price);
    const o = Number(oldPrice);
    return o > 0 && p >= 0 && o > p ? Math.round(((o - p) / o) * 100) : 0;
  };
  useEffect(() => {
    const discount = calcDiscount(formFields.price, formFields.oldPrice);
    if (formFields.discount !== discount) {
      setFormFields((f) => ({ ...f, discount }));
    }
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [formFields.price, formFields.oldPrice]);

  // Choosing "None" in a multi-select clears it (for products without RAM, weight or size).
  const NONE_VALUE = "__none__";
  const pickValues = (value) => {
    const list = typeof value === "string" ? value.split(",") : value;
    return list.includes(NONE_VALUE) ? [] : list;
  };

  // Move a picture left/right, or make it the main (first) one.
  const moveImage = (from, to) => {
    setPreviews((current) => {
      if (to < 0 || to >= current.length || from === to) return current;
      const next = [...current];
      const [moved] = next.splice(from, 1);
      next.splice(to, 0, moved);
      return next;
    });
  };

'''
NONE_ITEM = '''                        <MenuItem value={NONE_VALUE}>
                          <em>None</em>
                        </MenuItem>
'''
RENDER_VALUE = '''                        renderValue={(selected) =>
                          selected.length ? selected.join(", ") : <em>None</em>
                        }
'''

for path in FORMS:
    name = os.path.basename(path)
    s, crlf, t = read(path)
    orig = t
    notes = []

    # ---- helpers + effect, just before inputChange
    if "const calcDiscount" not in t:
        anchor = "  const inputChange = (e) => {\n"
        if anchor not in t:
            print(f"  {name}: could not find inputChange - skipped automatic discount, None option and picture order"); continue
        t = t.replace(anchor, EFFECT + anchor, 1)
        notes.append("helpers")
    # the file may use useEffect already; make sure it is imported
    if not re.search(r"import[^;]*\buseEffect\b[^;]*from ['\"]react['\"]", t):
        t = re.sub(r"import React, \{([^}]*)\} from ['\"]react['\"];", lambda m: "import React, {" + m.group(1).rstrip() + ", useEffect } from \"react\";", t, count=1) \
            if re.search(r"import React, \{([^}]*)\} from ['\"]react['\"];", t) else t

    # ---- discount field -> read-only
    old_discount = re.compile(r'<h6>DISCOUNT</h6>\s*<input\s+type="number"\s+name="discount"\s+value=\{formFields\.discount\}\s+onChange=\{inputChange\}\s*/>')
    if old_discount.search(t):
        t = old_discount.sub('''<h6>DISCOUNT (automatic)</h6>
                      <input
                        type="text"
                        className="autoField"
                        readOnly
                        title="Calculated from OLD PRICE and PRICE"
                        value={`${calcDiscount(formFields.price, formFields.oldPrice)}%`}
                      />''', t, count=1)
        notes.append("discount field")

    # ---- None option for the three multi-selects
    has_dropdowns = bool(re.search(r"<Select\s+multiple\s+value=\{productRams\}", t))
    if has_dropdowns and "value={NONE_VALUE}" not in t:
        for var, data in (("productRams", "productRAMSData"), ("productWeight", "productWEIGHTData"), ("productSize", "productSIZEData")):
            pat = re.compile(r"(<Select\s+multiple\s+value=\{%s\}\s+onChange=\{[^}]+\}\s+displayEmpty\s+)((?:className=\"w-100\"\s+MenuProps=\{MenuProps\}|MenuProps=\{MenuProps\}\s+className=\"w-100\")\s*>\s*)(\{%s\?\.map)" % (var, data))
            m = pat.search(t)
            if not m:
                print(f"  {name}: could not add None to the {var} dropdown (layout differs)"); continue
            t = t[:m.start()] + m.group(1) + RENDER_VALUE.strip("\n").lstrip() + "\n                        " + m.group(2) + NONE_ITEM + "                        " + m.group(3) + t[m.end():]
        # handlers: choosing "None" clears the selection
        handler = re.compile(r'(setProduct(?:RAMS|Weight|Size))\(\s*(?://[^\n]*\n\s*)?typeof value === "string" \? value\.split\(","\) : value\s*\);\s*formFields\.(productRam|productWeight|size) = value;')
        t, n_handlers = handler.subn(lambda m: f"const list = pickValues(value);\n    {m.group(1)}(list);\n\n    formFields.{m.group(2)} = list;", t)
        if n_handlers != 3:
            print(f"  {name}: updated {n_handlers} of 3 dropdown handlers (the rest keep their old behaviour)")
        notes.append("None option")
    elif not has_dropdowns:
        print(f"  {name}: RAM/weight/size are not dropdowns here (text boxes?) - leave them empty for none")

    # ---- picture order controls
    if "moveImage(index, index - 1)" not in t:
        tile = re.compile(r'<div className="uploadBox" key=\{index\}>(\s*<span\s+className="remove"\s+onClick=\{\(\) => removeImg\(index, img\)\}\s*>\s*<IoCloseSharp />\s*</span>)')
        if tile.search(t):
            t = tile.sub(lambda m: '<div className="uploadBox" key={img}>' + m.group(1) + '''
                        {index === 0 && <span className="mainBadge">Main</span>}
                        <div className="imgOrder">
                          <button type="button" title="Move left" disabled={index === 0} onClick={() => moveImage(index, index - 1)}>‹</button>
                          <button type="button" title="Make this the main picture" disabled={index === 0} onClick={() => moveImage(index, 0)}>★</button>
                          <button type="button" title="Move right" disabled={index === previews.length - 1} onClick={() => moveImage(index, index + 1)}>›</button>
                        </div>''', t, count=1)
            notes.append("picture order")
        else:
            print(f"  {name}: could not find the picture tiles - picture order NOT added")

    if 'productForm.css' not in t:
        t = 'import "./productForm.css";\n' + t
    if t != orig:
        write(path, t, crlf); print(f"  updated: {name} ({', '.join(notes) if notes else 'imports'})")
    else:
        print(f"  unchanged: {name}")
print("\nDone.")
