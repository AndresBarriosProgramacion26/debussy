-- A few rows of the sakila sample database's film_actor and actor tables, for
-- the examples. Create the database with:
--   python -c "import sqlite3; sqlite3.connect('sakila.db').executescript(open('sakila.sql').read())"
CREATE TABLE film_actor (
  actor_id INTEGER NOT NULL,
  film_id INTEGER NOT NULL,
  last_update TEXT NOT NULL,
  PRIMARY KEY (actor_id, film_id)
);
INSERT INTO film_actor VALUES
  (1, 1, '2006-02-15 05:05:03'),
  (1, 23, '2006-02-15 05:05:03'),
  (2, 3, '2006-02-15 05:05:03'),
  (2, 31, '2006-02-15 05:05:03'),
  (3, 17, '2006-02-15 05:05:03'),
  (4, 23, '2006-02-16 08:00:00');
CREATE TABLE actor (
  actor_id INTEGER NOT NULL PRIMARY KEY,
  first_name TEXT NOT NULL,
  last_name TEXT NOT NULL,
  last_update TEXT NOT NULL
);
INSERT INTO actor VALUES
  (1, 'PENELOPE', 'GUINESS', '2006-02-15 04:34:33'),
  (2, 'NICK', 'WAHLBERG', '2006-02-15 04:34:33'),
  (3, 'ED', 'CHASE', '2006-02-15 04:34:33'),
  (4, 'JENNIFER', 'DAVIS', '2006-02-16 08:00:00');
