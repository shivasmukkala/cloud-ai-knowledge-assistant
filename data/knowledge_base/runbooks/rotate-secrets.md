# Rotating application secrets

## Where secrets live
Application secrets are stored in AWS Secrets Manager. Pods read them through the External Secrets Operator, which syncs each secret into a Kubernetes Secret every hour. Secrets must never be committed to Git or baked into container images.

## Rotation steps
Create the new credential at the provider, for example a new database password or API key. Store it as a new version in Secrets Manager with `aws secretsmanager put-secret-value`. Force a refresh of the ExternalSecret by annotating it, then restart the deployment with `kubectl rollout restart deployment/<name>` so pods pick up the new value. Revoke the old credential only after the new one is confirmed working.

## Leaked secrets
If a secret is exposed, treat it as an incident: rotate it immediately, revoke the old value, and check CloudTrail for any use of the leaked credential.
