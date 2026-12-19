# Root 1 of 2: the local Kubernetes cluster (kind = Kubernetes nodes running as Docker containers).
# Kept apart from the app on purpose: Terraform can't configure the helm/kubernetes providers from a
# cluster it creates in the same run, so the app lives in ../app and reads this root's outputs.

terraform {
  required_version = ">= 1.9"
  required_providers {
    kind = {
      source  = "tehcyx/kind"
      version = "~> 0.13.0"
    }
  }
}

variable "cluster_name" {
  description = "Name of the kind cluster."
  type        = string
  default     = "cjt"
}

variable "http_host_port" {
  description = "Port on this machine that reaches the ingress controller (Traefik's NodePort 30080)."
  type        = number
  default     = 8088
}

resource "kind_cluster" "this" {
  name           = var.cluster_name
  wait_for_ready = true

  kind_config {
    kind        = "Cluster"
    api_version = "kind.x-k8s.io/v1alpha4"

    node {
      role = "control-plane"

      extra_port_mappings {
        container_port = 30080
        host_port      = var.http_host_port
        protocol       = "TCP"
      }
    }
  }
}
