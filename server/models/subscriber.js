const mongoose = require('mongoose');

// People who signed up with the newsletter box in the website footer.
const subscriberSchema = mongoose.Schema({
    email: { type: String, required: true, unique: true, lowercase: true, trim: true, maxlength: 254 },
    dateCreated: { type: Date, default: Date.now },
});

exports.Subscriber = mongoose.model('Subscriber', subscriberSchema);
