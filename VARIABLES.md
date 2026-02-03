# Terraform Variable Reference

This document provides a comprehensive reference for all variables used in the EKS Terraform configuration.

## Shared Variables (shared/variables.tf)

Variables that are common across all modules and environments.

### AWS Configuration

| Variable | Type | Default | Description |
|----------|------|---------|-------------|
| `aws_region` | string | us-west-2 | AWS region where resources will be deployed |
| `environment` | string | - | Environment name: dev, uat, or prod (required) |
| `project_name` | string | - | Project name used for resource naming (required) |

### VPC & Networking

| Variable | Type | Default | Description |
|----------|------|---------|-------------|
| `vpc_cidr` | string | 10.0.0.0/16 | CIDR block for the VPC |
| `availability_zones` | list(string) | [] | Availability zones (auto-detected if empty) |
| `private_subnets` | list(string) | - | CIDR blocks for private subnets (required) |
| `public_subnets` | list(string) | - | CIDR blocks for public subnets (required) |
| `enable_nat_gateway` | bool | true | Enable NAT Gateway for private subnets |
| `single_nat_gateway` | bool | false | Use single NAT Gateway for cost optimization |

### Kubernetes & EKS

| Variable | Type | Default | Description |
|----------|------|---------|-------------|
| `kubernetes_version` | string | 1.33 | Kubernetes version for the cluster |
| `cluster_endpoint_private_access` | bool | true | Enable private API server endpoint |
| `cluster_endpoint_public_access` | bool | true | Enable public API server endpoint |

### Cluster Logging

| Variable | Type | Default | Description |
|----------|------|---------|-------------|
| `enable_cluster_logging` | bool | true | Enable control plane logging |
| `cluster_log_types` | list(string) | [api, audit, authenticator, controllerManager, scheduler] | Logging types to enable |
| `log_retention_days` | number | 7 | CloudWatch log retention in days |

### Node Group Configuration

| Variable | Type | Default | Description |
|----------|------|---------|-------------|
| `node_group_name` | string | general | Name of the managed node group |
| `node_group_min_size` | number | 1 | Minimum number of nodes |
| `node_group_max_size` | number | 5 | Maximum number of nodes |
| `node_group_desired_size` | number | 2 | Desired number of nodes |
| `node_instance_types` | list(string) | [t3.medium] | EC2 instance types for nodes |
| `node_disk_size` | number | 50 | Disk size in GB for nodes |
| `node_labels` | map(string) | {} | Kubernetes labels for nodes |

### Security

| Variable | Type | Default | Description |
|----------|------|---------|-------------|
| `enable_ssm_access` | bool | true | Enable AWS Systems Manager access |
| `enable_kms_encryption` | bool | true | Enable KMS encryption |
| `enable_cluster_autoscaling` | bool | true | Enable Cluster Autoscaler |

### Additional

| Variable | Type | Default | Description |
|----------|------|---------|-------------|
| `tags` | map(string) | {} | Additional tags for all resources |

## Environment-Specific Variables

Variables specific to dev, uat, or prod environments.

### Development (dev/variables.tf)

All variables from shared, plus:

```hcl
# These override shared defaults for development
cluster_endpoint_public_access = true
single_nat_gateway = true  # Cost optimization
```

### UAT (uat/variables.tf)

All variables from shared, plus:

```hcl
# Default log retention: 30 days
# Default node count: 3-8 (desired: 4)
# Multiple NAT gateways for HA
```

### Production (prod/variables.tf)

All variables from shared, plus:

```hcl
# cluster_endpoint_public_access = false  # Private only
# enable_kms_encryption = true  # Required
# log_retention_days = 90  # Longer retention
# Multiple NAT gateways for HA
```

## Module Variables

### VPC Module

| Variable | Type | Required | Description |
|----------|------|----------|-------------|
| `name_prefix` | string | Yes | Prefix for resource names |
| `cluster_name` | string | Yes | EKS cluster name |
| `vpc_cidr` | string | Yes | VPC CIDR block |
| `azs` | list(string) | Yes | Availability zones |
| `private_subnets` | list(string) | Yes | Private subnet CIDRs |
| `public_subnets` | list(string) | Yes | Public subnet CIDRs |
| `enable_nat_gateway` | bool | No | Enable NAT Gateway |
| `single_nat_gateway` | bool | No | Use single NAT Gateway |
| `log_retention_days` | number | No | VPC Flow Log retention |
| `tags` | map(string) | No | Resource tags |

### EKS Cluster Module

| Variable | Type | Required | Description |
|----------|------|----------|-------------|
| `name_prefix` | string | Yes | Prefix for resource names |
| `cluster_name` | string | Yes | Cluster name |
| `kubernetes_version` | string | No | K8s version (default: 1.33) |
| `subnet_ids` | list(string) | Yes | Subnets for cluster |
| `cluster_security_group_id` | string | Yes | Cluster security group |
| `cluster_endpoint_private_access` | bool | No | Private endpoint (default: true) |
| `cluster_endpoint_public_access` | bool | No | Public endpoint (default: true) |
| `cluster_endpoint_public_access_cidrs` | list(string) | No | CIDRs for public access |
| `enable_cluster_logging` | bool | No | Enable logging (default: true) |
| `cluster_log_types` | list(string) | No | Log types to enable |
| `log_retention_days` | number | No | Log retention in days |
| `kms_key_arn` | string | No | KMS key ARN for encryption |
| `tags` | map(string) | No | Resource tags |

