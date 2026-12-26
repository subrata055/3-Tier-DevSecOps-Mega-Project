require('dotenv').config();
const mysql = require('mysql2');

const db = mysql
  .createPool({
    host: process.env.DB_HOST,
    user: process.env.DB_USER,
    password: process.env.DB_PASSWORD,
    database: process.env.DB_NAME,
    waitForConnections: true,
    connectionLimit: 10,
    queueLimit: 0,
    ssl: process.env.DB_CA_FILE ? { ca: require("fs").readFileSync(process.env.DB_CA_FILE), rejectUnauthorized: true } : undefined
  });

module.exports = db;
