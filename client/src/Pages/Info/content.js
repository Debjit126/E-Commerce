import { SITE } from "../../siteConfig";

// Plain-language starting texts. Read them, change anything that does not match how your shop really works,
// and have them checked by a legal professional before you rely on them.
export const LAST_UPDATED = "11 December 2026";

// Optional: add a  policy: { ... }  block to siteConfig.js to change these without touching this file.
const P = {
  returnDays: 7,
  deliveryTime: "3 to 6 days",
  shippingFee: "free", // "free", or text such as "Rs. 49 per order"
  shipsTo: "India",
  refundTime: "5 to 7 working days",
  jurisdiction: "India",
  ...(SITE.policy || {}),
};

const name = SITE.name;
const delivery = P.shippingFee === "free" ? "Delivery is free on every order." : `Delivery charge: ${P.shippingFee}.`;

export const PAGES = {
  about: {
    title: "About Us",
    intro: `${name} is an online store built around quality products, fair prices and a smooth shopping experience.`,
    sections: [
      { heading: "What we do", body: [
        `${SITE.tagline || "We bring you a wide range of products at fair prices."} You can browse our categories, compare products, save favourites to your wishlist and check out securely online.`,
      ] },
      { heading: "Why shop with us", body: [[
        "Clear prices, with the discount shown on every product.",
        `${P.shippingFee === "free" ? "Free delivery on every order" : "Fast delivery"}, with an estimated delivery date on each product page.`,
        `Easy returns within ${P.returnDays} days of delivery.`,
        "Secure online payments through Razorpay.",
        "Order tracking from your My Orders page.",
      ]] },
    ],
    contact: true,
  },

  contact: {
    title: "Contact Us",
    intro: "We are happy to help with your orders, payments, returns or anything else.",
    sections: [
      { heading: "Before you write", body: [[
        "Have your order number ready. You can find it on the My Orders page.",
        "For a payment problem, include the payment ID shown in your order details.",
      ]] },
    ],
    contact: true,
  },

  "shipping-policy": {
    title: "Shipping Policy",
    intro: "This page explains where and how we deliver your orders.",
    sections: [
      { heading: "Where we deliver", body: [`We currently deliver to addresses in ${P.shipsTo}. Please enter your full address and PIN code carefully at checkout so your order reaches you without delay.`] },
      { heading: "Delivery charges", body: [delivery] },
      { heading: "Delivery time", body: [
        `Orders are usually delivered within ${P.deliveryTime} after they are confirmed. The estimated delivery window is shown on each product page.`,
        "Delivery can take longer because of weather, public holidays, courier delays or events outside our control. We will do our best to keep you informed.",
      ] },
      { heading: "Tracking your order", body: ["Sign in and open My Orders to see where your order is: Order placed, Confirmed, Shipped or Delivered."] },
      { heading: "Delivery problems", body: [
        "If nobody is available to receive the parcel, the courier may try again or contact you. If the address is wrong or incomplete, we may need to contact you to correct it.",
        "If your order arrives damaged or is not what you ordered, please contact us as soon as possible (see Returns & Refunds).",
      ] },
    ],
    contact: true,
  },

  "refund-policy": {
    title: "Returns, Cancellation & Refunds",
    intro: "We want you to be happy with what you buy. This page explains how to cancel an order, return a product and get your money back.",
    sections: [
      { heading: "Cancelling an order", body: [
        "You can cancel an order before it is shipped. Please contact us as soon as possible with your order number. If the order has already shipped, you can refuse the delivery or return it once it arrives.",
      ] },
      { heading: "Returning a product", body: [
        `You can return most products within ${P.returnDays} days of delivery if:`,
        [
          "the product is unused and in its original condition and packaging, with all accessories and invoice;",
          "the product is not damaged by use, misuse or accident after delivery.",
        ],
        "Some products cannot be returned for hygiene or safety reasons, for example opened personal-care and beauty items. This will be mentioned on the product page where it applies.",
      ] },
      { heading: "Damaged, defective or wrong items", body: [
        "If your product arrives damaged, does not work, or is not what you ordered, contact us as soon as possible and within the return window, with your order number and clear photos where possible. We will arrange a replacement or a refund.",
      ] },
      { heading: "How refunds work", body: [
        `After we receive and check a returned product, your refund is sent to the original payment method. It usually reaches you within ${P.refundTime}, depending on your bank or card issuer.`,
        "If money was taken from your account but your order was not placed, the amount is normally returned automatically by the payment provider. If you do not receive it, contact us with the payment ID.",
      ] },
    ],
    contact: true,
  },

  "privacy-policy": {
    title: "Privacy Policy",
    intro: `This policy explains what information ${name} collects, why we collect it and how it is used.`,
    sections: [
      { heading: "Information we collect", body: [[
        "Account details: your name, email address, phone number and password (stored in a protected, scrambled form), or your basic Google profile if you sign in with Google.",
        "Order details: delivery name, phone number, address and PIN code, the items you bought, and your payment reference.",
        "Shopping activity: your cart, wishlist, recently viewed products and recent searches.",
        "Newsletter: your email address, if you subscribe.",
      ]] },
      { heading: "How we use it", body: [[
        "To create your account, process and deliver your orders and keep you updated about them.",
        "To handle payments, returns, refunds and customer support.",
        "To send our newsletter, only if you subscribed. You can ask us to remove you at any time.",
        "To keep the website secure and working properly.",
      ]] },
      { heading: "Payments", body: ["Payments are processed by Razorpay. Your card, UPI or bank details are entered on Razorpay's secure payment screen. We never see or store them."] },
      { heading: "Who we share information with", body: [
        "We share only what is needed with the services that help us run the shop: the payment provider (Razorpay), delivery partners, our website and database hosting providers, our image hosting provider, and Google (Firebase) if you choose to sign in with Google.",
        "We do not sell your personal information.",
      ] },
      { heading: "Cookies and local storage", body: ["Your browser stores a few items so the site works: your login, your chosen location, your recently viewed products and recent searches. You can clear these at any time in your browser settings."] },
      { heading: "Your choices", body: ["You can ask us to show, correct or delete the personal information we hold about you, or to remove you from our newsletter, by contacting us using the details below."] },
      { heading: "Children", body: ["Our shop is meant for adults. We do not knowingly collect information from children."] },
      { heading: "Changes to this policy", body: ["We may update this policy from time to time. The date at the top shows when it was last changed."] },
    ],
    contact: true,
  },

  terms: {
    title: "Terms & Conditions",
    intro: `By using ${name} and placing an order, you agree to these terms. Please read them carefully.`,
    sections: [
      { heading: "Using our website", body: ["You agree to use the website lawfully and not to misuse it, interfere with it, or try to access areas you are not allowed to."] },
      { heading: "Your account", body: ["You are responsible for keeping your login details safe and for activity on your account. Please give accurate information and tell us if you think your account has been misused."] },
      { heading: "Products and prices", body: [
        "We try to describe and price products accurately. Prices are in Indian rupees (INR). Product pictures are for illustration and may differ slightly from the item.",
        "If we find a pricing or listing error, we may cancel the affected order and refund you in full.",
      ] },
      { heading: "Orders and payment", body: [
        "Placing an order is an offer to buy. An order is confirmed once payment is successful and we have accepted it. We may decline or cancel an order, for example if an item is out of stock or the details look incorrect, and refund any payment made.",
        "Payments are handled securely by Razorpay.",
      ] },
      { heading: "Delivery, returns and refunds", body: ["Delivery, returns, cancellation and refunds are explained in our Shipping Policy and Returns, Cancellation & Refunds pages, which form part of these terms."] },
      { heading: "Our content", body: [`The ${name} name, logo, text, images and design belong to us or our licensors. You may not copy or reuse them without permission.`] },
      { heading: "Limits on our responsibility", body: ["We do our best to keep the website available and accurate, but we cannot promise it will always be error-free or uninterrupted. To the extent the law allows, we are not responsible for indirect or consequential losses arising from your use of the website."] },
      { heading: "Changes", body: ["We may update these terms from time to time. Using the website after a change means you accept the updated terms."] },
      { heading: "Governing law", body: [`These terms are governed by the laws of ${P.jurisdiction}.`] },
    ],
    contact: true,
  },
};

export const FOOTER_LINKS = [
  ["about", "About us"],
  ["contact", "Contact us"],
  ["shipping-policy", "Shipping"],
  ["refund-policy", "Returns & refunds"],
  ["privacy-policy", "Privacy"],
  ["terms", "Terms"],
];
