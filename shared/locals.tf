locals {
  common_tags = merge(
    var.tags,
    {
      Environment = var.environment
      Project     = var.project_name
      ManagedBy   = "Terraform"
      CreatedDate = formatdate("YYYY-MM-DD", timestamp())
    }
  )

  # Naming convention for all resources
  name_prefix = "${var.project_name}-${var.environment}"

  # Environment-specific settings
  is_prod       = var.environment == "prod"
  is_uat        = var.environment == "uat"
  is_dev        = var.environment == "dev"
  is_production = local.is_prod

  # Auto-adjust NAT gateway strategy based on environment
  single_nat = local.is_dev ? true : var.single_nat_gateway

  # Cluster settings
  cluster_version = var.kubernetes_version
  
  # Node group settings
  node_labels = merge(
    var.node_labels,
    {
      Environment = var.environment
      ManagedBy   = "Terraform"
    }
  )

  # Availability zones (auto-detect if not provided)
  azs = length(var.availability_zones) > 0 ? var.availability_zones : slice(
    data.aws_availability_zones.available.names,
    0,
    3
  )
}

# Data source to get available AZs in the region
data "aws_availability_zones" "available" {
  state = "available"
}
