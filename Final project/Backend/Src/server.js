/**
 * Entry point for backend.
 * Loads env, connects DB, registers routes, error handling, and starts server.
 */
require('dotenv').config();
const express = require('express');
const helmet = require('helmet');
const cors = require('cors');
const rateLimit = require('express-rate-limit');
const path = require('path');

const logger = require('./utils/logger');
const connectDB = require('./config/db');

const authRoutes = require('./routes/auth');
const userRoutes = require('./routes/users');
const jobRoutes = require('./routes/jobs');
const approvalRoutes = require('./routes/approvals');
const verifyRoutes = require('./routes/verify');

const { errorHandler } = require('./middleware/errorHandler');

const app = express();

// security middlewares
app.use(helmet());
app.use(cors({ origin: true }));
app.use(express.json({ limit: '15mb' }));
app.use(express.urlencoded({ extended: true }));

// rate limiter (basic)
app.use(rateLimit({
  windowMs: 60 * 1000,
  max: 200,
  standardHeaders: true,
  legacyHeaders: false
}));

// static uploads
const uploadDir = process.env.UPLOAD_DIR || path.join(__dirname, '..', 'uploads');
app.use('/uploads', express.static(uploadDir));

// connect to DB
connectDB(process.env.MONGO_URI);

// register routes
app.use('/api/auth', authRoutes);
app.use('/api/users', userRoutes);
app.use('/api/jobs', jobRoutes);
app.use('/api/approvals', approvalRoutes);
app.use('/api/verify', verifyRoutes);

// health & quick info
app.get('/', (req, res) => res.json({ service: 'instant-approval-backend', status: 'ok' }));

// error handler (must be last)
app.use(errorHandler);

// start server
const PORT = process.env.PORT || 5000;
app.listen(PORT, () => {
  logger.info(`Backend started on port ${PORT} (env=${process.env.NODE_ENV || 'dev'})`);
});
