variable "namespace" {
  description = "Kubernetes namespace for the app."
  type        = string
  default     = "cjt"
}

variable "image_repository" {
  description = "Local Docker image of the API."
  type        = string
  default     = "cloud-job-tracker-api"
}

variable "image_tag" {
  description = "Image tag. Use a new tag (e.g. the git commit) for each build so the cluster gets the new image."
  type        = string
  default     = "dev"
}

variable "replicas" {
  description = "Number of API pods."
  type        = number
  default     = 2
}
