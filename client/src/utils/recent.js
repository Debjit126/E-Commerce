// "Recently viewed" is remembered in this browser only (nothing is sent to the server).
const KEY = "recentlyViewed";
const MAX = 12;

export const slimProduct = (p) => ({
  id: p.id,
  name: p.name,
  images: (p.images || []).slice(0, 2),
  price: p.price,
  oldPrice: p.oldPrice,
  rating: p.rating,
  discount: p.discount,
  countInStock: p.countInStock,
  brand: p.brand,
  catName: p.catName,
  subCatName: p.subCatName,
});

export const readRecent = () => {
  try {
    const saved = JSON.parse(localStorage.getItem(KEY));
    return Array.isArray(saved) ? saved.filter((p) => p && p.id) : [];
  } catch (e) {
    return [];
  }
};

export const saveRecent = (list) => {
  try {
    localStorage.setItem(KEY, JSON.stringify(list));
  } catch (e) {
    /* storage can be unavailable (private mode); this feature is optional */
  }
};

export const recordView = (product) => {
  if (!product || !product.id) return;
  saveRecent([slimProduct(product), ...readRecent().filter((p) => p.id !== product.id)].slice(0, MAX));
};

export const clearRecent = () => saveRecent([]);
