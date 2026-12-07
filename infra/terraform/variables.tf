variable "name" {
  description = "Name prefix for all resources."
  type        = string
  default     = "knowledge-assistant"
}

variable "region" {
  description = "AWS region."
  type        = string
  default     = "eu-west-2"
}

variable "image_tag" {
  description = "Container image tag in ECR to deploy."
  type        = string
  default     = "latest"
}

variable "llm_provider" {
  description = "Answer generator: extractive, ollama or anthropic."
  type        = string
  default     = "extractive"

  validation {
    condition     = contains(["extractive", "ollama", "anthropic"], var.llm_provider)
    error_message = "llm_provider must be extractive, ollama or anthropic."
  }
}

variable "cpu" {
  description = "App Runner vCPU (for example 0.25 vCPU or 1 vCPU)."
  type        = string
  default     = "0.25 vCPU"
}

variable "memory" {
  description = "App Runner memory (for example 0.5 GB or 2 GB)."
  type        = string
  default     = "0.5 GB"
}
