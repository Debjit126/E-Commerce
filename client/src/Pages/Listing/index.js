import { SITE } from "../../siteConfig";
import { useContext, useEffect, useState } from "react";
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

  // Name the browser tab after the category.
  useEffect(() => {
    const first = data.products[0];
    const name = first ? (kind === "subCatId" ? first.subCatName : first.catName) : "";
    document.title = `${name || "Products"} | ${SITE.name}`;
  }, [data.products, kind]);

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
