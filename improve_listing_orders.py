#!/usr/bin/env python3
"""Rebuilds the product listing page (sorting, price/rating/brand/stock filters, pagination) and the
Orders page (order cards with a progress tracker), and adds the server endpoint the listing uses.
Usage (from the project folder):  python3 improve_listing_orders.py
Safe to run twice. The old page files are saved next to the new ones as index.js.bak."""
import os, re, shutil, sys

ROOT = os.getcwd()
SRC = os.path.join(ROOT, "client", "src")
PRODUCTS_ROUTE = os.path.join(ROOT, "server", "routes", "products.js")
if not os.path.isdir(SRC) or not os.path.exists(PRODUCTS_ROUTE):
    sys.exit("Run this from the project folder (the one containing client, admin and server).")

BROWSE_ROUTE = r'''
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
'''

LISTING_PAGE = r'''import { useContext, useEffect, useState } from "react";
import { useLocation, useNavigate, useParams } from "react-router-dom";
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
  ["relevance", "Featured"],
  ["price_asc", "Price: low to high"],
  ["price_desc", "Price: high to low"],
  ["rating", "Customer rating"],
  ["discount", "Biggest discount"],
  ["newest", "Newest first"],
];
const EMPTY_FILTERS = { minPrice: "", maxPrice: "", rating: 0, brands: [], inStock: false };
const EMPTY_DATA = { products: [], total: 0, totalPages: 1, brands: [], priceRange: null };

const Listing = () => {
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
  const { id } = useParams();
  const { pathname } = useLocation();
  const kind = pathname.includes("/subCat/") ? "subCatId" : "catId";

  // A new category: start again from a clean slate.
  useEffect(() => {
    window.scrollTo(0, 0);
    setFilters(EMPTY_FILTERS);
    setPriceInput({ min: "", max: "" });
    setSort("relevance");
    setPage(1);
    context.setEnableFilterTab(true);
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [id, kind]);

  // Price boxes: wait for the shopper to stop typing before filtering.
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

  // Load products whenever anything changes.
  useEffect(() => {
    let ignore = false;
    const params = new URLSearchParams({
      [kind]: id,
      sort,
      page,
      perPage,
      location: localStorage.getItem("location") || "All",
    });
    if (filters.minPrice !== "") params.set("minPrice", filters.minPrice);
    if (filters.maxPrice !== "") params.set("maxPrice", filters.maxPrice);
    if (filters.rating > 0) params.set("rating", filters.rating);
    if (filters.brands.length) params.set("brands", filters.brands.join(","));
    if (filters.inStock) params.set("inStock", "1");

    setIsLoading(true);
    fetchDataFromApi(`/api/products/browse?${params.toString()}`).then((res) => {
      if (ignore) return;
      setData(res && Array.isArray(res.products) ? res : EMPTY_DATA);
      setIsLoading(false);
    });
    return () => {
      ignore = true;
    };
  }, [id, kind, sort, page, perPage, filters]);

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

  return (
    <section className="product_Listing_Page pt-5">
      <div className="container">
        <div className="productListing d-flex">
          <Sidebar
            filterData={(subCatId) => {
              window.scrollTo({ top: 0, behavior: "smooth" });
              history(`/products/subCat/${subCatId}`);
            }}
            // Price and rating are handled by the filter bar, so the sidebar's own are switched off.
            filterByPrice={() => {}}
            filterByRating={() => {}}
            isOpenFilter={context?.isOpenFilters}
          />

          <div className="content_right">
            <div className="listingHead">
              <div>
                <h2 className="listingTitle">{data.products[0]?.subCatName || data.products[0]?.catName || "Products"}</h2>
                <p className="listingCount">
                  {isLoading ? "Loading..." : data.total === 0 ? "No products found" : `Showing ${from}-${to} of ${data.total} products`}
                </p>
              </div>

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
            </div>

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

            <div className="productListing">
              {isLoading ? (
                <div className="loading d-flex align-items-center justify-content-center">
                  <CircularProgress color="inherit" />
                </div>
              ) : data.products.length === 0 ? (
                <div className="emptyState">
                  <div className="emoji">🔍</div>
                  <h4>No products match your filters</h4>
                  <p>Try removing a filter or widening the price range.</p>
                  {hasFilters && <Button className="btn-blue btn-round" onClick={clearAll}>Clear all filters</Button>}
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

export default Listing;
'''

