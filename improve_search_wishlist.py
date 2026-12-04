#!/usr/bin/env python3
"""Search and wishlist upgrade.
  * Search box: suggestions as you pause typing, Enter key, recent searches, results at /search?q=...
  * Search results page: sorting, price/rating/brand/stock filters and page buttons (no more 3-second wait)
  * Wishlist page: product cards with a "Move to cart" button
  * Server: fixes "every product shows as already in my wishlist", safe word-by-word text search
Usage (from the project folder):  python3 improve_search_wishlist.py
Run improve_listing_orders.py first. Safe to run twice; old files are kept as .bak."""
import os, re, shutil, sys

ROOT = os.getcwd()
SRC = os.path.join(ROOT, "client", "src")
SERVER = os.path.join(ROOT, "server")
for need in (SRC, os.path.join(SERVER, "routes", "products.js"), os.path.join(SERVER, "middleware", "auth.js")):
    if not os.path.exists(need):
        sys.exit("Run this from the project folder (the one containing client, admin and server).")

SEARCH_ROUTE = r'''const { Product } = require("../models/products.js");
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
'''

SEARCH_BOX = r'''import React, { useEffect, useState } from "react";
import { Link, useNavigate } from "react-router-dom";
import Button from "@mui/material/Button";
import ClickAwayListener from "@mui/material/ClickAwayListener";
import CircularProgress from "@mui/material/CircularProgress";
import { IoIosSearch } from "react-icons/io";
import { MdHistory } from "react-icons/md";

import { fetchDataFromApi } from "../../../utils/api";
import { inr } from "../../../utils/money";

const RECENT_KEY = "recentSearches";
const readRecent = () => {
  try {
    const saved = JSON.parse(localStorage.getItem(RECENT_KEY));
    return Array.isArray(saved) ? saved.slice(0, 5) : [];
  } catch (e) {
    return [];
  }
};

const SearchBox = (props) => {
  const [query, setQuery] = useState("");
  const [suggestions, setSuggestions] = useState([]);
  const [isOpen, setIsOpen] = useState(false);
  const [loading, setLoading] = useState(false);
  const [recent, setRecent] = useState(readRecent);

  const history = useNavigate();
  const text = query.trim();

  // Suggestions appear after a short pause in typing; answers that arrive late are ignored.
  useEffect(() => {
    if (text.length < 2) {
      setSuggestions([]);
      setLoading(false);
      return undefined;
    }
    let ignore = false;
    setLoading(true);
    const timer = setTimeout(() => {
      fetchDataFromApi(`/api/search?q=${encodeURIComponent(text)}&limit=6`).then((res) => {
        if (ignore) return;
        setSuggestions(Array.isArray(res) ? res : []);
        setLoading(false);
      });
    }, 300);
    return () => {
      ignore = true;
      clearTimeout(timer);
    };
  }, [text]);

  const saveRecent = (list) => {
    setRecent(list);
    try {
      localStorage.setItem(RECENT_KEY, JSON.stringify(list));
    } catch (e) {
      /* storage can be unavailable (private mode); recent searches are optional */
    }
  };

  const search = (term) => {
    const value = (term === undefined ? query : term).trim();
    if (!value) return;
    saveRecent([value, ...recent.filter((r) => r.toLowerCase() !== value.toLowerCase())].slice(0, 5));
    setQuery(value);
    setIsOpen(false);
    setSuggestions([]);
    if (props.closeSearch) props.closeSearch();
    history(`/search?q=${encodeURIComponent(value)}`);
  };

  const showRecent = isOpen && text === "" && recent.length > 0;
  const showResults = isOpen && text.length >= 2 && !loading;

  return (
    <ClickAwayListener onClickAway={() => setIsOpen(false)}>
      <div className="headerSearch ml-3 mr-3">
        <input
          type="text"
          placeholder="Search for products, brands and more..."
          aria-label="Search products"
          autoComplete="off"
          value={query}
          onChange={(e) => {
            setQuery(e.target.value);
            setIsOpen(true);
          }}
          onFocus={() => setIsOpen(true)}
          onKeyDown={(e) => {
            if (e.key === "Enter") search();
            if (e.key === "Escape") setIsOpen(false);
          }}
        />
        <Button onClick={() => search()} aria-label="Search">
          {loading ? <CircularProgress size={20} /> : <IoIosSearch />}
        </Button>

        {showRecent && (
          <div className="searchResults searchRecent">
            <div className="searchHeading">
              <span>Recent searches</span>
              <button type="button" onClick={() => saveRecent([])}>Clear</button>
            </div>
            {recent.map((term) => (
              <button type="button" key={term} className="recentItem" onClick={() => search(term)}>
                <MdHistory /> {term}
              </button>
            ))}
          </div>
        )}

        {showResults && (
          <div className="searchResults">
            {suggestions.length === 0 ? (
              <div className="searchEmpty">No matches for &ldquo;{text}&rdquo;. Try another keyword.</div>
            ) : (
              <>
                {suggestions.map((item) => (
                  <Link
                    key={item.id || item._id}
                    to={`/product/${item.id || item._id}`}
                    className="d-flex align-items-center result"
                    onClick={() => setIsOpen(false)}
                  >
                    <div className="img">
                      <img src={item?.images?.[0]} alt="" className="w-100" />
                    </div>
                    <div className="info ml-3">
                      <h4 className="mb-1">
                        {item?.name?.length > 55 ? item.name.slice(0, 55) + "..." : item?.name}
                      </h4>
                      <span>{inr(item?.price)}</span>
                    </div>
                  </Link>
                ))}
                <button type="button" className="searchAll" onClick={() => search()}>
                  See all results for &ldquo;{text}&rdquo;
                </button>
              </>
            )}
          </div>
        )}
      </div>
    </ClickAwayListener>
  );
};

export default SearchBox;
'''

