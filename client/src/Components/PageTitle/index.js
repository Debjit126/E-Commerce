import { useEffect } from "react";
import { useLocation } from "react-router-dom";
import { SITE } from "../../siteConfig";

const TITLES = {
  "/cart": "Your Cart",
  "/checkout": "Checkout",
  "/orders": "My Orders",
  "/my-list": "My Wishlist",
  "/my-account": "My Account",
  "/signIn": "Sign In",
  "/signUp": "Create Account",
  "/verifyOTP": "Verify Your Email",
  "/changePassword": "Reset Password",
  "/about": "About Us",
  "/contact": "Contact Us",
  "/shipping-policy": "Shipping Policy",
  "/refund-policy": "Returns, Cancellation & Refunds",
  "/privacy-policy": "Privacy Policy",
  "/terms": "Terms & Conditions",
};

// Keeps the browser tab title in step with the page. Product and category pages set their own title.
const PageTitle = () => {
  const { pathname, search } = useLocation();

  useEffect(() => {
    if (pathname.startsWith("/products/") || pathname.startsWith("/product/")) return;
    let title;
    if (pathname === "/") {
      document.title = `${SITE.name} | Online Shopping`;
      return;
    }
    if (pathname === "/search") {
      const q = (new URLSearchParams(search).get("q") || "").trim();
      title = q ? `Results for "${q}"` : "Search";
    } else {
      title = TITLES[pathname] || "Page not found";
    }
    document.title = `${title} | ${SITE.name}`;
  }, [pathname, search]);

  return null;
};

export default PageTitle;
