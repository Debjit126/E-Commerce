import { useEffect, useState } from "react";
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
