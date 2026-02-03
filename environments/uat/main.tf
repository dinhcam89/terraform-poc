terraform {
  required_version = ">= 1.5.0"

  required_providers {
    aws = {
      source  = "hashicorp/aws"
      version = "~> 5.0"
    }
  }

  backend "s3" {
    bucket         = "terraform-state-uat"  # CHANGE: Update to your bucket name
    key            = "eks/uat/terraform.tfstate"
    region         = "us-west-2"            # CHANGE: Update to your region
    encrypt        = true
    dynamodb_table = "terraform-locks"      # CHANGE: Create this table first
  }
}

provider "aws" {
  region = var.aws_region

  default_tags {
    tags = local.common_tags
  }
}

# Import shared variables and locals
module "shared" {
  source = "../../shared"

  aws_region                      = var.aws_region
  environment                     = var.environment
  project_name                    = var.project_name
  vpc_cidr                        = var.vpc_cidr
  availability_zones              = var.availability_zones
  private_subnets                 = var.private_subnets
  public_subnets                  = var.public_subnets
  kubernetes_version              = var.kubernetes_version
  cluster_endpoint_private_access = var.cluster_endpoint_private_access
  cluster_endpoint_public_access  = var.cluster_endpoint_public_access
  enable_cluster_autoscaling      = var.enable_cluster_autoscaling
  enable_cluster_logging          = var.enable_cluster_logging
  cluster_log_types              = var.cluster_log_types
  log_retention_days             = var.log_retention_days
  node_group_min_size            = var.node_group_min_size
  node_group_max_size            = var.node_group_max_size
  node_group_desired_size        = var.node_group_desired_size
  node_instance_types            = var.node_instance_types
  node_disk_size                 = var.node_disk_size
  node_labels                    = var.node_labels
  enable_ssm_access              = var.enable_ssm_access
  enable_kms_encryption          = var.enable_kms_encryption
  enable_nat_gateway             = var.enable_nat_gateway
  single_nat_gateway             = var.single_nat_gateway
  tags                           = var.tags
}

# KMS module for encryption
module "kms" {
  count  = local.enable_kms ? 1 : 0
  source = "../../modules/kms"

  name_prefix  = local.name_prefix
  cluster_name = local.cluster_name
  tags         = local.common_tags
}

# VPC module
module "vpc" {
  source = "../../modules/vpc"

  name_prefix      = local.name_prefix
  cluster_name     = local.cluster_name
  vpc_cidr         = var.vpc_cidr
  azs              = local.azs
  private_subnets = var.private_subnets
  public_subnets  = var.public_subnets

  enable_nat_gateway = var.enable_nat_gateway
  single_nat_gateway = var.single_nat_gateway
  log_retention_days = var.log_retention_days

  tags = local.common_tags
}

# Security Groups module
module "security_groups" {
  source = "../../modules/security_groups"

  name_prefix              = local.name_prefix
  cluster_name             = local.cluster_name
  vpc_id                   = module.vpc.vpc_id
  allowed_cidr_blocks      = var.allowed_cidr_blocks
  tags                     = local.common_tags
}

# EKS Cluster module
module "eks_cluster" {
  source = "../../modules/eks_cluster"

  name_prefix                     = local.name_prefix
  cluster_name                    = local.cluster_name
  kubernetes_version              = var.kubernetes_version
  subnet_ids                      = module.vpc.private_subnets
  cluster_security_group_id       = module.security_groups.cluster_security_group_id
  cluster_endpoint_private_access = var.cluster_endpoint_private_access
  cluster_endpoint_public_access  = var.cluster_endpoint_public_access
  cluster_endpoint_public_access_cidrs = var.cluster_endpoint_public_access_cidrs
  enable_cluster_logging          = var.enable_cluster_logging
  cluster_log_types              = var.cluster_log_types
  log_retention_days             = var.log_retention_days
  kms_key_arn                    = local.enable_kms ? module.kms[0].key_arn : null

  tags = local.common_tags

  depends_on = [module.vpc, module.security_groups]
}

# EKS Node Group module
module "eks_node_group" {
  source = "../../modules/eks_node_group"

  name_prefix       = local.name_prefix
  cluster_name      = local.cluster_name
  node_group_name   = var.node_group_name
  kubernetes_version = var.kubernetes_version
  subnet_ids        = module.vpc.private_subnets
  node_security_group_id = module.security_groups.node_security_group_id
  
  min_size     = var.node_group_min_size
  max_size     = var.node_group_max_size
  desired_size = var.node_group_desired_size
  instance_types = var.node_instance_types
  disk_size    = var.node_disk_size
  labels       = local.node_labels
  
  enable_ssm_access = var.enable_ssm_access
  kms_key_arn      = local.enable_kms ? module.kms[0].key_arn : null

  tags = local.common_tags

  depends_on = [module.eks_cluster]
}

# Locals for environment-specific values
locals {
  enable_kms         = var.enable_kms_encryption
  name_prefix        = "${var.project_name}-${var.environment}"
  cluster_name       = "${var.project_name}-${var.environment}-eks"
  common_tags        = module.shared.common_tags
  azs                = module.shared.azs
  node_labels        = module.shared.node_labels
}
