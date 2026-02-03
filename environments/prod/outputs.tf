output "cluster_id" {
  description = "EKS cluster ID"
  value       = module.eks_cluster.cluster_id
}

output "cluster_arn" {
  description = "EKS cluster ARN"
  value       = module.eks_cluster.cluster_arn
}

output "cluster_endpoint" {
  description = "EKS cluster endpoint"
  value       = module.eks_cluster.cluster_endpoint
}

output "cluster_version" {
  description = "EKS cluster Kubernetes version"
  value       = module.eks_cluster.cluster_version
}

output "cluster_security_group_id" {
  description = "Cluster security group ID"
  value       = module.security_groups.cluster_security_group_id
}

output "node_security_group_id" {
  description = "Node security group ID"
  value       = module.security_groups.node_security_group_id
}

output "vpc_id" {
  description = "VPC ID"
  value       = module.vpc.vpc_id
}

output "private_subnets" {
  description = "Private subnet IDs"
  value       = module.vpc.private_subnets
}

output "public_subnets" {
  description = "Public subnet IDs"
  value       = module.vpc.public_subnets
}

output "node_group_id" {
  description = "EKS node group ID"
  value       = module.eks_node_group.node_group_id
}

output "node_iam_role_arn" {
  description = "Node IAM role ARN"
  value       = module.eks_node_group.node_iam_role_arn
}

output "cluster_certificate_authority" {
  description = "Cluster certificate authority data"
  value       = module.eks_cluster.cluster_certificate_authority
  sensitive   = true
}

output "kms_key_id" {
  description = "KMS key ID for encryption"
  value       = module.kms.key_id
}

output "kms_key_arn" {
  description = "KMS key ARN for encryption"
  value       = module.kms.key_arn
}
