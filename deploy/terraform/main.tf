# Azure Container Apps deployment for the MCP server (sketch).
# Written for this project but NOT yet applied or validated against a real subscription.
# Ingress is internal-only on purpose: the server has no authentication yet (see docs/mcp-notes.md).

terraform {
  required_providers {
    azurerm = { source = "hashicorp/azurerm", version = "~> 4.0" }
  }
}

provider "azurerm" {
  features {}
}

variable "location" { default = "uksouth" }
variable "image"    { description = "Container image, e.g. myregistry.azurecr.io/interview-insights-mcp:0.1" }

resource "azurerm_resource_group" "rg" {
  name     = "rg-interview-insights"
  location = var.location
}

resource "azurerm_log_analytics_workspace" "logs" {
  name                = "log-interview-insights"
  location            = azurerm_resource_group.rg.location
  resource_group_name = azurerm_resource_group.rg.name
  sku                 = "PerGB2018"
  retention_in_days   = 30
}

resource "azurerm_container_app_environment" "env" {
  name                       = "cae-interview-insights"
  location                   = azurerm_resource_group.rg.location
  resource_group_name        = azurerm_resource_group.rg.name
  log_analytics_workspace_id = azurerm_log_analytics_workspace.logs.id
}

resource "azurerm_container_app" "mcp" {
  name                         = "ca-interview-insights-mcp"
  container_app_environment_id = azurerm_container_app_environment.env.id
  resource_group_name          = azurerm_resource_group.rg.name
  revision_mode                = "Single"

  template {
    min_replicas = 0
    max_replicas = 2
    container {
      name   = "mcp"
      image  = var.image
      cpu    = 0.25
      memory = "0.5Gi"
    }
  }

  ingress {
    external_enabled = false   # internal only until auth is added
    target_port      = 8000
    traffic_weight {
      latest_revision = true
      percentage      = 100
    }
  }
}
