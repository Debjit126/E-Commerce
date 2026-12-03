import React, { useContext, useEffect, useState } from "react";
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