### EKS Node Group Module

| Variable | Type | Required | Description |
|----------|------|----------|-------------|
| `name_prefix` | string | Yes | Prefix for resource names |
| `cluster_name` | string | Yes | Cluster name |
| `node_group_name` | string | Yes | Node group name |
| `kubernetes_version` | string | Yes | K8s version |
| `subnet_ids` | list(string) | Yes | Subnets for nodes |
| `node_security_group_id` | string | Yes | Node security group |
| `min_size` | number | No | Minimum nodes (default: 1) |
| `max_size` | number | No | Maximum nodes (default: 5) |
| `desired_size` | number | No | Desired nodes (default: 2) |
| `instance_types` | list(string) | No | Instance types (default: [t3.medium]) |
| `disk_size` | number | No | Disk size in GB (default: 50) |
| `ami_type` | string | No | AMI type (default: AL2_x86_64) |
| `capacity_type` | string | No | on-demand or spot (default: on-demand) |
| `labels` | map(string) | No | K8s labels |
| `taints` | list(object) | No | K8s taints |
| `enable_ssm_access` | bool | No | SSM access (default: true) |
| `kms_key_arn` | string | No | KMS key ARN |
| `tags` | map(string) | No | Resource tags |

### Security Groups Module

| Variable | Type | Required | Description |
|----------|------|----------|-------------|
| `name_prefix` | string | Yes | Prefix for resource names |
| `cluster_name` | string | Yes | Cluster name |
| `vpc_id` | string | Yes | VPC ID |
| `node_security_group_ids` | list(string) | No | Node security group IDs |
| `allowed_cidr_blocks` | list(string) | No | Allowed CIDR blocks |
| `tags` | map(string) | No | Resource tags |

### KMS Module

| Variable | Type | Required | Description |
|----------|------|----------|-------------|
| `name_prefix` | string | Yes | Prefix for resource names |
| `cluster_name` | string | Yes | Cluster name |
| `deletion_window_in_days` | number | No | Key deletion window (7-30, default: 10) |
| `tags` | map(string) | No | Resource tags |

## Environment Configuration Examples

### Development (dev/terraform.tfvars)

```hcl
aws_region               = "us-west-2"
environment              = "dev"
project_name             = "myproject"
vpc_cidr                 = "10.0.0.0/16"
availability_zones       = ["us-west-2a", "us-west-2b", "us-west-2c"]
private_subnets          = ["10.0.1.0/24", "10.0.2.0/24", "10.0.3.0/24"]
public_subnets           = ["10.0.101.0/24", "10.0.102.0/24", "10.0.103.0/24"]
kubernetes_version       = "1.33"
node_group_min_size      = 2
node_group_max_size      = 5
node_group_desired_size  = 2
node_instance_types      = ["t3.medium"]
single_nat_gateway       = true
enable_kms_encryption    = false
```

### Production (prod/terraform.tfvars)

```hcl
aws_region                     = "us-west-2"
environment                    = "prod"
project_name                   = "myproject"
vpc_cidr                       = "10.2.0.0/16"
availability_zones             = ["us-west-2a", "us-west-2b", "us-west-2c"]
private_subnets                = ["10.2.1.0/24", "10.2.2.0/24", "10.2.3.0/24"]
public_subnets                 = ["10.2.101.0/24", "10.2.102.0/24", "10.2.103.0/24"]
kubernetes_version             = "1.33"
cluster_endpoint_public_access = false
cluster_endpoint_private_access = true
node_group_min_size            = 3
node_group_max_size            = 15
node_group_desired_size        = 6
node_instance_types            = ["m5.xlarge", "m5.2xlarge"]
log_retention_days             = 90
single_nat_gateway             = false
enable_kms_encryption          = true
```

## Default Values by Environment

| Setting | Dev | UAT | Prod |
|---------|-----|-----|------|
| Instance Type | t3.medium | t3.large | m5.xlarge |
| Min/Max/Desired Nodes | 2/5/2 | 3/8/4 | 3/15/6 |
| Log Retention (days) | 7 | 30 | 90 |
| NAT Gateway | Single | Multiple | Multiple |
| KMS Encryption | Optional | Enabled | Required |
| Public API Access | Yes | Yes | No |
| Disk Size | 50 GB | 60 GB | 100 GB |

## Validation Rules

Variables have built-in validation:

```hcl
# Environment must be dev, uat, or prod
variable "environment" {
  validation {
    condition = contains(["dev", "uat", "prod"], var.environment)
  }
}

# Node min/max sizing
variable "node_group_max_size" {
  validation {
    condition = var.node_group_max_size >= var.node_group_min_size
  }
}

# Valid log retention values
variable "log_retention_days" {
  validation {
    condition = contains([1, 3, 5, 7, 14, 30, 60, 90, ...], var.log_retention_days)
  }
}
```
