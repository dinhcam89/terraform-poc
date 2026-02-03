terraform {
  required_version = ">= 1.5.0"
  required_providers {
    aws = {
      source  = "hashicorp/aws"
      version = "~> 5.0"
    }
  }
}

# IAM role for EC2 instances in the node group
resource "aws_iam_role" "node" {
  name_prefix = "${var.name_prefix}-eks-node-"
  description = "IAM role for EKS node group"

  assume_role_policy = jsonencode({
    Version = "2012-10-17"
    Statement = [
      {
        Action = "sts:AssumeRole"
        Effect = "Allow"
        Principal = {
          Service = "ec2.amazonaws.com"
        }
      }
    ]
  })

  tags = var.tags
}

# Attach required EKS worker node policy
resource "aws_iam_role_policy_attachment" "node_policy" {
  policy_arn = "arn:aws:iam::aws:policy/AmazonEKSWorkerNodePolicy"
  role       = aws_iam_role.node.name
}

# Attach CNI policy for networking
resource "aws_iam_role_policy_attachment" "node_cni_policy" {
  policy_arn = "arn:aws:iam::aws:policy/AmazonEKS_CNI_Policy"
  role       = aws_iam_role.node.name
}

# Attach container registry policy for image pulling
resource "aws_iam_role_policy_attachment" "node_container_registry" {
  policy_arn = "arn:aws:iam::aws:policy/AmazonEC2ContainerRegistryReadOnly"
  role       = aws_iam_role.node.name
}

# Attach SSM policy for Systems Manager access
resource "aws_iam_role_policy_attachment" "node_ssm_policy" {
  count      = var.enable_ssm_access ? 1 : 0
  policy_arn = "arn:aws:iam::aws:policy/AmazonSSMManagedInstanceCore"
  role       = aws_iam_role.node.name
}

# KMS policy for node access to encrypted volumes
resource "aws_iam_role_policy" "node_kms" {
  count  = var.kms_key_arn != null ? 1 : 0
  name   = "${var.name_prefix}-node-kms"
  role   = aws_iam_role.node.id
  policy = jsonencode({
    Version = "2012-10-17"
    Statement = [
      {
        Effect = "Allow"
        Action = [
          "kms:Decrypt",
          "kms:GenerateDataKey",
          "kms:CreateGrant"
        ]
        Resource = var.kms_key_arn
      }
    ]
  })
}

# EKS Managed Node Group
resource "aws_eks_node_group" "main" {
  cluster_name    = var.cluster_name
  node_group_name = var.node_group_name
  node_role_arn   = aws_iam_role.node.arn
  subnet_ids      = var.subnet_ids
  version         = var.kubernetes_version

  # Capacity configuration
  scaling_config {
    min_size     = var.min_size
    max_size     = var.max_size
    desired_size = var.desired_size
  }

  # Instance configuration
  instance_types = var.instance_types
  disk_size      = var.disk_size
  
  # Security group for nodes
  security_groups = [var.node_security_group_id]

  # Labels for the nodes
  labels = var.labels

  # Taints for advanced scheduling (optional)
  dynamic "taint" {
    for_each = var.taints
    content {
      key    = taint.value.key
      value  = taint.value.value
      effect = taint.value.effect
    }
  }

  # Use latest AMI version
  ami_type = var.ami_type

  # Capacity type (on-demand or spot)
  capacity_type = var.capacity_type

  # Enable IMDSv2 for enhanced security
  metadata_options {
    http_endpoint               = "enabled"
    http_tokens                 = "required"
    http_put_response_hop_limit = 2
  }

  # Block device mappings for encrypted storage
  dynamic "block_device_mappings" {
    for_each = var.kms_key_arn != null ? [1] : []
    content {
      device_name = "/dev/xvda"
      ebs {
        volume_size           = var.disk_size
        volume_type           = "gp3"
        encrypted             = true
        kms_key_id            = var.kms_key_arn
        delete_on_termination = true
      }
    }
  }

  tags = merge(
    var.tags,
    {
      Name = "${var.name_prefix}-node-group"
    }
  )

  depends_on = [
    aws_iam_role_policy_attachment.node_policy,
    aws_iam_role_policy_attachment.node_cni_policy,
    aws_iam_role_policy_attachment.node_container_registry
  ]

  lifecycle {
    create_before_destroy = true
  }
}