SEARCH_PAGE = r'''import { useContext, useEffect, useState } from "react";
import { Link, useNavigate, useSearchParams } from "react-router-dom";
import Button from "@mui/material/Button";
import Pagination from "@mui/material/Pagination";
import CircularProgress from "@mui/material/CircularProgress";
import { IoIosMenu } from "react-icons/io";
import { CgMenuGridR } from "react-icons/cg";
import { TfiLayoutGrid4Alt } from "react-icons/tfi";
import { FaFilter } from "react-icons/fa";

import Sidebar from "../../Components/Sidebar";
import ProductItem from "../../Components/ProductItem";
import { MyContext } from "../../App";
import { fetchDataFromApi } from "../../utils/api";
import { inr } from "../../utils/money";

const SORTS = [
  ["relevance", "Best match"],
  ["price_asc", "Price: low to high"],
  ["price_desc", "Price: high to low"],
  ["rating", "Customer rating"],
  ["discount", "Biggest discount"],
  ["newest", "Newest first"],
];
const EMPTY_FILTERS = { minPrice: "", maxPrice: "", rating: 0, brands: [], inStock: false };
const EMPTY_DATA = { products: [], total: 0, totalPages: 1, brands: [], priceRange: null };

const SearchPage = () => {
  const [productView, setProductView] = useState("four");
  const [data, setData] = useState(EMPTY_DATA);
  const [isLoading, setIsLoading] = useState(true);
  const [sort, setSort] = useState("relevance");
  const [page, setPage] = useState(1);
  const [perPage, setPerPage] = useState(24);
  const [filters, setFilters] = useState(EMPTY_FILTERS);
  const [priceInput, setPriceInput] = useState({ min: "", max: "" });

  const history = useNavigate();
  const context = useContext(MyContext);
  const [params] = useSearchParams();
  const q = (params.get("q") || "").trim();

  // A new search term: start again from a clean slate.
  useEffect(() => {
    window.scrollTo(0, 0);
    setFilters(EMPTY_FILTERS);
    setPriceInput({ min: "", max: "" });
    setSort("relevance");
    setPage(1);
    context.setEnableFilterTab(false);
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [q]);

  useEffect(() => {
    const timer = setTimeout(() => {
      setFilters((f) =>
        f.minPrice === priceInput.min && f.maxPrice === priceInput.max
          ? f
          : { ...f, minPrice: priceInput.min, maxPrice: priceInput.max }
      );
      setPage(1);
    }, 600);
    return () => clearTimeout(timer);
  }, [priceInput]);

  useEffect(() => {
    if (!q) {
      setData(EMPTY_DATA);
      setIsLoading(false);
      return undefined;
    }
    let ignore = false;
    const query = new URLSearchParams({
      q,
      sort,
      page,
      perPage,
      location: localStorage.getItem("location") || "All",
    });
    if (filters.minPrice !== "") query.set("minPrice", filters.minPrice);
    if (filters.maxPrice !== "") query.set("maxPrice", filters.maxPrice);
    if (filters.rating > 0) query.set("rating", filters.rating);
    if (filters.brands.length) query.set("brands", filters.brands.join(","));
    if (filters.inStock) query.set("inStock", "1");

    setIsLoading(true);
    fetchDataFromApi(`/api/products/browse?${query.toString()}`).then((res) => {
      if (ignore) return;
      setData(res && Array.isArray(res.products) ? res : EMPTY_DATA);
      setIsLoading(false);
    });
    return () => {
      ignore = true;
    };
  }, [q, sort, page, perPage, filters]);

  const update = (patch) => {
    setFilters((f) => ({ ...f, ...patch }));
    setPage(1);
  };
  const toggleBrand = (name) =>
    update({
      brands: filters.brands.includes(name)
        ? filters.brands.filter((b) => b !== name)
        : [...filters.brands, name],
    });
  const clearAll = () => {
    setFilters(EMPTY_FILTERS);
    setPriceInput({ min: "", max: "" });
    setPage(1);
  };
  const hasFilters =
    filters.minPrice !== "" || filters.maxPrice !== "" || filters.rating > 0 || filters.brands.length > 0 || filters.inStock;

  const from = data.total === 0 ? 0 : (page - 1) * perPage + 1;
  const to = Math.min(page * perPage, data.total);
  const categories = Array.isArray(context.categoryData) ? context.categoryData.slice(0, 8) : [];

  return (
    <section className="product_Listing_Page pt-5">
      <div className="container">
        <div className="productListing d-flex">
          <Sidebar
            filterData={(subCatId) => {
              window.scrollTo({ top: 0, behavior: "smooth" });
              history(`/products/subCat/${subCatId}`);
            }}
            filterByPrice={() => {}}
            filterByRating={() => {}}
            isOpenFilter={context?.isOpenFilters}
          />

          <div className="content_right">
            <div className="listingHead">
              <div>
                <h2 className="listingTitle">{q ? <>Results for &ldquo;{q}&rdquo;</> : "Search"}</h2>
                <p className="listingCount">
                  {!q
                    ? "Type something in the search box above."
                    : isLoading
                    ? "Searching..."
                    : data.total === 0
                    ? "No products found"
                    : `Showing ${from}-${to} of ${data.total} products`}
                </p>
              </div>

              {q && (
                <div className="listingControls">
                  <label className="selectWrap">
                    <span>Sort by</span>
                    <select value={sort} onChange={(e) => { setSort(e.target.value); setPage(1); }}>
                      {SORTS.map(([value, label]) => (
                        <option key={value} value={value}>{label}</option>
                      ))}
                    </select>
                  </label>
                  <label className="selectWrap">
                    <span>Show</span>
                    <select value={perPage} onChange={(e) => { setPerPage(Number(e.target.value)); setPage(1); }}>
                      {[12, 24, 48].map((n) => (
                        <option key={n} value={n}>{n}</option>
                      ))}
                    </select>
                  </label>
                  <div className="d-flex align-items-center btnWrapper">
                    <Button className={productView === "one" ? "act" : ""} onClick={() => setProductView("one")}><IoIosMenu /></Button>
                    <Button className={productView === "three" ? "act" : ""} onClick={() => setProductView("three")}><CgMenuGridR /></Button>
                    <Button className={productView === "four" ? "act" : ""} onClick={() => setProductView("four")}><TfiLayoutGrid4Alt /></Button>
                  </div>
                </div>
              )}
            </div>

            {q && (data.total > 0 || hasFilters) && (
              <div className="filterBar">
                <div className="filterGroup">
                  <span className="filterLabel"><FaFilter /> Price</span>
                  <div className="priceInputs">
                    <input
                      type="number" min="0" inputMode="numeric"
                      placeholder={data.priceRange ? inr(data.priceRange.min) : "Min"}
                      value={priceInput.min}
                      onChange={(e) => setPriceInput((p) => ({ ...p, min: e.target.value }))}
                    />
                    <span>to</span>
                    <input
                      type="number" min="0" inputMode="numeric"
                      placeholder={data.priceRange ? inr(data.priceRange.max) : "Max"}
                      value={priceInput.max}
                      onChange={(e) => setPriceInput((p) => ({ ...p, max: e.target.value }))}
                    />
                  </div>
                </div>

                <div className="filterGroup">
                  <span className="filterLabel">Rating</span>
                  {[4, 3].map((r) => (
                    <button
                      type="button" key={r}
                      className={`chip ${filters.rating === r ? "active" : ""}`}
                      onClick={() => update({ rating: filters.rating === r ? 0 : r })}
                    >
                      {r}★ &amp; up
                    </button>
                  ))}
                  <label className={`chip ${filters.inStock ? "active" : ""}`}>
                    <input type="checkbox" checked={filters.inStock} onChange={(e) => update({ inStock: e.target.checked })} />
                    In stock
                  </label>
                </div>

                {data.brands.length > 1 && (
                  <div className="filterGroup brandGroup">
                    <span className="filterLabel">Brand</span>
                    {data.brands.slice(0, 14).map((b) => (
                      <button
                        type="button" key={b.name}
                        className={`chip ${filters.brands.includes(b.name) ? "active" : ""}`}
                        onClick={() => toggleBrand(b.name)}
                      >
                        {b.name} <small>({b.count})</small>
                      </button>
                    ))}
                  </div>
                )}

                {hasFilters && (
                  <button type="button" className="clearFilters" onClick={clearAll}>Clear all filters</button>
                )}
              </div>
            )}

            <div className="productListing">
              {isLoading ? (
                <div className="loading d-flex align-items-center justify-content-center">
                  <CircularProgress color="inherit" />
                </div>
              ) : data.products.length === 0 ? (
                <div className="emptyState">
                  <div className="emoji">🔍</div>
                  <h4>{q ? `We couldn't find anything for "${q}"` : "What are you looking for?"}</h4>
                  <p>
                    {hasFilters
                      ? "Try removing a filter or widening the price range."
                      : "Check the spelling, try a more general word, or browse a category."}
                  </p>
                  {hasFilters && <Button className="btn-blue btn-round" onClick={clearAll}>Clear all filters</Button>}
                  {!hasFilters && categories.length > 0 && (
                    <div className="suggestCats">
                      {categories.map((cat) => (
                        <Link key={cat.id || cat._id} to={`/products/category/${cat.id || cat._id}`} className="chip">
                          {cat.name}
                        </Link>
                      ))}
                    </div>
                  )}
                </div>
              ) : (
                data.products.map((item) => (
                  <ProductItem key={item._id || item.id} itemView={productView} item={item} />
                ))
              )}
            </div>

            {!isLoading && data.totalPages > 1 && (
              <div className="pagerWrap">
                <Pagination
                  count={data.totalPages}
                  page={page}
                  showFirstButton
                  showLastButton
                  onChange={(e, value) => {
                    setPage(value);
                    window.scrollTo({ top: 0, behavior: "smooth" });
                  }}
                />
              </div>
            )}
          </div>
        </div>
      </div>
    </section>
  );
};

export default SearchPage;
'''

