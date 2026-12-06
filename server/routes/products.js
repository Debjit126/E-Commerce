const { Category } = require("../models/category.js");
const { resolveCategory } = require("../utils/resolveCategory.js");
const { Product } = require("../models/products.js");
const { MyList } = require("../models/myList");
const { Cart } = require("../models/cart");
const { RecentlyViewd } = require("../models/recentlyViewd.js");
const { ImageUpload } = require("../models/imageUpload.js");
const express = require("express");
const { shouldKeepImage } = require("../utils/imageGuard");
const router = express.Router();

// Discount is always worked out from the two prices, never trusted from the browser.
const computeDiscount = (price, oldPrice) => {
  const p = Number(price);
  const o = Number(oldPrice);
  return o > 0 && p >= 0 && o > p ? Math.round(((o - p) / o) * 100) : 0;
};

// The storefront sends location=null / undefined / empty before a country is chosen.
// Treat all of those, and "All", as "no location filter".
const NO_LOCATION = ["", "null", "undefined"];
router.use((req, res, next) => {
  if (NO_LOCATION.includes(req.query.location)) req.query.location = "All";
  next();
});

// Product listing for category / sub-category pages: filters, sorting, brands and pagination in one call.
router.get("/browse", async (req, res) => {
  try {
    // Only plain text/number values are used; objects (e.g. ?brands[$ne]=x) are ignored.
    const str = (v) => (Array.isArray(v) ? v.filter((x) => typeof x === "string").join(",") : typeof v === "string" || typeof v === "number" ? String(v).trim() : "");
    const num = (v) => (str(v) === "" ? null : Number(v));

    // `base` is the category (and location) the shopper is browsing; filters narrow it further.
    const base = {};
    if (str(req.query.subCatId)) base.subCatId = str(req.query.subCatId);
    else if (str(req.query.catId)) base.catId = str(req.query.catId);
    const location = str(req.query.location);
    if (location && !["All", "null", "undefined"].includes(location)) base["location.value"] = location;

    // Text search (used by the search results page): every word must match the name, brand or category.
    const words = str(req.query.q).split(/\s+/).filter(Boolean).slice(0, 6);
    if (words.length) {
      base.$and = words.map((word) => {
        const rx = new RegExp(word.slice(0, 30).replace(/[.*+?^${}()|[\]\\]/g, "\\$&"), "i");
        return { $or: [{ name: rx }, { brand: rx }, { catName: rx }, { subCatName: rx }] };
      });
    }

    const filter = { ...base };
    const min = num(req.query.minPrice);
    const max = num(req.query.maxPrice);
    if (min !== null && Number.isFinite(min)) filter.price = { ...(filter.price || {}), $gte: min };
    if (max !== null && Number.isFinite(max)) filter.price = { ...(filter.price || {}), $lte: max };
    const rating = num(req.query.rating);
    if (rating !== null && Number.isFinite(rating) && rating > 0) filter.rating = { $gte: rating };
    const brands = str(req.query.brands).split(",").map((b) => b.trim()).filter(Boolean);
    if (brands.length) filter.brand = { $in: brands };
    if (["1", "true"].includes(str(req.query.inStock))) filter.countInStock = { $gt: 0 };

    const SORTS = {
      relevance: { isFeatured: -1, rating: -1, _id: 1 },
      price_asc: { price: 1, _id: 1 },
      price_desc: { price: -1, _id: 1 },
      rating: { rating: -1, _id: 1 },
      discount: { discount: -1, _id: 1 },
      newest: { dateCreated: -1, _id: 1 },
    };
    const sort = SORTS[str(req.query.sort)] || SORTS.relevance;
    const page = Math.max(1, parseInt(req.query.page, 10) || 1);
    const perPage = Math.min(60, Math.max(1, parseInt(req.query.perPage, 10) || 24));

    const [total, products, brandRows, priceRows] = await Promise.all([
      Product.countDocuments(filter),
      Product.find(filter).sort(sort).skip((page - 1) * perPage).limit(perPage),
      Product.aggregate([{ $match: base }, { $group: { _id: "$brand", count: { $sum: 1 } } }, { $sort: { count: -1, _id: 1 } }, { $limit: 40 }]),
      Product.aggregate([{ $match: base }, { $group: { _id: null, min: { $min: "$price" }, max: { $max: "$price" } } }]),
    ]);

    return res.status(200).json({
      products,
      total,
      page,
      perPage,
      totalPages: Math.max(1, Math.ceil(total / perPage)),
      brands: brandRows.filter((b) => b._id).map((b) => ({ name: b._id, count: b.count })),
      priceRange: priceRows[0] ? { min: priceRows[0].min, max: priceRows[0].max } : null,
    });
  } catch (error) {
    console.error(error);
    return res.status(500).json({ success: false, msg: "Could not load products" });
  }
});
const multer = require("multer");
const fs = require("fs");
const mongoose = require("mongoose");

