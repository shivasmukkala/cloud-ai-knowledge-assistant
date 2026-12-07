# CI/CD pipeline FAQ

## Why did my pipeline fail at the security scan?
Every image is scanned with Trivy and the code with SonarQube. The pipeline fails on critical or high vulnerabilities with a fix available. Update the base image or the vulnerable dependency, then rerun the pipeline. A temporary exception needs approval from the security team.

## How long are build artifacts kept?
Container images are kept in ECR for 90 days, except images tagged as releases, which are kept indefinitely.

## How do I deploy to production?
Merge to the main branch to deploy to staging automatically. Production deployments use a manual approval step in the pipeline and a canary release that sends 10% of traffic to the new version for 15 minutes before full rollout.
