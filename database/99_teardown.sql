-- Drop lab databases. Roles remain until explicitly dropped from school_hq.
DROP DATABASE IF EXISTS school_hq_restore_test WITH (FORCE);
DROP DATABASE IF EXISTS school_khi WITH (FORCE);
DROP DATABASE IF EXISTS school_lhr WITH (FORCE);
DROP DATABASE IF EXISTS school_hq WITH (FORCE);