ORDERS_PAGE = r'''import React, { useContext, useEffect, useState } from "react";
import { Link, useNavigate } from "react-router-dom";
import Dialog from "@mui/material/Dialog";
import Button from "@mui/material/Button";
import CircularProgress from "@mui/material/CircularProgress";
import { MdClose } from "react-icons/md";

import { fetchDataFromApi } from "../../utils/api";
import { MyContext } from "../../App";
import { inr } from "../../utils/money";

const STAGES = ["Order placed", "Confirmed", "Shipped", "Delivered"];
const STAGE_OF = { pending: 0, confirm: 1, processing: 1, shipped: 2, delivered: 3 };
const formatDate = (value) =>
  value ? new Date(value).toLocaleDateString("en-IN", { day: "numeric", month: "short", year: "numeric" }) : "";

const OrderCard = ({ order, onView }) => {
  const items = order?.products || [];
  const stage = STAGE_OF[order?.status] ?? 0;
  const delivered = order?.status === "delivered";

  return (
    <div className="orderCard">
      <div className="orderCardHead">
        <div><small>ORDER PLACED</small><b>{formatDate(order?.date)}</b></div>
        <div><small>TOTAL</small><b>{inr(order?.amount)}</b></div>
        <div className="shipTo"><small>SHIP TO</small><b>{order?.name}</b></div>
        <div className="orderNo"><small>ORDER #</small><b>{String(order?.id || order?._id || "").slice(-8).toUpperCase()}</b></div>
      </div>

      <div className="orderCardBody">
        {order?.status === "cancelled" ? (
          <div className="orderNotice danger">This order was cancelled.</div>
        ) : order?.status === "stock_issue" ? (
          <div className="orderNotice warn">We received your payment and are checking stock. We will contact you shortly.</div>
        ) : (
          <ol className="orderTrack">
            {STAGES.map((label, i) => (
              <li key={label} className={delivered || i < stage ? "done" : i === stage ? "active" : ""}>{label}</li>
            ))}
          </ol>
        )}

        <div className="orderItems">
          {items.slice(0, 4).map((item, i) => (
            <Link key={i} to={`/product/${item.productId}`} className="orderItem">
              <img src={item.image} alt={item.productTitle} />
              <span>{item.productTitle}</span>
              <small>Qty {item.quantity}</small>
            </Link>
          ))}
          {items.length > 4 && <span className="moreItems">+{items.length - 4} more</span>}
        </div>

        <div className="orderActions">
          <Button className="btn-blue btn-round" onClick={onView}>View details</Button>
        </div>
      </div>
    </div>
  );
};

const Orders = () => {
  const [orders, setOrders] = useState([]);
  const [loading, setLoading] = useState(true);
  const [selected, setSelected] = useState(null);

  const context = useContext(MyContext);
  const history = useNavigate();

  useEffect(() => {
    window.scrollTo(0, 0);

    const token = localStorage.getItem("token");
    if (!token) {
      history("/signIn");
      return;
    }

    const user = JSON.parse(localStorage.getItem("user"));
    fetchDataFromApi(`/api/orders?userid=${user?.userId}`).then((res) => {
      setOrders(Array.isArray(res) ? res : []);
      setLoading(false);
    });

    context.setEnableFilterTab(false);
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, []);

  return (
    <>
      <section className="section ordersPage">
        <div className="container">
          <h2 className="hd">My Orders</h2>
          <p className="ordersSub">Track, review and revisit everything you have bought.</p>

          {loading ? (
            <div className="ordersLoading"><CircularProgress color="inherit" /></div>
          ) : orders.length === 0 ? (
            <div className="emptyState">
              <div className="emoji">📦</div>
              <h4>No orders yet</h4>
              <p>When you place an order, you can follow it here.</p>
              <Link to="/"><Button className="btn-blue btn-lg btn-big btn-round">Start shopping</Button></Link>
            </div>
          ) : (
            orders.map((order) => (
              <OrderCard key={order.id || order._id} order={order} onView={() => setSelected(order)} />
            ))
          )}
        </div>
      </section>

      <Dialog open={Boolean(selected)} onClose={() => setSelected(null)} className="productModal" maxWidth="md" fullWidth>
        <Button className="close_" onClick={() => setSelected(null)}><MdClose /></Button>
        <h4 className="mb-1 font-weight-bold pr-5 mb-3">
          Order #{String(selected?.id || selected?._id || "").slice(-8).toUpperCase()}
        </h4>

        <div className="orderDetailMeta">
          <div><small>Status</small><b className="text-capitalize">{(selected?.status || "").replace("_", " ")}</b></div>
          <div><small>Placed on</small><b>{formatDate(selected?.date)}</b></div>
          <div><small>Total paid</small><b>{inr(selected?.amount)}</b></div>
          <div><small>Payment ID</small><b className="breakAll">{selected?.paymentId}</b></div>
        </div>

        <div className="orderDetailMeta">
          <div className="wide">
            <small>Delivering to</small>
            <b>{selected?.name}, {selected?.phoneNumber}</b>
            <span>{selected?.address} - {selected?.pincode}</span>
          </div>
        </div>

        <div className="table-responsive orderTable">
          <table className="table">
            <thead>
              <tr><th>Item</th><th>Qty</th><th>Price</th><th>Subtotal</th></tr>
            </thead>
            <tbody>
              {(selected?.products || []).map((item, i) => (
                <tr key={i}>
                  <td>
                    <Link to={`/product/${item.productId}`} onClick={() => setSelected(null)} className="orderItemRow">
                      <img src={item.image} alt={item.productTitle} />
                      <span>{item.productTitle}</span>
                    </Link>
                  </td>
                  <td>{item.quantity}</td>
                  <td>{inr(item.price)}</td>
                  <td>{inr(item.subTotal)}</td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      </Dialog>
    </>
  );
};

export default Orders;
'''