MY_LIST_PAGE = r'''import { useContext, useEffect, useState } from "react";
import { Link, useNavigate } from "react-router-dom";
import Rating from "@mui/material/Rating";
import Button from "@mui/material/Button";
import CircularProgress from "@mui/material/CircularProgress";
import { IoIosClose } from "react-icons/io";
import { IoBagCheckOutline } from "react-icons/io5";

import { MyContext } from "../../App";
import { deleteData, fetchDataFromApi, postData } from "../../utils/api";
import { inr } from "../../utils/money";

const MyList = () => {
  const [items, setItems] = useState([]);
  const [loading, setLoading] = useState(true);
  const [busyId, setBusyId] = useState(null);

  const context = useContext(MyContext);
  const history = useNavigate();
  const user = JSON.parse(localStorage.getItem("user"));

  const load = () =>
    fetchDataFromApi(`/api/my-list?userId=${user?.userId}`).then((res) => {
      setItems(Array.isArray(res) ? res : []);
      setLoading(false);
    });

  useEffect(() => {
    window.scrollTo(0, 0);
    if (!localStorage.getItem("token")) {
      history("/signIn");
      return;
    }
    load();
    context.setEnableFilterTab(false);
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, []);

  const notify = (msg, error = false) => context.setAlertBox({ open: true, error, msg });
  const idOf = (item) => item.id || item._id;

  const remove = async (item, silent = false) => {
    setBusyId(idOf(item));
    await deleteData(`/api/my-list/${idOf(item)}`).catch(() => null);
    if (!silent) notify("Removed from your wishlist");
    await load();
    setBusyId(null);
  };

  // Uses the product's current price and stock (not the saved copy), then removes it from the list.
  const moveToCart = async (item) => {
    setBusyId(idOf(item));
    const product = await fetchDataFromApi(`/api/products/${item.productId}`);
    if (!product || !(product.id || product._id)) {
      notify("This product is no longer available", true);
      setBusyId(null);
      return;
    }
    if (product.countInStock < 1) {
      notify("Sorry, this product is out of stock", true);
      setBusyId(null);
      return;
    }
    const res = await postData("/api/cart/add", {
      productTitle: product.name,
      image: product.images?.[0],
      rating: product.rating,
      price: product.price,
      quantity: 1,
      subTotal: product.price,
      productId: product.id || product._id,
      countInStock: product.countInStock,
      userId: user?.userId,
    });
    if (res && res.status === false) {
      notify(res.msg || "Could not add to cart", true);
      setBusyId(null);
      return;
    }
    if (context.getCartData) context.getCartData();
    notify("Moved to your cart");
    await remove(item, true);
  };

  return (
    <section className="section wishlistPage">
      <div className="container">
        <h2 className="hd mb-1">My Wishlist</h2>
        <p className="ordersSub">
          {items.length === 0 ? "Save products you love and come back to them later." : `${items.length} saved ${items.length === 1 ? "product" : "products"}`}
        </p>

        {loading ? (
          <div className="ordersLoading"><CircularProgress color="inherit" /></div>
        ) : items.length === 0 ? (
          <div className="emptyState">
            <div className="emoji">♡</div>
            <h4>Your wishlist is empty</h4>
            <p>Tap the heart on any product to save it here.</p>
            <Link to="/"><Button className="btn-blue btn-lg btn-big btn-round">Browse products</Button></Link>
          </div>
        ) : (
          <div className="wishGrid">
            {items.map((item) => (
              <div className={`wishCard ${busyId === idOf(item) ? "busy" : ""}`} key={idOf(item)}>
                <button type="button" className="wishRemove" aria-label="Remove from wishlist" onClick={() => remove(item)}>
                  <IoIosClose />
                </button>
                <Link to={`/product/${item.productId}`} className="wishImg">
                  <img src={item.image} alt={item.productTitle} />
                </Link>
                <div className="wishBody">
                  <Link to={`/product/${item.productId}`}>
                    <h6>{item.productTitle}</h6>
                  </Link>
                  <Rating name="read-only" value={Number(item.rating) || 0} readOnly size="small" precision={0.5} />
                  <div className="wishPrice">{inr(item.price)}</div>
                  <Button className="btn-blue btn-round wishMove" disabled={busyId === idOf(item)} onClick={() => moveToCart(item)}>
                    <IoBagCheckOutline /> &nbsp; Move to cart
                  </Button>
                </div>
              </div>
            ))}
          </div>
        )}
      </div>
    </section>
  );
};

export default MyList;
'''

