const express = require('express');
const rateLimit = require('express-rate-limit');
const { Subscriber } = require('../models/subscriber');

const router = express.Router();

const limiter = rateLimit({
    windowMs: 60 * 60 * 1000,
    max: 20,
    standardHeaders: true,
    legacyHeaders: false,
    message: { success: false, msg: 'Too many attempts. Please try again later.' },
});
const EMAIL = /^[^\s@]+@[^\s@]+\.[^\s@]{2,}$/;
const THANKS = 'Thanks for subscribing!';
const ALREADY = 'You are already subscribed. Thank you!';

// POST /api/newsletter   { email, website }   ("website" is a hidden field that only bots fill in)
router.post('/', limiter, async (req, res) => {
    try {
        const { email, website } = req.body || {};
        if (website) return res.status(200).json({ success: true, msg: THANKS });

        const clean = typeof email === 'string' ? email.trim().toLowerCase() : '';
        if (clean.length > 254 || !EMAIL.test(clean)) {
            return res.status(400).json({ success: false, msg: 'Please enter a valid email address.' });
        }

        const existing = await Subscriber.findOne({ email: clean });
        if (!existing) await Subscriber.create({ email: clean });
        return res.status(200).json({ success: true, msg: existing ? ALREADY : THANKS });
    } catch (err) {
        if (err && err.code === 11000) return res.status(200).json({ success: true, msg: ALREADY });
        console.error(err);
        return res.status(500).json({ success: false, msg: 'Something went wrong. Please try again.' });
    }
});

module.exports = router;