const cloudinary = require("cloudinary").v2;

cloudinary.config({
  cloud_name: process.env.cloudinary_Config_Cloud_Name,
  api_key: process.env.cloudinary_Config_api_key,
  api_secret: process.env.cloudinary_Config_api_secret,
  secure: true,
});

var imagesArr = [];

const storage = multer.diskStorage({
  destination: function (req, file, cb) {
    cb(null, "uploads");
  },
  filename: function (req, file, cb) {
    cb(null, `${Date.now()}_${file.originalname}`);
    //imagesArr.push(`${Date.now()}_${file.originalname}`)
    //console.log(file.originalname)
  },
});

const upload = multer({ storage: storage });

router.post(`/upload`, upload.array("images"), async (req, res) => {
  imagesArr = [];

  try {
    for (let i = 0; i < req.files?.length; i++) {
      const options = {
        use_filename: true,
        unique_filename: false,
        overwrite: false,
      };

      const img = await cloudinary.uploader.upload(req.files[i].path, options);
      imagesArr.push(img.secure_url);
      fs.unlinkSync(`uploads/${req.files[i].filename}`);
    }

    let imagesUploaded = new ImageUpload({
      images: imagesArr,
    });

    imagesUploaded = await imagesUploaded.save();

    return res.status(200).json(imagesArr);
  } catch (error) {
    console.log(error);
    return res.status(500).json({
      success: false,
      msg: "Image upload failed: " + (error && error.message ? error.message : "unknown error"),
    });
  }
});


router.get(`/getProducts`, async (req, res) => {
  const page = parseInt(req.query.page) || 1;
  const perPage = parseInt(req.query.perPage);
  const totalPosts = await Product.countDocuments();
  const totalPages = Math.ceil(totalPosts / perPage);

  if (page > totalPages) {
    return res.status(404).json({ message: "Page not found" });
  }

  let productList = [];

  if (req.query.page !== undefined && req.query.perPage !== undefined) {
    if (req.query.location !== undefined && req.query.location !== "All") {
      const productListArr = await Product.find()
        .populate("category")
        .skip((page - 1) * perPage)
        .limit(perPage)
        .exec();

      for (let i = 0; i < productListArr.length; i++) {
        for (let j = 0; j < productListArr[i].location.length; j++) {
          if (productListArr[i].location[j].value === req.query.location) {
            productList.push(productListArr[i]);
          }
        }
      }
    } else {
      productList = await Product.find()
        .populate("category")
        .skip((page - 1) * perPage)
        .limit(perPage)
        .exec();
    }
  } else {
    productList = await Product.find();
  }
  return res.status(200).json({
    products: productList,
    totalPages: totalPages,
    page: page,
  });
});


router.get(`/getAll`, async (req, res) => {
  try {

    const page = parseInt(req.query.page) || 1;
    const perPage = parseInt(req.query.perPage);
    const totalProducts = await Product.find();

    const products = await Product.find().sort({ dateCreated: -1 }).skip((page - 1) * perPage).limit(parseInt(perPage));

    const total = await Product.countDocuments(products);

    if (!products) {
        return res.status(400).json({
            error: true,
            success: false
        })
    }

    return res.status(200).json({
        error: false,
        success: true,
        products: products,
        total: total,
        page: parseInt(page),
        totalPages: Math.ceil(total / perPage),
        totalCount: totalProducts?.length,
        totalProducts: totalProducts
    })


} catch (error) {
    return response.status(500).json({
        message: error.message || error,
        error: true,
        success: false
    })
}
})


