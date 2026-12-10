// Lists everyone who subscribed to the newsletter:  npm run subscribers   (add  -- --csv  for a plain list)
require('dotenv/config');
const mongoose = require('mongoose');
const { Subscriber } = require('../models/subscriber');

(async () => {
    await mongoose.connect(process.env.CONNECTION_STRING);
    const people = await Subscriber.find().sort({ dateCreated: 1 });
    if (process.argv.includes('--csv')) {
        console.log('email,date');
        people.forEach((p) => console.log(`${p.email},${p.dateCreated.toISOString().slice(0, 10)}`));
    } else {
        console.log(`${people.length} subscriber(s)`);
        people.forEach((p) => console.log(`- ${p.email}  (${p.dateCreated.toISOString().slice(0, 10)})`));
    }
    await mongoose.disconnect();
})().catch((e) => { console.error(e); process.exit(1); });
