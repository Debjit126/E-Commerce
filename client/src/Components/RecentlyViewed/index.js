import { useEffect, useState } from "react";
import ProductItem from "../ProductItem";
import { fetchDataFromApi } from "../../utils/api";
import { clearRecent, readRecent, saveRecent, slimProduct } from "../../utils/recent";

// A strip of the products this visitor looked at lately. `excludeId` hides the product being viewed.
const RecentlyViewed = ({ excludeId }) => {
  const [items, setItems] = useState(() => readRecent());

  // Show what is saved straight away, then refresh price/stock and drop products that were deleted.
  useEffect(() => {
    let ignore = false;
    const stored = readRecent();
    setItems(stored);
    if (stored.length === 0) return undefined;

    Promise.all(stored.slice(0, 10).map((p) => fetchDataFromApi(`/api/products/${p.id}`))).then((results) => {
      if (ignore) return;
      const live = results.filter((r) => r && !Array.isArray(r) && r.id);
      // If nothing came back (offline, server asleep) keep what we have instead of wiping the list.
      if (live.length === 0) return;
      setItems(live);
      saveRecent(live.map(slimProduct));
    });
    return () => {
      ignore = true;
    };
  }, []);

  const shown = items.filter((p) => p.id !== excludeId);
  if (shown.length === 0) return null;

  return (
    <section className="recentlyViewed">
      <div className="d-flex align-items-center mb-2">
        <div className="info">
          <h3 className="mb-0 hd">Recently viewed</h3>
          <p className="text-light text-sml mb-0">Pick up where you left off.</p>
        </div>
        <button
          type="button"
          className="clearRecent ml-auto"
          onClick={() => {
            clearRecent();
            setItems([]);
          }}
        >
          Clear
        </button>
      </div>
      <div className="product_row productRow2 w-100 d-flex productScroller ml-0 mr-0">
        {shown.map((item) => (
          <ProductItem key={item.id} item={item} />
        ))}
      </div>
    </section>
  );
};

export default RecentlyViewed;
