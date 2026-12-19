# Root 2 of 2: everything that runs inside the cluster — the ingress controller, the app's secrets
# and the app's Helm chart. Reads the cluster's address and credentials from ../cluster's state.

terraform {
  required_version = ">= 1.9"
  required_providers {
    helm = {
      source  = "hashicorp/helm"
      version = "~> 3.3.0"
    }
    kubernetes = {
      source  = "hashicorp/kubernetes"
      version = "~> 3.6.0"
    }
    random = {
      source  = "hashicorp/random"
      version = "~> 3.9.0"
    }
  }
}

data "terraform_remote_state" "cluster" {
  backend = "local"
  config = {
    path = "${path.module}/../cluster/terraform.tfstate"
  }
}

locals {
  cluster  = data.terraform_remote_state.cluster.outputs
  app_host = "cjt.localtest.me"
  app_url  = "http://${local.app_host}:${local.cluster.http_host_port}"
}

provider "kubernetes" {
  host                   = local.cluster.endpoint
  cluster_ca_certificate = local.cluster.cluster_ca_certificate
  client_certificate     = local.cluster.client_certificate
  client_key             = local.cluster.client_key
}

provider "helm" {
  kubernetes = {
    host                   = local.cluster.endpoint
    cluster_ca_certificate = local.cluster.cluster_ca_certificate
    client_certificate     = local.cluster.client_certificate
    client_key             = local.cluster.client_key
  }
}

# --- The image: built locally, copied into the kind node (there is no registry). ---------------

resource "terraform_data" "image" {
  triggers_replace = [var.image_repository, var.image_tag, local.cluster.cluster_name]

  provisioner "local-exec" {
    command = "kind load docker-image ${var.image_repository}:${var.image_tag} --name ${local.cluster.cluster_name}"
  }
}

# --- Ingress controller ------------------------------------------------------------------------
# Traefik, not ingress-nginx: the Kubernetes ingress-nginx project was retired in March 2026.

resource "helm_release" "traefik" {
  name             = "traefik"
  repository       = "https://traefik.github.io/charts"
  chart            = "traefik"
  version          = "43.2.0"
  namespace        = "traefik"
  create_namespace = true
  wait             = true

  set = [
    { name = "service.spec.type", value = "NodePort" },
    { name = "ports.web.nodePort", value = "30080" },
  ]
}

# --- The app -----------------------------------------------------------------------------------

resource "kubernetes_namespace_v1" "app" {
  metadata {
    name = var.namespace
  }
}

# Generated once and kept in Terraform state (which is why the state file is never committed).
resource "random_password" "jwt_secret" {
  length  = 48
  special = false
}

resource "random_password" "postgres" {
  length  = 32
  special = false
}

resource "kubernetes_secret_v1" "app" {
  metadata {
    name      = "cjt-secrets"
    namespace = kubernetes_namespace_v1.app.metadata[0].name
  }
  data = {
    "jwt-secret"        = random_password.jwt_secret.result
    "postgres-password" = random_password.postgres.result
  }
}

resource "helm_release" "app" {
  name      = "cjt"
  chart     = "${path.module}/../../deploy/helm/cloud-job-tracker"
  namespace = kubernetes_namespace_v1.app.metadata[0].name
  wait      = true
  timeout   = 300

  values = [yamlencode({
    replicaCount = var.replicas
    image        = { repository = var.image_repository, tag = var.image_tag }
    secrets      = { existingSecret = kubernetes_secret_v1.app.metadata[0].name }
    api          = { corsOrigins = local.app_url }
    ingress      = { host = local.app_host }
  })]

  depends_on = [helm_release.traefik, terraform_data.image]
}