SEARCH_CSS = r'''/* Search box, search results and wishlist. Loaded after theme-listing.css. Delete this file and its import to undo. */

/* ---- header search suggestions ---- */
.headerSearch .searchResults { position: absolute; left: 0; right: 0; top: calc(100% + 8px); background: #fff; z-index: 120; max-height: 440px; overflow-y: auto; padding: 6px; }
.headerSearch .searchResults .result { display: flex; border-radius: 10px; padding: 8px; color: var(--text); text-decoration: none; transition: background 0.15s; }
.headerSearch .searchResults .result:hover { background: #fff7ed; }
.headerSearch .searchResults .result .img { width: 52px; height: 52px; flex-shrink: 0; border-radius: 8px; overflow: hidden; background: #f1f5f9; }
.headerSearch .searchResults .result .img img { width: 100%; height: 100%; object-fit: cover; }
.headerSearch .searchResults .result h4 { font-size: 14px; font-weight: 600; margin: 0; line-height: 1.3; }
.headerSearch .searchResults .result span { font-weight: 800; color: var(--brand); font-size: 13px; }
.searchAll { width: 100%; border: none; background: #f8fafc; color: var(--accent-dark); font-weight: 700; font-size: 13px; padding: 11px; border-radius: 10px; margin-top: 4px; cursor: pointer; }
.searchAll:hover { background: #fff7ed; }
.searchEmpty { padding: 16px; color: var(--muted); font-size: 14px; text-align: center; }
.searchHeading { display: flex; justify-content: space-between; align-items: center; padding: 8px 10px 4px; font-size: 11px; font-weight: 700; letter-spacing: 0.06em; text-transform: uppercase; color: var(--muted); }
.searchHeading button { border: none; background: none; color: var(--accent-dark); font-weight: 700; cursor: pointer; font-size: 12px; }
.recentItem { display: flex; align-items: center; gap: 10px; width: 100%; border: none; background: none; text-align: left; padding: 9px 10px; border-radius: 10px; font-size: 14px; color: var(--text); cursor: pointer; }
.recentItem:hover { background: #fff7ed; }
.recentItem svg { color: var(--muted); }
.suggestCats { display: flex; flex-wrap: wrap; gap: 8px; justify-content: center; margin-top: 4px; }
.suggestCats .chip { text-decoration: none; }

/* ---- wishlist ---- */
.wishGrid { display: grid; grid-template-columns: repeat(auto-fill, minmax(230px, 1fr)); gap: 18px; }
.wishCard { position: relative; background: #fff; border: 1px solid var(--border); border-radius: 18px; overflow: hidden; box-shadow: var(--shadow-sm); transition: transform 0.35s var(--ease), box-shadow 0.35s; animation: fadeUp 0.5s var(--ease) backwards; }
.wishCard:hover { transform: translateY(-6px); box-shadow: var(--shadow-lg); }
.wishCard.busy { opacity: 0.55; pointer-events: none; }
.wishImg { display: block; aspect-ratio: 1 / 1; background: #f1f5f9; overflow: hidden; }
.wishImg img { width: 100%; height: 100%; object-fit: cover; transition: transform 0.5s var(--ease); }
.wishCard:hover .wishImg img { transform: scale(1.06); }
.wishRemove { position: absolute; top: 10px; right: 10px; width: 34px; height: 34px; border-radius: 50%; border: none; background: rgba(255, 255, 255, 0.95); box-shadow: var(--shadow-sm); display: flex; align-items: center; justify-content: center; cursor: pointer; font-size: 26px; color: var(--muted); z-index: 2; }
.wishRemove:hover { color: #dc2626; transform: rotate(90deg); }
.wishBody { padding: 14px 16px 16px; }
.wishBody h6 { font-size: 14px; font-weight: 600; line-height: 1.35; color: var(--text); margin: 0 0 6px; display: -webkit-box; -webkit-line-clamp: 2; -webkit-box-orient: vertical; overflow: hidden; min-height: 2.7em; }
.wishPrice { font-size: 20px; font-weight: 800; color: var(--brand); margin: 6px 0 12px; }
.wishMove { width: 100%; }
'''

