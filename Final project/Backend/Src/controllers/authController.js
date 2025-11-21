const bcrypt = require('bcryptjs');
const jwt = require('jsonwebtoken');
const { validationResult } = require('express-validator');
const User = require('../models/User');
const logger = require('../utils/logger');

const JWT_SECRET = process.env.JWT_SECRET || 'changeme';
const JWT_EXPIRES = process.env.JWT_EXPIRES_IN || '7d';

exports.register = async (req, res) => {
  const errors = validationResult(req); if (!errors.isEmpty()) return res.status(400).json({ errors: errors.array() });
  const { name, email, password, role, profession, licenseType, licenseNumber } = req.body;
  try {
    if (await User.findOne({ email })) return res.status(400).json({ message: 'Email already used' });
    const passwordHash = await bcrypt.hash(password, 10);
    const u = new User({ name, email, passwordHash, role, profession, licenseType, licenseNumber });
    await u.save();
    const token = jwt.sign({ id: u._id }, JWT_SECRET, { expiresIn: JWT_EXPIRES });
    res.json({ token, user: { id: u._id, name: u.name, email: u.email, role: u.role } });
  } catch (err) {
    logger.error('register error: ' + err.message);
    res.status(500).json({ message: 'Server error' });
  }
};

exports.login = async (req, res) => {
  const errors = validationResult(req); if (!errors.isEmpty()) return res.status(400).json({ errors: errors.array() });
  const { email, password } = req.body;
  try {
    const u = await User.findOne({ email });
    if (!u) return res.status(400).json({ message: 'Invalid credentials' });
    const ok = await bcrypt.compare(password, u.passwordHash);
    if (!ok) return res.status(400).json({ message: 'Invalid credentials' });
    const token = jwt.sign({ id: u._id }, JWT_SECRET, { expiresIn: JWT_EXPIRES });
    res.json({ token, user: { id: u._id, name: u.name, email: u.email, role: u.role, verified: u.verified } });
  } catch (err) {
    logger.error('login error: ' + err.message);
    res.status(500).json({ message: 'Server error' });
  }
};
