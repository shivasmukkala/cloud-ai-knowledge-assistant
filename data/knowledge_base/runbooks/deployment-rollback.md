# Deployment rollback

## When to roll back
Roll back when a new release raises the error rate above 2% for five minutes, when p95 latency doubles, or when a health check fails on more than one pod. Do not wait for a fix if customers are affected; roll back first and investigate afterwards.

## Kubernetes rollback
List the revision history with `kubectl rollout history deployment/<name> -n <namespace>`. Roll back to the previous revision with `kubectl rollout undo deployment/<name> -n <namespace>`. To return to a specific revision, add `--to-revision=<number>`. Watch progress with `kubectl rollout status deployment/<name>` and confirm the error rate recovers in Grafana.

## Argo CD rollback
In Argo CD, open the application, choose History and Rollback, and pick the last healthy sync. Disable auto-sync first, otherwise Argo CD will immediately redeploy the broken commit from Git. Re-enable auto-sync after the fix is merged.

## After the rollback
Post an update in the incident channel, raise a ticket with the failing commit SHA, and add a regression test before the change is redeployed.