def read(p):
    s = open(p, newline="").read()
    return s, "\r\n" in s, s.replace("\r\n", "\n")

def write(p, t, crlf=False):
    open(p, "w", newline="").write(t.replace("\n", "\r\n") if crlf else t)

def backup(p):
    if os.path.exists(p) and not os.path.exists(p + ".bak"):
        shutil.copy(p, p + ".bak")

# ------------------------------------------------------------------ server
print("Server")
# 1. cart / wishlist lookups lost their ?productId= filter (made every product look "already saved")
p = os.path.join(SERVER, "middleware", "auth.js")
s, crlf, t = read(p)
old = """                // Replace any client-supplied filter: users only ever list their own documents.
                req.query = { [field]: req.auth.id };
                return next();"""
new = """                // Keep plain filters such as ?productId=... (the storefront asks "is this already in my
                // list?"), but always force the owner so users only ever see their own documents.
                const safe = {};
                for (const [key, value] of Object.entries(req.query)) {
                    if (typeof value === 'string' && !key.startsWith('$')) safe[key] = value;
                }
                req.query = { ...safe, [field]: req.auth.id };
                return next();"""
if "const safe = {};" in t:
    print("  unchanged: middleware/auth.js (wishlist fix already applied)")
elif old in t:
    write(p, t.replace(old, new, 1), crlf); print("  fixed: middleware/auth.js - wishlist/cart product filter")
