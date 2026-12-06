#!/usr/bin/env python3
"""Category logos.
  * Edit Category: a visible "Upload logo / Change logo" box (it was hidden by a condition that could never be true),
    a Remove button that works for any admin (it was locked to one hard-coded email address from the original project),
    and a logo is no longer required just to save a category.
  * Category list: categories without a logo show a "+ Logo" shortcut to the edit page.
  * Server safety net: the admin forms delete "temporary" uploads right after you upload, which also removed the new
    logo/product/banner pictures from Cloudinary. The server now refuses to delete a picture that is used by anything
    saved, or that was uploaded in the last 30 minutes.
Usage (from the project folder):  python3 improve_category_logos.py        Safe to run twice."""
import os, re, sys

ROOT = os.getcwd()
SERVER = os.path.join(ROOT, "server")
ADMIN = os.path.join(ROOT, "admin", "src", "pages", "Category")
EDIT = os.path.join(ADMIN, "editCategory.js")
LIST = os.path.join(ADMIN, "categoryList.js")
for need in (SERVER, EDIT, LIST):
    if not os.path.exists(need):
        sys.exit("Run this from the project folder (the one containing client, admin and server).")

def read(p):
    s = open(p, newline="").read()
    return s, "\r\n" in s, s.replace("\r\n", "\n")
def write(p, t, crlf):
    open(p, "w", newline="").write(t.replace("\n", "\r\n") if crlf else t)

# ================================================================ server safety net
GUARD = '''const mongoose = require("mongoose");

// Models whose documents keep a list of picture URLs in `images`.
const MODELS_WITH_IMAGES = ["Product", "Category", "HomeBanner", "Banners", "HomeSideBanners", "HomeBottomBanners", "User"];
const JUST_UPLOADED_MS = 30 * 60 * 1000;

// The admin forms call the delete endpoints to "clean up temporary uploads" straight after an upload, which
// also destroyed the pictures that were about to be saved. A picture is kept if it is used by saved content
// or was uploaded in the last 30 minutes; only old, unused pictures are really deleted.
async function shouldKeepImage(url) {
  if (!url || typeof url !== "string") return true;

  for (const name of MODELS_WITH_IMAGES) {
    const Model = mongoose.models[name];
    if (Model && (await Model.exists({ images: url }))) return true;
  }

  const ImageUpload = mongoose.models.ImageUpload;
  if (ImageUpload) {
    const cutoff = mongoose.Types.ObjectId.createFromTime(Math.floor((Date.now() - JUST_UPLOADED_MS) / 1000));
    if (await ImageUpload.exists({ images: url, _id: { $gt: cutoff } })) return true;
  }
  return false;
}

module.exports = { shouldKeepImage };
'''
print("Server")
os.makedirs(os.path.join(SERVER, "utils"), exist_ok=True)
open(os.path.join(SERVER, "utils", "imageGuard.js"), "w").write(GUARD)
print("  wrote: utils/imageGuard.js")

for name in ("categories", "products", "banners", "homeBanner", "homeSideBanner", "homeBottomBanner", "user"):
    p = os.path.join(SERVER, "routes", name + ".js")
    if not os.path.exists(p):
        print(f"  skipped (missing): routes/{name}.js"); continue
    s, crlf, t = read(p)
    if "shouldKeepImage" in t:
        print(f"  unchanged: routes/{name}.js"); continue
    anchor = "const router = express.Router();"
    start = re.search(r"router\.delete\(\s*['\"]/deleteImage['\"]", t)
    if anchor not in t or not start:
        print(f"  WARNING: routes/{name}.js has no recognisable deleteImage route - not protected"); continue
    m = re.compile(r"const imgUrl = req\.query\.img;\n").search(t, start.start())
    if not m:
        print(f"  WARNING: routes/{name}.js: could not find where deleteImage reads the picture - not protected"); continue
    guard_call = '''
  if (await shouldKeepImage(imgUrl)) {
    return res.status(200).send({ result: "kept", reason: "picture is in use or was just uploaded" });
  }
'''
    t = t[:m.end()] + guard_call + t[m.end():]
    t = t.replace(anchor, 'const { shouldKeepImage } = require("../utils/imageGuard");\n' + anchor, 1)
    write(p, t, crlf); print(f"  protected: routes/{name}.js")