router.get(`/catName`, async (req, res) => {
  let productList = [];

  const page = parseInt(req.query.page) || 1;
  const perPage = parseInt(req.query.perPage);
  const totalPosts = await Product.countDocuments();
  const totalPages = Math.ceil(totalPosts / perPage);

  if (page > totalPages) {
    return res.status(404).json({ message: "Page not found" });
  }

  if (req.query.page !== undefined && req.query.perPage !== undefined) {
    const productListArr = await Product.find({ catName: req.query.catName })
      .populate("category")
      .skip((page - 1) * perPage)
      .limit(perPage)
      .exec();

    return res.status(200).json({
      products: productListArr,
      totalPages: totalPages,
      page: page,
    });
  } else {
    const productListArr = await Product.find({ catName: req.query.catName })
      .populate("category")
      .skip((page - 1) * perPage)
      .limit(perPage)
      .exec();

    for (let i = 0; i < productListArr.length; i++) {
      for (let j = 0; j < productListArr[i].location.length; j++) {
        if (productListArr[i].location[j].value === req.query.location) {
          productList.push(productListArr[i]);
        }
      }
    }

    if (req.query.location !== "All") {
      return res.status(200).json({
        products: productList,
        totalPages: totalPages,
        page: page,
      });
    } else {
      return res.status(200).json({
        products: productListArr,
        totalPages: totalPages,
        page: page,
      });
    }
  }
});

router.get(`/catId`, async (req, res) => {
  let productList = [];
  let productListArr = [];

  const page = parseInt(req.query.page) || 1;
  const perPage = parseInt(req.query.perPage);
  const totalPosts = await Product.countDocuments();
  const totalPages = Math.ceil(totalPosts / perPage);

  if (page > totalPages) {
    return res.status(404).json({ message: "Page not found" });
  }

  if (req.query.page !== undefined && req.query.perPage !== undefined) {
    const productListArr = await Product.find({ catId: req.query.catId })
      .populate("category")
      .skip((page - 1) * perPage)
      .limit(perPage)
      .exec();

    return res.status(200).json({
      products: productListArr,
      totalPages: totalPages,
      page: page,
    });
  } else {
    productListArr = await Product.find({ catId: req.query.catId });

    for (let i = 0; i < productListArr.length; i++) {
      //console.log(productList[i].location)
      for (let j = 0; j < productListArr[i].location.length; j++) {
        if (productListArr[i].location[j].value === req.query.location) {
          productList.push(productListArr[i]);
        }
      }
    }

    if (req.query.location !== "All" && req.query.location!==undefined) {
      return res.status(200).json({
        products: productList,
        totalPages: totalPages,
        page: page,
      });
    } else {
      return res.status(200).json({
        products: productListArr,
        totalPages: totalPages,
        page: page,
      });
    }


   

  }
});

router.get(`/subCatId`, async (req, res) => {
  let productList = [];

  const page = parseInt(req.query.page) || 1;
  const perPage = parseInt(req.query.perPage);
  const totalPosts = await Product.countDocuments();
  const totalPages = Math.ceil(totalPosts / perPage);

  if (page > totalPages) {
    return res.status(404).json({ message: "Page not found" });
  }

  if (req.query.page !== undefined && req.query.perPage !== undefined) {
    const productListArr = await Product.find({ subCatId: req.query.subCatId })
      .populate("category")
      .skip((page - 1) * perPage)
      .limit(perPage)
      .exec();

    return res.status(200).json({
      products: productListArr,
      totalPages: totalPages,
      page: page,
    });
  } else {
    const productListArr = await Product.find({ subCatId: req.query.subCatId });

    for (let i = 0; i < productListArr.length; i++) {
      //console.log(productList[i].location)
      for (let j = 0; j < productListArr[i].location.length; j++) {
        if (productListArr[i].location[j].value === req.query.location) {
          productList.push(productListArr[i]);
        }
      }
    }

    if (req.query.location !== "All") {
      return res.status(200).json({
        products: productList,
        totalPages: totalPages,
        page: page,
      });
    } else {
      return res.status(200).json({
        products: productListArr,
        totalPages: totalPages,
        page: page,
      });
    }
  }
});

