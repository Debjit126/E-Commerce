import { useContext, useEffect } from "react";
import { Link } from "react-router-dom";
import { IoMailOutline, IoCallOutline, IoLocationOutline } from "react-icons/io5";

import { MyContext } from "../../App";
import { SITE } from "../../siteConfig";
import { PAGES, LAST_UPDATED } from "./content";

// One component shows all the information pages; the text itself lives in ./content.js.
const InfoPage = ({ page }) => {
  const context = useContext(MyContext);
  const content = PAGES[page];

  useEffect(() => {
    window.scrollTo(0, 0);
    if (context.setEnableFilterTab) context.setEnableFilterTab(false);
    if (content) document.title = `${content.title} | ${SITE.name}`;
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [page]);

  if (!content) return null;
  const hasContact = SITE.supportEmail || SITE.supportPhone || SITE.address;

  return (
    <section className="section infoPage">
      <div className="container">
        <nav className="infoCrumbs"><Link to="/">Home</Link> / <span>{content.title}</span></nav>
        <h1>{content.title}</h1>
        {page !== "about" && page !== "contact" && <p className="infoUpdated">Last updated: {LAST_UPDATED}</p>}
        {content.intro && <p className="infoIntro">{content.intro}</p>}

        {content.sections.map((section) => (
          <div className="infoSection" key={section.heading}>
            <h2>{section.heading}</h2>
            {section.body.map((block, i) =>
              Array.isArray(block) ? (
                <ul key={i}>{block.map((item, j) => <li key={j}>{item}</li>)}</ul>
              ) : (
                <p key={i}>{block}</p>
              )
            )}
          </div>
        ))}

        {content.contact && (
          <div className="infoContact">
            <h2>{page === "contact" ? "Get in touch" : "Questions? Contact us"}</h2>
            {hasContact ? (
              <ul>
                {SITE.supportEmail && <li><IoMailOutline /> <a href={`mailto:${SITE.supportEmail}`}>{SITE.supportEmail}</a></li>}
                {SITE.supportPhone && <li><IoCallOutline /> <a href={`tel:${SITE.supportPhone.replace(/\s+/g, "")}`}>{SITE.supportPhone}</a></li>}
                {SITE.address && <li><IoLocationOutline /> <span>{SITE.address}</span></li>}
              </ul>
            ) : (
              <p>Our contact details are being set up. Please check back soon.</p>
            )}
          </div>
        )}
      </div>
    </section>
  );
};

export default InfoPage;
