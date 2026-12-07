output "service_url" {
  description = "Public HTTPS URL of the API (append /docs for the interactive docs)."
  value       = "https://${aws_apprunner_service.api.service_url}"
}

output "ecr_repository_url" {
  description = "Push the image here."
  value       = aws_ecr_repository.api.repository_url
}

output "anthropic_secret_arn" {
  description = "Store the Anthropic API key in this secret when using the anthropic provider."
  value       = aws_secretsmanager_secret.anthropic_api_key.arn
}