router.get(`/fiterByPrice`, async (req, res) => {
  let productList = [];

  if (req.query.catId !== "" && req.query.catId !== undefined) {
    const productListArr = await Product.find({
      catId: req.query.catId,
    }).populate("category");

    if (req.query.location !== "All") {
      for (let i = 0; i < productListArr.length; i++) {
        //console.log(productList[i].location)
        for (let j = 0; j < productListArr[i].location.length; j++) {
          if (productListArr[i].location[j].value === req.query.location) {
            productList.push(productListArr[i]);
          }
        }
      }
    } else {
      productList = productListArr;
    }
  } else if (req.query.subCatId !== "" && req.query.subCatId !== undefined) {
    const productListArr = await Product.find({
      subCatId: req.query.subCatId,
    }).populate("category");

    if (req.query.location !== "All") {
      for (let i = 0; i < productListArr.length; i++) {
        //console.log(productList[i].location)
        for (let j = 0; j < productListArr[i].location.length; j++) {
          if (productListArr[i].location[j].value === req.query.location) {
            productList.push(productListArr[i]);
          }
        }
      }
    } else {
      productList = productListArr;
    }
  }

  const filteredProducts = productList.filter((product) => {
    if (req.query.minPrice && product.price < parseInt(+req.query.minPrice)) {
      return false;
    }
    if (req.query.maxPrice && product.price > parseInt(+req.query.maxPrice)) {
      return false;
    }
    return true;
  });

  return res.status(200).json({
    products: filteredProducts,
    totalPages: 0,
    page: 0,
  });
});

router.get(`/rating`, async (req, res) => {
  let productList = [];

  if (req.query.catId !== "" && req.query.catId !== undefined) {
    const productListArr = await Product.find({
      catId: req.query.catId,
      rating: req.query.rating,
    }).populate("category");

    if (req.query.location !== "All") {
      for (let i = 0; i < productListArr.length; i++) {
        //console.log(productList[i].location)
        for (let j = 0; j < productListArr[i].location.length; j++) {
          if (productListArr[i].location[j].value === req.query.location) {
            productList.push(productListArr[i]);
          }
        }
      }
    } else {
      productList = productListArr;
    }
  } else if (req.query.subCatId !== "" && req.query.subCatId !== undefined) {
    const productListArr = await Product.find({
      subCatId: req.query.subCatId,
      rating: req.query.rating,
    }).populate("category");

    if (req.query.location !== "All") {
      for (let i = 0; i < productListArr.length; i++) {
        //console.log(productList[i].location)
        for (let j = 0; j < productListArr[i].location.length; j++) {
          if (productListArr[i].location[j].value === req.query.location) {
            productList.push(productListArr[i]);
          }
        }
      }
    } else {
      productList = productListArr;
    }
  }

  return res.status(200).json({
    products: productList,
    totalPages: 0,
    page: 0,
  });
});

router.get(`/get/count`, async (req, res) => {
  const productsCount = await Product.countDocuments();

  if (!productsCount) {
    res.status(500).json({ success: false });
  } else {
    res.send({
      productsCount: productsCount,
    });
  }
});

router.get(`/featured`, async (req, res) => {
  let productList = [];
  if (req.query.location !== undefined && req.query.location !== null && req.query.location !== "All") {
    const productListArr = await Product.find({ isFeatured: true }).populate(
      "category"
    );

    for (let i = 0; i < productListArr.length; i++) {
      for (let j = 0; j < productListArr[i].location.length; j++) {
        if (productListArr[i].location[j].value === req.query.location) {
          productList.push(productListArr[i]);
        }
      }
    }
  } else {
    productList = await Product.find({ isFeatured: true }).populate("category");
  }

  if (!productList) {
    res.status(500).json({ success: false });
  }

  return res.status(200).json(productList);
});

