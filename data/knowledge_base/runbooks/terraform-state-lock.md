# Terraform state lock errors

## Symptoms
`terraform plan` or `terraform apply` fails with "Error acquiring the state lock". The remote state in S3 is locked through a DynamoDB table so that two pipelines cannot change the same infrastructure at the same time.

## Safe resolution
First check whether another pipeline or engineer is genuinely running Terraform; the lock message shows who holds the lock and when it was taken. If a job is still running, wait for it to finish. Only if the holder has crashed, run `terraform force-unlock <LOCK_ID>` with the ID from the error message.

## Prevention
Run Terraform only from the CI pipeline, give pipeline jobs a timeout, and never cancel a job in the middle of an apply. Enable versioning on the state bucket so a damaged state file can be restored.