LISTING_CSS = r'''/* Orders page and product listing page. Loaded after theme-pages.css. Delete this file and its import to undo. */

/* ---- listing: header, sort, filters ---- */
.listingHead { display: flex; align-items: flex-end; justify-content: space-between; flex-wrap: wrap; gap: 12px; margin-bottom: 14px; }
.listingTitle { font-size: 24px; font-weight: 800; margin: 0; text-transform: capitalize; }
.listingCount { margin: 2px 0 0; color: var(--muted); font-size: 14px; }
.listingControls { display: flex; align-items: center; gap: 12px; flex-wrap: wrap; }
.selectWrap { display: flex; align-items: center; gap: 8px; font-size: 13px; color: var(--muted); }
.selectWrap select { border: 1.5px solid var(--border); background: #fff; border-radius: 10px; padding: 8px 12px; font-weight: 600; color: var(--text); cursor: pointer; transition: border-color 0.2s, box-shadow 0.2s; }
.selectWrap select:focus { outline: none; border-color: var(--accent); box-shadow: 0 0 0 4px rgba(245, 158, 11, 0.18); }
.filterBar { background: #fff; border: 1px solid var(--border); border-radius: 16px; padding: 14px 16px; margin-bottom: 18px; display: flex; flex-wrap: wrap; gap: 14px 24px; align-items: center; box-shadow: var(--shadow-sm); }
.filterGroup { display: flex; align-items: center; flex-wrap: wrap; gap: 8px; }
.brandGroup { flex-basis: 100%; }
.filterLabel { font-size: 12px; font-weight: 700; letter-spacing: 0.06em; text-transform: uppercase; color: var(--muted); display: inline-flex; align-items: center; gap: 6px; margin-right: 2px; }
.priceInputs { display: flex; align-items: center; gap: 8px; color: var(--muted); font-size: 13px; }
.priceInputs input { width: 110px; border: 1.5px solid var(--border); border-radius: 10px; padding: 7px 10px; font-weight: 600; transition: border-color 0.2s, box-shadow 0.2s; }
.priceInputs input:focus { outline: none; border-color: var(--accent); box-shadow: 0 0 0 4px rgba(245, 158, 11, 0.18); }
.chip { display: inline-flex; align-items: center; gap: 6px; border: 1.5px solid var(--border); background: #f8fafc; color: var(--text); border-radius: 999px; padding: 6px 14px; font-size: 13px; font-weight: 600; cursor: pointer; user-select: none; transition: all 0.2s var(--ease); }
.chip small { color: var(--muted); font-weight: 500; }
.chip:hover { border-color: var(--accent); transform: translateY(-1px); }
.chip.active { background: var(--brand); border-color: var(--brand); color: #fff; }
.chip.active small { color: #cbd5e1; }
.chip input { accent-color: var(--accent); }
.clearFilters { margin-left: auto; background: none; border: none; color: var(--accent-dark); font-weight: 700; font-size: 13px; cursor: pointer; text-decoration: underline; }
.pagerWrap { display: flex; justify-content: center; margin: 28px 0 8px; }
.pagerWrap .Mui-selected { background: var(--brand) !important; color: #fff !important; }
/* the sidebar's own price and rating boxes are replaced by the filter bar above the products */
.sidebar .filterBox:has(.priceRange), .sidebar .filterBox:has(li.cursor) { display: none; }

/* ---- shared empty state ---- */
.emptyState { text-align: center; padding: 56px 16px; background: #fff; border: 1px dashed var(--border); border-radius: 18px; width: 100%; animation: fadeUp 0.5s var(--ease) both; }
.emptyState .emoji { font-size: 46px; margin-bottom: 8px; }
.emptyState h4 { font-weight: 800; margin-bottom: 4px; }
.emptyState p { color: var(--muted); margin-bottom: 16px; }

/* ---- orders ---- */
.ordersPage .ordersSub { color: var(--muted); margin: -6px 0 22px; }
.ordersLoading { display: flex; justify-content: center; padding: 60px 0; }
.orderCard { background: #fff; border: 1px solid var(--border); border-radius: 18px; margin-bottom: 18px; overflow: hidden; box-shadow: var(--shadow-sm); transition: box-shadow 0.3s, transform 0.3s var(--ease); animation: fadeUp 0.5s var(--ease) backwards; }
.orderCard:hover { box-shadow: var(--shadow-lg); transform: translateY(-3px); }
.orderCardHead { display: flex; flex-wrap: wrap; gap: 14px 40px; background: #f8fafc; border-bottom: 1px solid var(--border); padding: 14px 20px; }
.orderCardHead > div { display: flex; flex-direction: column; font-size: 14px; }
.orderCardHead small, .orderDetailMeta small { font-size: 11px; font-weight: 700; letter-spacing: 0.06em; color: var(--muted); }
.orderCardHead .orderNo { margin-left: auto; text-align: right; }
.orderCardBody { padding: 18px 20px; }
.orderTrack { display: flex; list-style: none; padding: 0; margin: 0 0 20px; counter-reset: stage; }
.orderTrack li { flex: 1; text-align: center; position: relative; padding-top: 34px; font-size: 12px; font-weight: 600; color: var(--muted); }
.orderTrack li::before { counter-increment: stage; content: counter(stage); position: absolute; top: 0; left: 50%; transform: translateX(-50%); width: 26px; height: 26px; border-radius: 50%; background: #e2e8f0; display: flex; align-items: center; justify-content: center; font-weight: 700; z-index: 1; }
.orderTrack li::after { content: ""; position: absolute; top: 12px; left: calc(50% + 20px); right: calc(-50% + 20px); height: 2px; background: #e2e8f0; }
.orderTrack li:last-child::after { display: none; }
.orderTrack li.done { color: var(--text); }
.orderTrack li.done::before { content: "✓"; background: #16a34a; color: #fff; }
.orderTrack li.done::after { background: #16a34a; }
.orderTrack li.active { color: var(--text); }
.orderTrack li.active::before { background: var(--accent); color: #111827; box-shadow: 0 0 0 5px rgba(245, 158, 11, 0.2); }
.orderNotice { border-radius: 12px; padding: 12px 14px; margin-bottom: 18px; font-weight: 600; font-size: 14px; }
.orderNotice.danger { background: #fee2e2; color: #991b1b; }
.orderNotice.warn { background: #fef3c7; color: #92400e; }
.orderItems { display: flex; flex-wrap: wrap; gap: 12px; align-items: center; }
.orderItem { display: flex; align-items: center; gap: 10px; width: 260px; max-width: 100%; border: 1px solid var(--border); border-radius: 12px; padding: 8px; color: var(--text); transition: border-color 0.2s, background 0.2s; }
.orderItem:hover { border-color: var(--accent); background: #fffbeb; }
.orderItem img { width: 54px; height: 54px; object-fit: cover; border-radius: 8px; background: #f1f5f9; flex-shrink: 0; }
.orderItem span { font-size: 13px; font-weight: 600; line-height: 1.3; display: -webkit-box; -webkit-line-clamp: 2; -webkit-box-orient: vertical; overflow: hidden; flex: 1; }
.orderItem small { color: var(--muted); white-space: nowrap; }
.moreItems { font-weight: 700; color: var(--muted); }
.orderActions { margin-top: 16px; display: flex; justify-content: flex-end; }
.orderDetailMeta { display: flex; flex-wrap: wrap; gap: 12px 36px; margin-bottom: 16px; }
.orderDetailMeta > div { display: flex; flex-direction: column; font-size: 14px; }
.orderDetailMeta .wide { flex-basis: 100%; }
.breakAll { word-break: break-all; }
.orderItemRow { display: flex; align-items: center; gap: 10px; color: var(--text); }
.orderItemRow img { width: 44px; height: 44px; object-fit: cover; border-radius: 8px; background: #f1f5f9; }
@media (max-width: 600px) { .orderCardHead .orderNo { margin-left: 0; text-align: left; } .orderItem { width: 100%; } }
'''

