// Adds 280+ sample products across 6 categories. Images are built-in SVGs (data URIs), so they
// load anywhere with no image hosting. Safe to run twice: existing names are skipped.
// Names are real, popular products for realism; prices and descriptions are SAMPLE data.
// VALIDATE=1 checks every product against the schema without touching the database.
const dir = process.cwd();
require(dir + '/node_modules/dotenv').config({ path: dir + '/.env' });
const mongoose = require(dir + '/node_modules/mongoose');
const { Product } = require(dir + '/models/products.js');
const { resolveCategory } = require(dir + '/utils/resolveCategory.js');

const hash = (s) => { let h = 2166136261; for (let i = 0; i < s.length; i++) { h ^= s.charCodeAt(i); h = Math.imul(h, 16777619); } return h >>> 0; };
const pick = (arr, seed) => arr[hash(seed) % arr.length];
const esc = (t) => String(t).replace(/&/g, '&amp;').replace(/</g, '&lt;').replace(/>/g, '&gt;').replace(/"/g, '&quot;');
const charm = (p) => (p >= 1000 ? Math.max(99, Math.round(p / 100) * 100 - 1) : Math.max(49, Math.round(p / 10) * 10 - 1));

// [category, subCategory, emoji, [low, high] price in INR, description template, sizes, rams, 'Brand|Model' items]
const S = ['S', 'M', 'L', 'XL'];
const SECTIONS = [
  ['Electronics', 'Mobiles', '📱', [8999, 134999], 'A popular smartphone with a bright display, a capable camera and all-day battery life.', [], ['4GB', '6GB', '8GB', '12GB'], [
    'Apple|iPhone 15', 'Apple|iPhone 15 Plus', 'Apple|iPhone 15 Pro', 'Apple|iPhone 14', 'Apple|iPhone 13', 'Apple|iPhone SE (3rd Gen)',
    'Samsung|Galaxy S24', 'Samsung|Galaxy S24 Ultra', 'Samsung|Galaxy S23 FE', 'Samsung|Galaxy A55 5G', 'Samsung|Galaxy A35 5G', 'Samsung|Galaxy A15 5G', 'Samsung|Galaxy M34 5G', 'Samsung|Galaxy F14 5G',
    'OnePlus|12', 'OnePlus|12R', 'OnePlus|Nord CE 3 Lite 5G', 'OnePlus|Nord 3 5G',
    'Xiaomi|Redmi Note 13 5G', 'Xiaomi|Redmi Note 13 Pro+ 5G', 'Xiaomi|Redmi 13C 5G', 'Xiaomi|Redmi 12 5G',
    'realme|Narzo 70 Pro 5G', 'realme|12 Pro+ 5G', 'realme|C55', 'Google|Pixel 8', 'Google|Pixel 8a', 'Google|Pixel 7a',
    'Vivo|V30 5G', 'Vivo|T3 5G', 'Vivo|Y28 5G', 'Oppo|Reno 11 5G', 'Oppo|F25 Pro 5G', 'Motorola|Edge 50 Fusion', 'Motorola|G54 5G', 'iQOO|Neo 9 Pro', 'iQOO|Z9 5G']],
  ['Electronics', 'Laptops', '💻', [32990, 249990], 'A reliable laptop for work, study and entertainment with a comfortable keyboard and fast storage.', [], ['8GB', '16GB'], [
    'Apple|MacBook Air 13" M1', 'Apple|MacBook Air 13" M2', 'Apple|MacBook Air 15" M3', 'Apple|MacBook Pro 14" M3',
    'HP|Pavilion 15', 'HP|15s', 'HP|Victus 15 Gaming', 'HP|Envy x360', 'Dell|Inspiron 15', 'Dell|XPS 13', 'Dell|Vostro 3520', 'Dell|G15 Gaming',
    'Lenovo|IdeaPad Slim 3', 'Lenovo|ThinkPad E14', 'Lenovo|LOQ 15 Gaming', 'Lenovo|Yoga Slim 6',
    'ASUS|Vivobook 15', 'ASUS|TUF Gaming F15', 'ASUS|ROG Zephyrus G14', 'ASUS|Zenbook 14 OLED', 'Acer|Aspire 5', 'Acer|Nitro V 15', 'MSI|Thin GF63', 'MSI|Modern 14']],
  ['Electronics', 'Headphones', '🎧', [999, 34999], 'Wireless audio with clear sound, a comfortable fit and a long-lasting battery.', [], [], [
    'Sony|WH-1000XM5', 'Sony|WH-CH720N', 'Sony|WF-1000XM5', 'Sony|WF-C500', 'Apple|AirPods (3rd Gen)', 'Apple|AirPods Pro (2nd Gen)', 'Apple|AirPods Max',
    'Bose|QuietComfort 45', 'Bose|QuietComfort Ultra Earbuds', 'Bose|QuietComfort Ultra Headphones', 'JBL|Tune 760NC', 'JBL|Tune 230NC TWS', 'JBL|Live 770NC', 'JBL|Wave Beam',
    'boAt|Rockerz 450', 'boAt|Rockerz 255 Pro+', 'boAt|Airdopes 141', 'boAt|Airdopes 311 Pro', 'Sennheiser|HD 450BT', 'Sennheiser|Momentum 4 Wireless',
    'OnePlus|Buds Pro 2', 'OnePlus|Nord Buds 2', 'Samsung|Galaxy Buds2 Pro', 'Samsung|Galaxy Buds FE']],
  ['Electronics', 'Smart Watches', '⌚', [1999, 89999], 'A smartwatch with fitness tracking, notifications and a bright easy-to-read display.', [], [], [
    'Apple|Watch SE (2nd Gen)', 'Apple|Watch Series 9', 'Apple|Watch Ultra 2', 'Samsung|Galaxy Watch6', 'Samsung|Galaxy Watch6 Classic', 'Samsung|Galaxy Fit3',
    'Fire-Boltt|Ninja Call Pro Plus', 'Fire-Boltt|Phoenix Pro', 'boAt|Wave Call', 'boAt|Xtend', 'Noise|ColorFit Pro 4', 'Noise|Pulse 2 Max',
    'Garmin|Forerunner 55', 'Garmin|Venu Sq 2', 'Fitbit|Charge 6', 'Fitbit|Inspire 3', 'Amazfit|GTS 4', 'Amazfit|Bip 5']],
  ['Electronics', 'Cameras', '📷', [4999, 129999], 'A capable camera for photos and video, easy to carry and simple to use.', [], [], [
    'Canon|EOS R50', 'Canon|EOS 1500D', 'Canon|EOS R10', 'Canon|PowerShot SX740 HS', 'Nikon|Z50', 'Nikon|D3500', 'Sony|Alpha ZV-E10', 'Sony|Alpha A6400', 'GoPro|HERO12 Black', 'Fujifilm|Instax Mini 12']],
  ['Electronics', 'Televisions', '📺', [11999, 189999], 'A smart TV with a sharp picture, built-in streaming apps and easy connectivity.', [], [], [
    'Samsung|Crystal 4K Vision Pro 43" Smart TV', 'Samsung|Crystal 4K 55" Smart TV', 'Samsung|The Frame 55" QLED', 'LG|UR75 43" 4K Smart TV', 'LG|UR75 55" 4K Smart TV', 'LG|OLED C3 55"',
    'Sony|Bravia X75L 55" 4K', 'Sony|Bravia X80L 43" 4K', 'Xiaomi|Smart TV 5A 43"', 'Xiaomi|Smart TV X 50"', 'TCL|P635 55" 4K', 'TCL|P755 65" 4K',
    'OnePlus|Y1S Pro 43" 4K', 'OnePlus|Q2 Pro 55" QLED', 'Hisense|A6H 55" 4K', 'Acer|I Series 43" 4K']],
  ['Electronics', 'Speakers', '🔊', [999, 24999], 'A portable Bluetooth speaker with strong sound and a long battery life.', [], [], [
    'JBL|Flip 6', 'JBL|Charge 5', 'JBL|Go 3', 'JBL|Clip 4', 'Sony|SRS-XB13', 'Sony|SRS-XE200', 'Bose|SoundLink Flex', 'Bose|SoundLink Micro', 'boAt|Stone 352', 'boAt|Stone 1500', 'Marshall|Emberton II', 'Marshall|Willen']],
  ['Fashion', 'Shoes', '👟', [1499, 14999], 'Comfortable everyday shoes with good cushioning and a durable sole.', ['6', '7', '8', '9', '10', '11'], [], [
    'Nike|Air Max 270', "Nike|Air Force 1 '07", 'Nike|Revolution 6', 'Nike|Pegasus 40', 'Nike|Dunk Low', 'Adidas|Ultraboost Light', 'Adidas|Samba OG', 'Adidas|Duramo SL', 'Adidas|Gazelle',
    'Puma|Smash v2', 'Puma|RS-X', 'Puma|Softride Enzo', 'Reebok|Classic Leather', 'Reebok|Nano X3', 'Reebok|Zig Dynamica', 'Skechers|Go Walk 6', "Skechers|D'Lites",
    'New Balance|574', 'New Balance|530', 'Converse|Chuck Taylor All Star']],
  ['Fashion', 'T-Shirts', '👕', [399, 3499], 'A soft, breathable t-shirt that is comfortable for everyday wear.', ['S', 'M', 'L', 'XL', 'XXL'], [], [
    'Puma|Essentials Cotton T-Shirt', 'Puma|Graphic Logo Tee', 'Nike|Dri-FIT Training Tee', 'Nike|Sportswear Club Tee', 'Adidas|Essentials Logo Tee', 'Adidas|Trefoil Tee',
    "Levi's|Housemark Graphic Tee", 'US Polo Assn.|Cotton Polo T-Shirt', 'US Polo Assn.|Round Neck Tee', 'Allen Solly|Slim Fit Polo', 'Van Heusen|Cotton Polo', 'Jack & Jones|Crew Neck Tee',
    'Roadster|Pure Cotton Tee', 'HRX|Active Training Tee', 'Tommy Hilfiger|Classic Polo', 'Wrogn|Graphic Tee']],
  ['Fashion', 'Jeans', '👖', [999, 5999], 'Durable, well-fitting denim with a classic look that goes with everything.', ['28', '30', '32', '34', '36'], [], [
    "Levi's|501 Original", "Levi's|511 Slim Fit", "Levi's|512 Slim Taper", "Levi's|724 High Rise", 'Wrangler|Texas Straight', 'Lee|Rinse Slim Fit', 'Pepe Jeans|Slim Fit Stretch',
    'Flying Machine|Slim Fit Denim', 'Jack & Jones|Glenn Slim Fit', 'Spykar|Skinny Fit Jeans', 'Mufti|Slim Fit Jeans', 'Killer|Regular Fit Jeans']],
  ['Fashion', "Women's Wear", '👗', [599, 6999], 'Stylish, comfortable women\'s wear in quality fabric with a flattering fit.', S, [], [
    'Biba|Printed Kurta Set', 'W|Printed Straight Kurta', 'Libas|Embroidered Anarkali', 'Aurelia|Cotton Kurta', 'Global Desi|Floral Print Dress', 'Vero Moda|Floral Midi Dress', 'Only|Wrap Dress',
    'Fabindia|Cotton Kurta', 'Soch|Silk Saree', 'Sangria|Banarasi Saree', 'Anouk|Printed Palazzo Set', 'Mast & Harbour|Cotton Top', 'Max|Straight Fit Trousers', 'Pantaloons|Printed Maxi Dress']],
  ['Home & Kitchen', 'Appliances', '🔌', [1299, 42999], 'A dependable home appliance built for daily use, with simple controls and good value.', [], [], [
    'Philips|Air Fryer HD9200', 'Philips|HL7756 Mixer Grinder', 'Prestige|Induction Cooktop PIC 20', 'Prestige|Iris 750W Mixer Grinder', 'Havells|Stylo Mixer Grinder', 'Havells|Instanio 3L Water Heater',
    'Bajaj|Rex 500W Mixer Grinder', 'Bajaj|Majesty Rice Cooker', 'Pigeon|Favourite Induction Cooktop', 'Morphy Richards|28L OTG Oven', 'Samsung|23L Solo Microwave Oven', 'LG|20L Solo Microwave Oven',
    'IFB|6.5kg Front Load Washing Machine', 'Whirlpool|190L Single Door Refrigerator', 'LG|260L Double Door Refrigerator', 'Eureka Forbes|Quick Clean DX Vacuum Cleaner', 'Dyson|V8 Cordless Vacuum', 'Usha|Maxx Air Pedestal Fan']],
  ['Home & Kitchen', 'Cookware', '🍳', [249, 4999], 'Sturdy kitchen essentials that are easy to clean and made to last.', [], [], [
    'Prestige|Svachh 5L Pressure Cooker', 'Hawkins|Contura 3L Pressure Cooker', 'Pigeon|Non-Stick Tawa 28cm', 'Milton|Thermosteel Flask 1L', 'Cello|Water Bottle Set', 'Borosil|Glass Lunch Box',
    'Tupperware|Storage Container Set', 'Wonderchef|Non-Stick Cookware Set', 'Vinod|Stainless Steel Kadhai', 'Solimo|18-piece Dinner Set', 'Lock&Lock|Airtight Container Set', 'Butterfly|3 Burner Gas Stove']],
  ['Books', 'Self-Help & Business', '📘', [199, 799], 'A bestselling book that readers love, with ideas you can apply right away.', [], [], [
    'James Clear|Atomic Habits', 'Robert T. Kiyosaki|Rich Dad Poor Dad', 'Morgan Housel|The Psychology of Money', 'Cal Newport|Deep Work', 'Hector Garcia & Francesc Miralles|Ikigai', 'Robin Sharma|The 5 AM Club',
    'Napoleon Hill|Think and Grow Rich', 'Eckhart Tolle|The Power of Now', 'Peter Thiel|Zero to One', 'Mark Manson|The Subtle Art of Not Giving a F*ck', 'David Goggins|Can\'t Hurt Me',
    'Daniel Kahneman|Thinking, Fast and Slow', 'Eric Ries|The Lean Startup']],
  ['Books', 'Technology', '📗', [399, 1299], 'A respected guide for developers who want to write better software.', [], [], [
    'Robert C. Martin|Clean Code', 'Andrew Hunt & David Thomas|The Pragmatic Programmer']],
  ['Books', 'Fiction & Biography', '📕', [199, 699], 'A much-loved read from a well-known author.', [], [], [
    'Paulo Coelho|The Alchemist', 'A.P.J. Abdul Kalam|Wings of Fire', 'Yuval Noah Harari|Sapiens', 'Tara Westover|Educated', 'J.K. Rowling|Harry Potter and the Philosopher\'s Stone']],
  ['Sports & Fitness', 'Fitness', '🏋️', [299, 24999], 'Quality fitness gear for training at home or in the gym.', [], [], [
    'Boldfit|Yoga Mat 6mm', 'Boldfit|Resistance Bands Set', 'Strauss|Hex Dumbbell Set', 'Kore|PVC Dumbbells Set 20kg', 'Decathlon|Domyos Skipping Rope', 'Lifelong|Folding Treadmill', 'Speedo|Swimming Goggles']],
  ['Sports & Fitness', 'Outdoor Sports', '⚽', [199, 9999], 'Durable sports equipment for practice and match play.', [], [], [
    'Yonex|Nanoray Light 18i Badminton Racquet', 'Yonex|Mavis 350 Shuttlecocks', 'Cosco|Volleyball', 'Nivia|Dominator Football', 'Nivia|Storm Football', 'SS|Ton Kashmir Willow Cricket Bat',
    'SG|Cricket Batting Gloves', 'Kookaburra|Leather Cricket Ball', 'Cosco|Basketball Size 7', 'Nivia|Table Tennis Racquet', 'Spalding|Basketball']],
  ['Beauty', 'Skin & Hair Care', '🧴', [149, 2999], 'A trusted personal care product for a simple everyday routine.', [], [], [
    'Maybelline|Fit Me Matte Foundation', 'Lakme|Absolute Matte Lipstick', "L'Oreal Paris|Revitalift Face Serum", 'Nivea|Soft Light Moisturising Cream', 'Dove|Intense Repair Shampoo', 'Cetaphil|Gentle Skin Cleanser',
    'Neutrogena|Ultra Sheer Sunscreen SPF 50', 'The Ordinary|Niacinamide 10% + Zinc 1%', 'Mamaearth|Vitamin C Face Serum', 'Plum|Green Tea Face Wash', 'Himalaya|Neem Face Wash', 'WOW|Apple Cider Vinegar Shampoo']],
];

const GRADS = [['#0b5ed7', '#6ea8fe'], ['#6941c6', '#b692f6'], ['#067647', '#47cd89'], ['#b54708', '#fdb022'], ['#b42318', '#f97066'], ['#0e7490', '#67e8f9'], ['#1f2937', '#6b7280']];
function wrap(text, max) {
  const lines = []; let line = '';
  for (const w of String(text).split(/\s+/)) { if ((line + ' ' + w).trim().length > max && line) { lines.push(line); line = w; } else line = (line + ' ' + w).trim(); }
  if (line) lines.push(line);
  return lines.slice(0, 3);
}
function image(name, brand, emoji, variant) {
  const [c1, c2] = GRADS[hash(name) % GRADS.length];
  const lines = wrap(name, 26);
  const text = lines.map((l, i) => `<tspan x="300" y="${470 + i * 34}">${esc(l)}</tspan>`).join('');
  const svg = `<svg xmlns="http://www.w3.org/2000/svg" width="600" height="600" viewBox="0 0 600 600"><defs><linearGradient id="g" x1="${variant ? 1 : 0}" y1="0" x2="${variant ? 0 : 1}" y2="1"><stop offset="0" stop-color="${c1}"/><stop offset="1" stop-color="${c2}"/></linearGradient></defs>` +
    `<rect width="600" height="600" fill="url(#g)"/><circle cx="300" cy="240" r="150" fill="#ffffff" fill-opacity="0.18"/>` +
    `<text x="300" y="${variant ? 290 : 285}" text-anchor="middle" font-size="${variant ? 150 : 190}">${emoji}</text>` +
    `<text x="300" y="70" text-anchor="middle" font-family="Arial, Helvetica, sans-serif" font-size="30" font-weight="700" fill="#ffffff" fill-opacity="0.9" letter-spacing="3">${esc(brand.toUpperCase())}</text>` +
    `<text text-anchor="middle" font-family="Arial, Helvetica, sans-serif" font-size="28" font-weight="600" fill="#ffffff">${text}</text></svg>`;
  return 'data:image/svg+xml;charset=utf-8,' + encodeURIComponent(svg);
}

function build() {
  const out = [];
  for (const [cat, sub, emoji, [lo, hi], desc, sizes, rams, items] of SECTIONS) {
    for (const item of items) {
      const [brand, model] = item.split('|');
      const name = `${brand} ${model}`;
      const frac = (hash(name + 'p') % 1000) / 1000;
      const price = charm(lo + (hi - lo) * frac * frac);
      const off = 5 + (hash(name + 'd') % 41);
      const oldPrice = charm(price / (1 - off / 100));
      const discount = Math.max(1, Math.round(((oldPrice - price) / oldPrice) * 100));
      out.push({
        cat, sub, doc: {
          name, brand,
          description: `${name}. ${desc} Sample listing for demonstration; prices and details are for illustration only.`,
          price, oldPrice, discount,
          rating: Math.round((3.8 + (hash(name + 'r') % 11) / 10) * 10) / 10,
          countInStock: 8 + (hash(name + 's') % 173),
          isFeatured: hash(name + 'f') % 100 < 14,
          images: [image(name, brand, emoji, 0), image(name, brand, emoji, 1)],
          productRam: rams.length ? [pick(rams, name + 'ram')] : [], size: sizes, productWeight: [],
          location: [{ value: 'All', label: 'All' }, { value: 'India', label: 'India' }],
        },
      });
    }
  }
  return out;
}

(async () => {
  const all = build();
  const names = new Set(all.map((x) => x.doc.name));
  if (names.size !== all.length) throw new Error('duplicate product names in the catalog');
  if (process.env.VALIDATE) {
    const id = new mongoose.Types.ObjectId();
    let bad = 0;
    for (const { doc } of all) {
      const e = new Product({ ...doc, category: id, catId: String(id), catName: 'c', subCat: 's', subCatId: String(id), subCatName: 's' }).validateSync();
      if (e) { bad++; console.log('INVALID', doc.name, e.message); }
    }
    const kb = Math.round(JSON.stringify(all.map((x) => x.doc)).length / 1024);
    console.log(`${all.length} products, ${bad} invalid, about ${kb} KB of data, ${new Set(all.map((x) => x.cat)).size} categories, ${new Set(all.map((x) => x.sub)).size} sub categories`);
    return;
  }
  await mongoose.connect(process.env.CONNECTION_STRING);
  const existing = new Set((await Product.find({ name: { $in: [...names] } }).select('name')).map((p) => p.name));
  const cache = {};
  let added = 0;
  let batch = [];
  const flush = async () => { if (batch.length) { await Product.insertMany(batch, { ordered: false }); added += batch.length; console.log('added so far:', added); batch = []; } };
  for (const { cat, sub, doc } of all) {
    if (existing.has(doc.name)) continue;
    const key = cat + '>' + sub;
    if (!cache[key]) cache[key] = await resolveCategory({ catName: cat, subCat: sub });
    const { category, subCategory } = cache[key];
    batch.push({ ...doc, category: category._id, catId: String(category._id), catName: category.name, subCat: subCategory.name, subCatId: String(subCategory._id), subCatName: subCategory.name });
    if (batch.length >= 40) await flush();
  }
  await flush();
  console.log(`done: added ${added}, skipped ${existing.size} that already existed. Total products: ${await Product.countDocuments()}`);
  await mongoose.disconnect();
})().catch((e) => { console.error(e); process.exit(1); });
