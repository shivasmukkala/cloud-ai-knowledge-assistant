# High CPU alert on Kubernetes nodes

## What the alert means
The NodeHighCPU alert fires when a node stays above 85% CPU for ten minutes. Sustained high CPU causes throttling, slow responses and failed liveness probes.

## First checks
Run `kubectl top nodes` to confirm which nodes are hot, then `kubectl top pods -A --sort-by=cpu` to find the busiest pods. Check whether a recent deployment, a cron job or a traffic spike lines up with the start of the alert in Grafana.

## Mitigation
If one workload is responsible, scale it out with `kubectl scale deployment/<name> --replicas=<n>` or check that its Horizontal Pod Autoscaler has room to grow. If all nodes are busy, increase the node group's maximum size so the Cluster Autoscaler can add capacity. Make sure every container sets CPU requests and limits, because pods without requests are scheduled onto already busy nodes.

## Escalation
Escalate to the platform on-call engineer if CPU stays above 95% for 30 minutes or if pods are being evicted.
