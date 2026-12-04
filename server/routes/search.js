const { Product } = require("../models/products.js");
const express = require("express");
const router = express.Router();

// Search text is user input: escape it so it can never act as a regular-expression pattern.
const escapeRegex = (text) => text.replace(/[.*+?^${}()|[\]\\]/g, "\\$&");

// Suggestions for the header search box:  GET /api/search?q=sony&limit=6
// Every word typed must appear in the product's name, brand or category. (Full result pages use
// GET /api/products/browse?q=..., which also supports filters, sorting and pages.)
router.get("/", async (req, res) => {
  try {
    const q = typeof req.query.q === "string" ? req.query.q.trim() : "";
    if (!q) {
      return res.status(400).json({ msg: "Query is required" });
    }

    const words = q.split(/\s+/).slice(0, 6);
    const filter = {
      $and: words.map((word) => {
        const rx = new RegExp(escapeRegex(word.slice(0, 30)), "i");
        return { $or: [{ name: rx }, { brand: rx }, { catName: rx }, { subCatName: rx }] };
      }),
    };
    const limit = Math.min(50, Math.max(1, parseInt(req.query.limit, 10) || 8));

    const items = await Product.find(filter).sort({ isFeatured: -1, rating: -1 }).limit(limit);
    return res.json(items);
  } catch (err) {
    return res.status(500).json({ msg: "Server error" });
  }
});

module.exports = router;
