// Indian-rupee formatting used across the storefront, e.g. 79900 -> "₹79,900".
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
