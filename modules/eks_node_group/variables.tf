variable "name_prefix" {
  description = "Prefix for resource names"
  type        = string
}

variable "cluster_name" {
  description = "Name of the EKS cluster"
  type        = string
}

variable "node_group_name" {
  description = "Name of the EKS managed node group"
  type        = string
}

variable "kubernetes_version" {
  description = "Kubernetes version for the nodes"
  type        = string
}

variable "subnet_ids" {
  description = "List of subnet IDs to launch nodes in"
  type        = list(string)
}

variable "node_security_group_id" {
  description = "Security group ID for the nodes"
  type        = string
}

variable "min_size" {
  description = "Minimum number of worker nodes"
  type        = number
  default     = 1
  validation {
    condition     = var.min_size >= 1
    error_message = "Minimum size must be at least 1."
  }
}

variable "max_size" {
  description = "Maximum number of worker nodes"
  type        = number
  default     = 5
  validation {
    condition     = var.max_size >= var.min_size
    error_message = "Maximum size must be greater than or equal to minimum size."
  }
}

variable "desired_size" {
  description = "Desired number of worker nodes"
  type        = number
  default     = 2
}

variable "instance_types" {
  description = "List of instance types for the node group"
  type        = list(string)
  default     = ["t3.medium"]
}

variable "disk_size" {
  description = "Disk size in GiB for worker nodes"
  type        = number
  default     = 50
  validation {
    condition     = var.disk_size >= 20
    error_message = "Disk size must be at least 20 GiB."
  }
}

variable "ami_type" {
  description = "Type of Amazon Machine Image (AMI) associated with the EKS Node Group"
  type        = string
  default     = "AL2_x86_64"
  validation {
    condition     = contains(["AL2_x86_64", "AL2_x86_64_GPU", "AL2_ARM_64"], var.ami_type)
    error_message = "AMI type must be AL2_x86_64, AL2_x86_64_GPU, or AL2_ARM_64."
  }
}

variable "capacity_type" {
  description = "Type of capacity (on-demand or spot)"
  type        = string
  default     = "on-demand"
  validation {
    condition     = contains(["on-demand", "spot"], var.capacity_type)
    error_message = "Capacity type must be on-demand or spot."
  }
}

variable "labels" {
  description = "Key-value mapping of Kubernetes labels"
  type        = map(string)
  default     = {}
}

variable "taints" {
  description = "List of Kubernetes taints to apply to nodes"
  type = list(object({
    key    = string
    value  = string
    effect = string
  }))
  default = []
}

variable "enable_ssm_access" {
  description = "Enable AWS Systems Manager access to nodes"
  type        = bool
  default     = true
}

variable "kms_key_arn" {
  description = "ARN of the KMS key to use for encryption"
  type        = string
  default     = null
}

variable "tags" {
  description = "Tags to apply to resources"
  type        = map(string)
  default     = {}
}