router.get(`/recentlyViewd`, async (req, res) => {
  let productList = [];
  productList = await RecentlyViewd.find(req.query).populate("category");

  if (!productList) {
    res.status(500).json({ success: false });
  }

  return res.status(200).json(productList);
});

router.post(`/recentlyViewd`, async (req, res) => {
  let findProduct = await RecentlyViewd.find({ prodId: req.body.id });

  var product;

  if (findProduct.length === 0) {
    product = new RecentlyViewd({
      prodId: req.body.id,
      name: req.body.name,
      description: req.body.description,
      images: req.body.images,
      brand: req.body.brand,
      price: req.body.price,
      oldPrice: req.body.oldPrice,
      subCatId: req.body.subCatId,
      catName: req.body.catName,
      subCat: req.body.subCat,
      category: req.body.category,
      countInStock: req.body.countInStock,
      rating: req.body.rating,
      isFeatured: req.body.isFeatured,
      discount: req.body.discount,
      productRam: req.body.productRam,
      size: req.body.size,
      productWeight: req.body.productWeight,
    });

    product = await product.save();

    if (!product) {
      res.status(500).json({
        error: err,
        success: false,
      });
    }

    res.status(201).json(product);
  }
});

router.post(`/create`, async (req, res) => {
  // Accepts a category id, or typed category / sub category names (created if new).
  let resolved;
  try {
    resolved = await resolveCategory(req.body);
  } catch (err) {
    console.log(err);
    return res.status(500).send("Could not save the category: " + err.message);
  }
  if (!resolved) {
    return res.status(400).send("Please enter a category");
  }
  const { category, subCategory } = resolved;

  // Use the images the admin form sends (the ones shown in its preview list), without repeats.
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

  product = new Product({
    name: req.body.name,
    description: req.body.description,
    images: images_Array,
    brand: req.body.brand,
    price: req.body.price,
    oldPrice: req.body.oldPrice,
    catId: String(category._id),
    catName: category.name,
    subCat: subCategory ? subCategory.name : "",
    subCatId: subCategory ? String(subCategory._id) : "",
    subCatName: subCategory ? subCategory.name : "",
    category: category._id,
    countInStock: req.body.countInStock,
    rating: req.body.rating,
    isFeatured: req.body.isFeatured,
    discount: computeDiscount(req.body.price, req.body.oldPrice),
    productRam: req.body.productRam,
    size: req.body.size,
    productWeight: req.body.productWeight,
    location: req.body.location !== "" ? req.body.location : "All",
  });

  product = await product.save();

  if (!product) {
    res.status(500).json({
      error: err,
      success: false,
    });
  }

  imagesArr = [];

  res.status(201).json(product);
});

router.get("/:id", async (req, res) => {
  productEditId = req.params.id;

  const product = await Product.findById(req.params.id).populate("category");

  if (!product) {
    res
      .status(500)
      .json({ message: "The product with the given ID was not found." });
  }
  return res.status(200).send(product);
});

router.delete("/deleteImage", async (req, res) => {
  const imgUrl = req.query.img;

  if (await shouldKeepImage(imgUrl)) {
    return res.status(200).send({ result: "kept", reason: "picture is in use or was just uploaded" });
  }

  // console.log(imgUrl)

  const urlArr = imgUrl.split("/");
  const image = urlArr[urlArr.length - 1];

  const imageName = image.split(".")[0];

  const response = await cloudinary.uploader.destroy(
    imageName,
    (error, result) => {}
  );

  if (response) {
    res.status(200).send(response);
  }
});

router.delete("/:id", async (req, res) => {
  const product = await Product.findById(req.params.id);
  const images = product.images;

  for (img of images) {
    const imgUrl = img;
    const urlArr = imgUrl.split("/");
    const image = urlArr[urlArr.length - 1];

    const imageName = image.split(".")[0];

    if (imageName) {
      cloudinary.uploader.destroy(imageName, (error, result) => {
        // console.log(error, result);
      });
    }

    //  console.log(imageName)
  }

  const deletedProduct = await Product.findByIdAndDelete(req.params.id);

  const myListItems = await MyList.find({ productId: req.params.id });

  for (var i = 0; i < myListItems.length; i++) {
    await MyList.findByIdAndDelete(myListItems[i].id);
  }

  const cartItems = await Cart.find({ productId: req.params.id });

  for (var i = 0; i < cartItems.length; i++) {
    await Cart.findByIdAndDelete(cartItems[i].id);
  }

  if (!deletedProduct) {
    res.status(404).json({
      message: "Product not found!",
      success: false,
    });
  }

  res.status(200).json({
    success: true,
    message: "Product Deleted!",
  });
});