MONEY = r'''// Indian-rupee formatting used across the storefront, e.g. 79900 -> "₹79,900".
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

def read(p):
    s = open(p, newline="").read()
    return s, "\r\n" in s, s.replace("\r\n", "\n")

def write(p, t, crlf=False):
    open(p, "w", newline="").write(t.replace("\n", "\r\n") if crlf else t)

# 1. shared money helper (the product page script creates it too)
money = os.path.join(SRC, "utils", "money.js")
if not os.path.exists(money):
    os.makedirs(os.path.dirname(money), exist_ok=True)
    write(money, MONEY)
    print("wrote: client/src/utils/money.js")

# 2. server: the /browse endpoint
s, crlf, t = read(PRODUCTS_ROUTE)
if 'router.get("/browse"' in t:
    print("server: /browse already present")
else:
    anchor = "const router = express.Router();\n"
    if anchor not in t:
        sys.exit("server/routes/products.js: could not find where to add the route")
    pos = t.index(anchor) + len(anchor)
    # keep it after the location normaliser from the earlier fix, if that is present
    m = t.find("  next();\n});\n", pos)
    if m != -1 and m - pos < 600:
        pos = m + len("  next();\n});\n")
    write(PRODUCTS_ROUTE, t[:pos] + BROWSE_ROUTE + t[pos:], crlf)
    print("server: added GET /api/products/browse")

# 3. pages (old versions are kept as .bak)
for rel, new in (("Pages/Listing/index.js", LISTING_PAGE), ("Pages/Orders/index.js", ORDERS_PAGE)):
    path = os.path.join(SRC, rel)
    if os.path.exists(path):
        s, crlf, t = read(path)
        if t.strip() == new.strip():
            print("unchanged:", rel); continue
        if not os.path.exists(path + ".bak"):
            shutil.copy(path, path + ".bak")
    write(path, new)
    print("rebuilt:", rel)

# 4. styles
write(os.path.join(SRC, "theme-listing.css"), LISTING_CSS)
print("wrote: client/src/theme-listing.css")
idx = os.path.join(SRC, "index.js")
s, crlf, t = read(idx)
if "theme-listing.css" not in t:
    for anchor in ("theme-pages.css", "theme.css"):
        m = re.search(r"import ['\"]\./" + re.escape(anchor) + r"['\"];\n", t)
        if m:
            t = t[:m.end()] + "import './theme-listing.css';\n" + t[m.end():]
            break
    else:
        t = t.replace("import App from './App';", "import App from './App';\nimport './theme-listing.css';", 1)
    write(idx, t, crlf)
    print("updated: client/src/index.js")
print("\nDone.")
