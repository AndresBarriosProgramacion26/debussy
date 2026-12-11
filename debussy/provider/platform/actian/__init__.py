"""Actian: Ingres, Actian X, Vector and the Actian Data Platform, which share
the Ingres protocol, SQL and drivers.

* A source of the RDBMS ingestion (``source.type: ingres``): the pandas
  engine reads it through ``debussy.provider.platform.actian.connection`` (ODBC or
  JDBC), and the Spark engine over JDBC (``debussy.engine.spark.jdbc``).
* The warehouse (``warehouse: {type: actian}``): the Actian Data Platform
  Warehouse and the Actian Analytics Engine
  (``debussy.provider.platform.actian.data_platform.warehouse``). In the environment,
  a provider of type ``actian`` holds its ``connection_id`` (the connection
  JSON, as for a source), and the warehouse names it::

      providers:
        google: {type: gcp, connection_id: google_cloud_debussy, project: ...}
        actian: {type: actian, connection_id: actian_warehouse}
      warehouse: {type: actian, provider: actian, catalog: <database>}

  Storage stays with the cloud provider; the warehouse reads the raw vault
  with its own credentials for the bucket.

Two drivers, one per extra, chosen by the connection's ``driver`` key:

* ``odbc`` (the default): ``pyodbc`` (``pip install "debussy[actian]"``)
  and the Actian Client's ODBC driver, installed on the machine.
* ``jdbc``: ``JPype1`` and its DB-API module (``pip install
  "debussy[actian-jdbc]"``) with Java 17 or 21; the driver is the pure-Java
  ``iijdbc`` jar, downloaded once from Maven Central. Nothing else to
  install, so it also runs where the client does not (an Apple Silicon Mac,
  CI).
"""

#: Top-level module -> the extra that installs it (``debussy.provider.missing_extra``).
EXTRAS = {"pyodbc": "actian", "jpype": "actian-jdbc"}

#: The warehouses this provider implements (``debussy.provider.routing.warehouse``).
WAREHOUSES = {"actian": "debussy.provider.platform.actian.data_platform.warehouse"}
