import { useContext, useEffect, useState } from "react";
import { Link, useNavigate } from "react-router-dom";
import Button from "@mui/material/Button";
import { IoIosSearch } from "react-icons/io";

import { MyContext } from "../../App";

const NotFound = () => {
  const [query, setQuery] = useState("");
  const history = useNavigate();
  const context = useContext(MyContext);

  useEffect(() => {
    window.scrollTo(0, 0);
    if (context.setEnableFilterTab) context.setEnableFilterTab(false);
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, []);

  const search = (e) => {
    e.preventDefault();
    if (query.trim()) history(`/search?q=${encodeURIComponent(query.trim())}`);
  };

  return (
    <section className="section notFound">
      <div className="container text-center">
        <div className="nfCode">404</div>
        <h2>We can't find that page</h2>
        <p>The link may be broken, or the page may have moved. Try searching, or head back to the shop.</p>
        <form className="nfSearch" onSubmit={search}>
          <input
            type="text"
            placeholder="Search for products..."
            aria-label="Search products"
            value={query}
            onChange={(e) => setQuery(e.target.value)}
          />
          <Button type="submit" aria-label="Search"><IoIosSearch /></Button>
        </form>
        <div className="nfActions">
          <Link to="/"><Button className="btn-blue btn-lg btn-big btn-round">Back to home</Button></Link>
        </div>
      </div>
    </section>
  );
};

export default NotFound;
