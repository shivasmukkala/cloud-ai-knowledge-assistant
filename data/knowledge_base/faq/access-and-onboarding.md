# Access and onboarding FAQ

## How do I get access to the Kubernetes clusters?
Request the platform-developer role through the access portal. After approval, run `aws eks update-kubeconfig --name <cluster> --region eu-west-2` to configure kubectl. Access to production is read-only by default; write access needs a change ticket.

## How do I get a new environment?
New environments are created from the Terraform environment module through a pull request to the infrastructure repository. The pipeline runs plan on the pull request and apply after merge. A typical environment is ready in about 20 minutes.

## Who do I contact for help?
Raise a ticket in the platform support queue for anything that is not urgent. For production incidents, page the platform on-call engineer.