else:
    print("  WARNING: middleware/auth.js is different from expected; wishlist fix NOT applied")

# 2. text search inside /browse
p = os.path.join(SERVER, "routes", "products.js")
s, crlf, t = read(p)
anchor = '''    if (location && !["All", "null", "undefined"].includes(location)) base["location.value"] = location;
'''
add = '''
    // Text search (used by the search results page): every word must match the name, brand or category.
    const words = str(req.query.q).split(/\\s+/).filter(Boolean).slice(0, 6);
    if (words.length) {
      base.$and = words.map((word) => {
        const rx = new RegExp(word.slice(0, 30).replace(/[.*+?^${}()|[\\]\\\\]/g, "\\\\$&"), "i");
        return { $or: [{ name: rx }, { brand: rx }, { catName: rx }, { subCatName: rx }] };
      });
    }
'''
if "Text search (used by the search results page)" in t:
    print("  unchanged: routes/products.js (text search already present)")
elif 'router.get("/browse"' not in t:
    sys.exit("routes/products.js has no /browse route yet. Run improve_listing_orders.py first, then this script.")
elif anchor in t:
    write(p, t.replace(anchor, anchor + add, 1), crlf); print("  added: routes/products.js - text search in /browse")
else:
    sys.exit("routes/products.js: could not find where to add the text search")