router.put("/:id", async (req, res) => {
  const product = await Product.findByIdAndUpdate(
    req.params.id,
    {
      name: req.body.name,
      subCat: req.body.subCat,
      description: req.body.description,
      images: req.body.images,
      brand: req.body.brand,
      price: req.body.price,
      oldPrice: req.body.oldPrice,
      ...(req.body.price !== undefined && req.body.oldPrice !== undefined
        ? { discount: computeDiscount(req.body.price, req.body.oldPrice) }
        : {}),
      catId: req.body.catId,
      subCat: req.body.subCat,
      subCatId: req.body.subCatId,
      subCatName: req.body.subCatName,
      catName: req.body.catName,
      category: req.body.category,
      countInStock: req.body.countInStock,
      rating: req.body.rating,
      numReviews: req.body.numReviews,
      isFeatured: req.body.isFeatured,
      productRam: req.body.productRam,
      size: req.body.size,
      productWeight: req.body.productWeight,
      location: req.body.location,
    },
    { new: true }
  );

  if (!product) {
    res.status(404).json({
      message: "the product can not be updated!",
      status: false,
    });
  }

  imagesArr = [];

  res.status(200).json({
    message: "the product is updated!",
    status: true,
  });

  //res.send(product);
});

// router.get(`/`, async (req, res) => {
//   const page = parseInt(req.query.page) || 1;
//   const perPage = parseInt(req.query.perPage);
//   const totalPosts = await Product.countDocuments();
//   const totalPages = Math.ceil(totalPosts / perPage);

//   if (page > totalPages) {
//     return res.status(404).json({ message: "Page not found" });
//   }

//   let productList = [];

//   if (req.query.minPrice !== undefined && req.query.maxPrice !== undefined) {
//     if (
//       req.query.subCatId !== undefined &&
//       req.query.subCatId !== null &&
//       req.query.subCatId !== ""
//     ) {
//       if (
//         req.query.location !== undefined &&
//         req.query.location !== null &&
//         req.query.location !== "All"
//       ) {
//         productList = await Product.find({
//           subCatId: req.query.subCatId,
//           location: req.query.location,
//         })
//           .populate("category")
//           .skip((page - 1) * perPage)
//           .limit(perPage)
//           .exec();
//       } else {
//         productList = await Product.find({
//           subCatId: req.query.subCatId,
//         })
//           .populate("category")
//           .skip((page - 1) * perPage)
//           .limit(perPage)
//           .exec();
//       }
//     }

//     if (
//       req.query.catId !== undefined &&
//       req.query.catId !== null &&
//       req.query.catId !== ""
//     ) {
//       if (
//         req.query.location !== undefined &&
//         req.query.location !== null &&
//         req.query.location !== "All"
//       ) {
//         productList = await Product.find({
//           catId: req.query.catId,
//           location: req.query.location,
//         })
//           .populate("category")
//           .skip((page - 1) * perPage)
//           .limit(perPage)
//           .exec();
//       } else {
//         productList = await Product.find({ catId: req.query.catId })
//           .populate("category")
//           .skip((page - 1) * perPage)
//           .limit(perPage)
//           .exec();
//       }
//     }

//     const filteredProducts = productList.filter((product) => {
//       if (req.query.minPrice && product.price < parseInt(+req.query.minPrice)) {
//         return false;
//       }
//       if (req.query.maxPrice && product.price > parseInt(+req.query.maxPrice)) {
//         return false;
//       }
//       return true;
//     });