# ================================================================ admin: Edit Category
print("Admin")
NEW_ON_CHANGE = '''  const onChangeFile = async (e, apiEndPoint) => {
    const file = e.target.files && e.target.files[0]; // a category has a single logo
    if (!file) return;

    if (!["image/jpeg", "image/jpg", "image/png", "image/webp"].includes(file.type)) {
      context.setAlertBox({ open: true, error: true, msg: "Please choose a JPG, PNG or WebP image." });
      return;
    }
    if (file.size > 5 * 1024 * 1024) {
      context.setAlertBox({ open: true, error: true, msg: "That image is larger than 5 MB. Please choose a smaller one." });
      return;
    }

    setUploading(true);
    const fd = new FormData();
    fd.append("images", file);
    e.target.value = ""; // lets you pick the same file again later

    uploadImage(apiEndPoint, fd)
      .then((res) => {
        const uploaded = Array.isArray(res) ? res.filter(Boolean) : [];
        if (uploaded.length === 0) {
          setUploading(false);
          context.setAlertBox({ open: true, error: true, msg: "The upload finished but no image came back. Please try again." });
          return;
        }
        // The new logo replaces the current one in this form. It is saved when you submit the form.
        setPreviews([uploaded[0]]);
        setUploading(false);
        context.setAlertBox({ open: true, error: false, msg: "Logo uploaded. Save the category to apply it." });
      })
      .catch((error) => {
        setUploading(false);
        context.setAlertBox({ open: true, error: true, msg: error?.message || "Logo upload failed. Please try again." });
      });
  };

'''
NEW_REMOVE = '''  const removeImg = async (index, imgUrl) => {
    // Only removes it from this form. The picture file is left alone until the category is saved.
    setPreviews((current) => (current || []).filter((url) => url !== imgUrl));
  };

'''
s, crlf, t = read(EDIT)
orig = t
if "Logo uploaded. Save the category to apply it." not in t:
    a = t.index("  const onChangeFile = async (e, apiEndPoint) => {")
    b = t.index("  const removeImg = async (index, imgUrl) => {")
    c = t.index("  const editCat = (e) => {")
    t = t[:a] + NEW_ON_CHANGE + NEW_REMOVE + t[c:]
t = t.replace("setPreviews(res?.categoryData[0]?.images);", "setPreviews(res?.categoryData[0]?.images || []);")
t = re.sub(r"const appendedArray = \[\.\.\.previews, \.\.\.uniqueArray\];\n\s*console\.log\(appendedArray\);", "const appendedArray = [...new Set(previews || [])];", t, count=1)
t = re.sub(r'(formFields\.color !== "")\s*&&\s*previews\.length !== 0\s*\)', r"\1\n    )", t, count=1)
t = re.sub(r"\{\s*previews\?\.length < 0 &&\s*(<div className=\"uploadBox\">)", r"{\n                      \1", t, count=1)
t = t.replace("<h5>image upload</h5>", '<h5>{previews?.length ? "Change logo" : "Upload logo"}</h5>', 1)
if 'accept="image/png,image/jpeg,image/webp"' not in t:
    t = re.sub(r'(onChangeFile\(e, "/api/category/upload"\)\s*\}\s*name="images")', r'\1\n                              accept="image/png,image/jpeg,image/webp"', t, count=1)
t = t.replace('<h5 class="mb-4">Media And Published</h5>', '''<h5 class="mb-2">Category logo</h5>
                  <p className="logoHint">
                    This picture appears in the "Featured Categories" circles on the home page.
                    A square image, such as 200 x 200, works best.
                  </p>''', 1)
if 'categoryLogo.css' not in t:
    t = 'import "./categoryLogo.css";\n' + t
if t != orig:
    write(EDIT, t, crlf); print("  updated: Category/editCategory.js")
else:
    print("  unchanged: Category/editCategory.js")
for needle, label in (("Change logo", "upload box"), ("accept=", "file filter")):
    if needle not in t:
        print(f"  WARNING: editCategory.js: the {label} was not added (the page differs from what this script expects)")
if "previews?.length < 0" in t:
    print("  WARNING: editCategory.js: the hidden upload box condition is still there")

# ================================================================ admin: category list
s, crlf, t = read(LIST)
orig = t
if "noLogo" not in t:
    pat = re.compile(r'<div className="img card shadow m-0">\s*<LazyLoadImage\s+alt=\{"image"\}\s+effect="blur"\s+className="w-100"\s+src=\{item\.images\[0\]\}\s*/>\s*</div>')
    if pat.search(t):
        t = pat.sub('''{item.images && item.images[0] ? (
                                  <div className="img card shadow m-0">
                                    <LazyLoadImage
                                      alt={"logo"}
                                      effect="blur"
                                      className="w-100"
                                      src={item.images[0]}
                                    />
                                  </div>
                                ) : (
                                  <Link to={`/category/edit/${item._id}`} className="noLogo" title="Upload a logo for this category">
                                    + Logo
                                  </Link>
                                )}''', t, count=1)
    else:
        print("  WARNING: categoryList.js: could not find the logo cell - the + Logo shortcut was not added")
if 'categoryLogo.css' not in t:
    t = 'import "./categoryLogo.css";\n' + t
if t != orig:
    write(LIST, t, crlf); print("  updated: Category/categoryList.js")
else:
    print("  unchanged: Category/categoryList.js")

CSS = '''/* Category logo upload and the "+ Logo" shortcut. */
.logoHint { color: #64748b; font-size: 14px; margin: 0 0 18px; }
.noLogo { display: flex; align-items: center; justify-content: center; width: 50px; height: 50px; border: 2px dashed #f59e0b; border-radius: 12px; color: #b45309 !important; background: #fffbeb; font-size: 11px; font-weight: 700; text-align: center; line-height: 1.1; text-decoration: none; transition: transform 0.2s, background 0.2s; }
.noLogo:hover { transform: scale(1.08); background: #fef3c7; }
body.dark .noLogo { background: #3a2f12; color: #fbbf24 !important; }
body.dark .logoHint { color: #94a3b8; }
'''
open(os.path.join(ADMIN, "categoryLogo.css"), "w").write(CSS)
print("  wrote: Category/categoryLogo.css")
print("\nDone.")
