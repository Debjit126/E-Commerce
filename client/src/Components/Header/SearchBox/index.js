import React, { useEffect, useState } from "react";
import { Link, useNavigate } from "react-router-dom";
import Button from "@mui/material/Button";
import ClickAwayListener from "@mui/material/ClickAwayListener";
import CircularProgress from "@mui/material/CircularProgress";
import { IoIosSearch } from "react-icons/io";
import { MdHistory } from "react-icons/md";

import { fetchDataFromApi } from "../../../utils/api";
import { inr } from "../../../utils/money";

const RECENT_KEY = "recentSearches";
const readRecent = () => {
  try {
    const saved = JSON.parse(localStorage.getItem(RECENT_KEY));
    return Array.isArray(saved) ? saved.slice(0, 5) : [];
  } catch (e) {
    return [];
  }
};

const SearchBox = (props) => {
  const [query, setQuery] = useState("");
  const [suggestions, setSuggestions] = useState([]);
  const [isOpen, setIsOpen] = useState(false);
  const [loading, setLoading] = useState(false);
  const [recent, setRecent] = useState(readRecent);

  const history = useNavigate();
  const text = query.trim();

  // Suggestions appear after a short pause in typing; answers that arrive late are ignored.
  useEffect(() => {
    if (text.length < 2) {
      setSuggestions([]);
      setLoading(false);
      return undefined;
    }
    let ignore = false;
    setLoading(true);
    const timer = setTimeout(() => {
      fetchDataFromApi(`/api/search?q=${encodeURIComponent(text)}&limit=6`).then((res) => {
        if (ignore) return;
        setSuggestions(Array.isArray(res) ? res : []);
        setLoading(false);
      });
    }, 300);
    return () => {
      ignore = true;
      clearTimeout(timer);
    };
  }, [text]);

  const saveRecent = (list) => {
    setRecent(list);
    try {
      localStorage.setItem(RECENT_KEY, JSON.stringify(list));
    } catch (e) {
      /* storage can be unavailable (private mode); recent searches are optional */
    }
  };

  const search = (term) => {
    const value = (term === undefined ? query : term).trim();
    if (!value) return;
    saveRecent([value, ...recent.filter((r) => r.toLowerCase() !== value.toLowerCase())].slice(0, 5));
    setQuery(value);
    setIsOpen(false);
    setSuggestions([]);
    if (props.closeSearch) props.closeSearch();
    history(`/search?q=${encodeURIComponent(value)}`);
  };

  const showRecent = isOpen && text === "" && recent.length > 0;
  const showResults = isOpen && text.length >= 2 && !loading;

  return (
    <ClickAwayListener onClickAway={() => setIsOpen(false)}>
      <div className="headerSearch ml-3 mr-3">
        <input
          type="text"
          placeholder="Search for products, brands and more..."
          aria-label="Search products"
          autoComplete="off"
          value={query}
          onChange={(e) => {
            setQuery(e.target.value);
            setIsOpen(true);
          }}
          onFocus={() => setIsOpen(true)}
          onKeyDown={(e) => {
            if (e.key === "Enter") search();
            if (e.key === "Escape") setIsOpen(false);
          }}
        />
        <Button onClick={() => search()} aria-label="Search">
          {loading ? <CircularProgress size={20} /> : <IoIosSearch />}
        </Button>

        {showRecent && (
          <div className="searchResults searchRecent">
            <div className="searchHeading">
              <span>Recent searches</span>
              <button type="button" onClick={() => saveRecent([])}>Clear</button>
            </div>
            {recent.map((term) => (
              <button type="button" key={term} className="recentItem" onClick={() => search(term)}>
                <MdHistory /> {term}
              </button>
            ))}
          </div>
        )}

        {showResults && (
          <div className="searchResults">
            {suggestions.length === 0 ? (
              <div className="searchEmpty">No matches for &ldquo;{text}&rdquo;. Try another keyword.</div>
            ) : (
              <>
                {suggestions.map((item) => (
                  <Link
                    key={item.id || item._id}
                    to={`/product/${item.id || item._id}`}
                    className="d-flex align-items-center result"
                    onClick={() => setIsOpen(false)}
                  >
                    <div className="img">
                      <img src={item?.images?.[0]} alt="" className="w-100" />
                    </div>
                    <div className="info ml-3">
                      <h4 className="mb-1">
                        {item?.name?.length > 55 ? item.name.slice(0, 55) + "..." : item?.name}
                      </h4>
                      <span>{inr(item?.price)}</span>
                    </div>
                  </Link>
                ))}
                <button type="button" className="searchAll" onClick={() => search()}>
                  See all results for &ldquo;{text}&rdquo;
                </button>
              </>
            )}
          </div>
        )}
      </div>
    </ClickAwayListener>
  );
};

export default SearchBox;
