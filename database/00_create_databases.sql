-- Run as a superuser. setup_postgres.py performs the same steps.
DROP DATABASE IF EXISTS school_hq WITH (FORCE);
DROP DATABASE IF EXISTS school_khi WITH (FORCE);
DROP DATABASE IF EXISTS school_lhr WITH (FORCE);
CREATE DATABASE school_hq;
CREATE DATABASE school_khi;
CREATE DATABASE school_lhr;
