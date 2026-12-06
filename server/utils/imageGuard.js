const mongoose = require("mongoose");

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
