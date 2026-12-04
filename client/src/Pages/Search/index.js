import { useContext, useEffect, useState } from "react";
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
