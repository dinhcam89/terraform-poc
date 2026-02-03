output "key_id" {
  description = "The KMS key ID"
  value       = aws_kms_key.eks.id
}

output "key_arn" {
  description = "The ARN of the KMS key"
  value       = aws_kms_key.eks.arn
}

output "alias_name" {
  description = "The alias name of the KMS key"
  value       = aws_kms_alias.eks.name
}
