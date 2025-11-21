const mongoose = require('mongoose');

const DocumentSchema = new mongoose.Schema({
  filename: String,
  path: String,
  uploadedAt: Date
}, { _id: false });

const UserSchema = new mongoose.Schema({
  name: { type: String, required: true, index: true },
  email: { type: String, required: true, unique: true, index: true },
  passwordHash: { type: String, required: true },
  role: { type: String, enum: ['client', 'professional', 'admin'], default: 'client' },
  profession: String,
  licenseType: String,
  licenseNumber: String,
  licenseExpiry: Date,
  verified: { type: Boolean, default: false },
  documents: { type: [DocumentSchema], default: [] }
}, { timestamps: true });

module.exports = mongoose.model('User', UserSchema);
