import { useContext, useState } from "react";
import { Link } from "react-router-dom";
import Button from "@mui/material/Button";
import { FaTruck, FaUndoAlt, FaLock, FaHeadset, FaFacebookF, FaTwitter, FaInstagram, FaYoutube } from "react-icons/fa";
import { IoMailOutline, IoCallOutline, IoLocationOutline } from "react-icons/io5";

import { MyContext } from "../../App";
import { postData } from "../../utils/api";
import { SITE } from "../../siteConfig";
import { FOOTER_LINKS } from "../../Pages/Info/content";
import logo from "../../assets/images/logo.svg";

// Edit these four lines to match your real policies.
const TRUST = [
  { icon: <FaTruck />, title: "Free delivery", text: "On every order" },
  { icon: <FaUndoAlt />, title: "Easy returns", text: "7-day return window" },
  { icon: <FaLock />, title: "Secure payments", text: "Protected by Razorpay" },
  { icon: <FaHeadset />, title: "Friendly support", text: "We're here to help" },
];

const SOCIALS = [
  ["facebook", <FaFacebookF />, "Facebook"],
  ["instagram", <FaInstagram />, "Instagram"],
  ["twitter", <FaTwitter />, "X (Twitter)"],
  ["youtube", <FaYoutube />, "YouTube"],
];

const Footer = () => {
  const context = useContext(MyContext);
  const [email, setEmail] = useState("");
  const [website, setWebsite] = useState(""); // hidden field: only bots fill it in
  const [busy, setBusy] = useState(false);

  const categories = Array.isArray(context.categoryData) ? context.categoryData.slice(0, 7) : [];
  const socials = SOCIALS.filter(([key]) => SITE.social && SITE.social[key]);

  const notify = (msg, error = false) => context.setAlertBox({ open: true, error, msg });

  const subscribe = async (e) => {
    e.preventDefault();
    if (busy) return;
    if (!email.trim()) {
      notify("Please enter your email address.", true);
      return;
    }
    setBusy(true);
    const res = await postData("/api/newsletter", { email, website });
    setBusy(false);
    if (res && res.success) {
      setEmail("");
      notify(res.msg || "Thanks for subscribing!");
    } else {
      notify((res && res.msg) || "Could not subscribe right now. Please try again.", true);
    }
  };

  return (
    <footer className="siteFooter">
      <div className="footTrust">
        <div className="container">
          {TRUST.map((item) => (
            <div className="footTrustItem" key={item.title}>
              {item.icon}
              <div>
                <b>{item.title}</b>
                <span>{item.text}</span>
              </div>
            </div>
          ))}
        </div>
      </div>

      <div className="container footMain">
        <div className="footBrand">
          <Link to="/"><img src={logo} alt={SITE.name} className="footLogo" /></Link>
          <p>{SITE.tagline}</p>
          <ul className="footContact">
            {SITE.supportEmail && <li><IoMailOutline /> <a href={`mailto:${SITE.supportEmail}`}>{SITE.supportEmail}</a></li>}
            {SITE.supportPhone && <li><IoCallOutline /> <a href={`tel:${SITE.supportPhone.replace(/\s+/g, "")}`}>{SITE.supportPhone}</a></li>}
            {SITE.address && <li><IoLocationOutline /> <span>{SITE.address}</span></li>}
          </ul>
          {socials.length > 0 && (
            <div className="footSocials">
              {socials.map(([key, icon, label]) => (
                <a key={key} href={SITE.social[key]} target="_blank" rel="noopener noreferrer" aria-label={label}>{icon}</a>
              ))}
            </div>
          )}
        </div>

        <div>
          <h5>Shop</h5>
          <ul>
            {categories.length === 0 && <li><Link to="/">All products</Link></li>}
            {categories.map((cat) => (
              <li key={cat.id || cat._id}><Link to={`/products/category/${cat.id || cat._id}`}>{cat.name}</Link></li>
            ))}
          </ul>
        </div>

        <div>
          <h5>My account</h5>
          <ul>
            <li><Link to="/orders">My orders</Link></li>
            <li><Link to="/my-list">Wishlist</Link></li>
            <li><Link to="/cart">Cart</Link></li>
            <li><Link to="/my-account">Account settings</Link></li>
            <li><Link to="/signIn">Sign in</Link></li>
          </ul>
        </div>

        <div className="footNews">
          <h5>Stay in the loop</h5>
          <p>Get updates on new arrivals and offers. No spam, unsubscribe any time.</p>
          <form onSubmit={subscribe} noValidate>
            <input
              type="email"
              placeholder="Your email address"
              aria-label="Email address"
              autoComplete="email"
              value={email}
              onChange={(e) => setEmail(e.target.value)}
            />
            <input
              type="text"
              name="website"
              tabIndex={-1}
              autoComplete="off"
              aria-hidden="true"
              className="hpField"
              value={website}
              onChange={(e) => setWebsite(e.target.value)}
            />
            <Button type="submit" className="btn-blue" disabled={busy}>{busy ? "..." : "Subscribe"}</Button>
          </form>
        </div>
      </div>

      <div className="footBottom">
        <div className="container">
          <span>&copy; {new Date().getFullYear()} {SITE.name}. All rights reserved.</span>
          <nav className="footLinks" aria-label="Shop information">
            {FOOTER_LINKS.map(([slug, label]) => (
              <Link key={slug} to={`/${slug}`}>{label}</Link>
            ))}
          </nav>
        </div>
      </div>
    </footer>
  );
};

export default Footer;