# 3. header suggestions endpoint
p = os.path.join(SERVER, "routes", "search.js")
if os.path.exists(p):
    s, crlf, t = read(p)
    if t.strip() == SEARCH_ROUTE.strip():
        print("  unchanged: routes/search.js")
    else:
        backup(p); write(p, SEARCH_ROUTE); print("  rebuilt: routes/search.js (escaped, capped, word-by-word)")
else:
    write(p, SEARCH_ROUTE); print("  wrote: routes/search.js")

# ------------------------------------------------------------------ storefront
print("Storefront")
money = os.path.join(SRC, "utils", "money.js")
if not os.path.exists(money):
    os.makedirs(os.path.dirname(money), exist_ok=True)
    write(money, '''export const inr = (value) => "₹" + Number(value || 0).toLocaleString("en-IN");
''')
    print("  wrote: utils/money.js")

for rel, new in (("Components/Header/SearchBox/index.js", SEARCH_BOX), ("Pages/Search/index.js", SEARCH_PAGE), ("Pages/MyList/index.js", MY_LIST_PAGE)):
    path = os.path.join(SRC, rel)
    os.makedirs(os.path.dirname(path), exist_ok=True)
    if os.path.exists(path):
        s, crlf, t = read(path)
        if t.strip() == new.strip():
            print("  unchanged:", rel); continue
        backup(path)
    write(path, new); print("  rebuilt:", rel)

write(os.path.join(SRC, "theme-search.css"), SEARCH_CSS)
print("  wrote: theme-search.css")
idx = os.path.join(SRC, "index.js")
s, crlf, t = read(idx)
if "theme-search.css" not in t:
    for name in ("theme-listing.css", "theme-pages.css", "theme.css"):
        m = re.search(r"import ['\"]\./" + re.escape(name) + r"['\"];\n", t)
        if m:
            t = t[:m.end()] + "import './theme-search.css';\n" + t[m.end():]
            break
    else:
        t = t.replace("import App from './App';", "import App from './App';\nimport './theme-search.css';", 1)
    write(idx, t, crlf); print("  updated: index.js")
print("\nDone.")
