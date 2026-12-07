# Database connection exhaustion

## Symptoms
Applications log "too many connections" or connection timeouts, and the RDS DatabaseConnections metric is close to the max_connections limit.

## Immediate actions
Identify which service holds the most connections by querying `pg_stat_activity` grouped by application name. Restart only the service that leaks connections, not the database. If load is genuine, scale the application down to protect the database and enable RDS Proxy to pool connections.

## Long-term fixes
Set a sensible pool size per pod; total connections equal pool size multiplied by the number of replicas, so autoscaling can silently exhaust the database. Add an alert at 80% of max_connections.