//     if (!productList) {
//       res.status(500).json({ success: false });
//     }
//     return res.status(200).json({
//       products: filteredProducts,
//       totalPages: totalPages,
//       page: page,
//     });
//   } else if (req.query.page !== undefined && req.query.perPage !== undefined) {
//     if (
//       req.query.location !== undefined &&
//       req.query.location !== null &&
//       req.query.location !== "All"
//     ) {
//       productList = await Product.find({ location: req.query.location })
//         .populate("category")
//         .skip((page - 1) * perPage)
//         .limit(perPage)
//         .exec();
//     } else {
//       productList = await Product.find()
//         .populate("category")
//         .skip((page - 1) * perPage)
//         .limit(perPage)
//         .exec();
//     }

//     if (!productList) {
//       res.status(500).json({ success: false });
//     }
//     return res.status(200).json({
//       products: productList,
//       totalPages: totalPages,
//       page: page,
//     });
//   } else {
//     if (
//       req.query.location !== undefined &&
//       req.query.location !== null &&
//       req.query.location !== "All"
//     ) {
//       productList = await Product.find(req.query)
//         .populate("category")
//         .skip((page - 1) * perPage)
//         .limit(perPage)
//         .exec();
//     } else if (
//       req.query.catId !== "" &&
//       req.query.catId !== null &&
//       req.query.catId !== undefined
//     ) {
//       productList = await Product.find({ catId: req.query.catId })
//         .populate("category")
//         .skip((page - 1) * perPage)
//         .limit(perPage)
//         .exec();
//     } else if (
//       req.query.catName !== "" &&
//       req.query.catName !== null &&
//       req.query.catName !== undefined
//     ) {
//       productList = await Product.find({ catName: req.query.catName })
//         .populate("category")
//         .skip((page - 1) * perPage)
//         .limit(perPage)
//         .exec();
//     } else if (
//       req.query.subCatId !== "" &&
//       req.query.subCatId !== null &&
//       req.query.subCatId !== undefined
//     ) {
//       productList = await Product.find({
//         subCatId: req.query.subCatId,
//       })
//         .populate("category")
//         .skip((page - 1) * perPage)
//         .limit(perPage)
//         .exec();
//     }

//     if (
//       req.query.rating !== "" &&
//       req.query.rating !== null &&
//       req.query.rating !== undefined
//     ) {
//       if (
//         req.query.catId !== "" &&
//         req.query.catId !== null &&
//         req.query.catId !== undefined
//       ) {
//         if (
//           req.query.location !== undefined &&
//           req.query.location !== null &&
//           req.query.location !== "All"
//         ) {
//           productList = await Product.find({
//             rating: req.query.rating,
//             catId: req.query.catId,
//             location: req.query.location,
//           }).populate("category").skip((page - 1) * perPage)
//           .limit(perPage)
//           .exec();
//         } else {
//           productList = await Product.find({
//             rating: req.query.rating,
//             catId: req.query.catId,
//           }).populate("category").skip((page - 1) * perPage)
//           .limit(perPage)
//           .exec();
//         }
//       }
//     }

//     if (
//       req.query.rating !== "" &&
//       req.query.rating !== null &&
//       req.query.rating !== undefined
//     ) {
//       if (
//         req.query.subCatId !== "" &&
//         req.query.subCatId !== null &&
//         req.query.subCatId !== undefined
//       ) {
//         if (
//           req.query.location !== undefined &&
//           req.query.location !== null &&
//           req.query.location !== "All"
//         ) {
//           productList = await Product.find({
//             rating: req.query.rating,
//             subCatId: req.query.subCatId,
//             location: req.query.location,
//           }).populate("category").skip((page - 1) * perPage)
//           .limit(perPage)
//           .exec();
//         } else {
//           productList = await Product.find({
//             rating: req.query.rating,
//             subCatId: req.query.subCatId,
//           }).populate("category").skip((page - 1) * perPage)
//           .limit(perPage)
//           .exec();
//         }
//       }
//     }

//     if (!productList) {
//       res.status(500).json({ success: false });
//     }

//     return res.status(200).json({
//       products: productList,
//       totalPages: totalPages,
//       page: page,
//     });
//   }
// });

module.exports = router;
