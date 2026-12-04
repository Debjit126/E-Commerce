import { useContext, useEffect, useState } from "react";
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
