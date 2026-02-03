terraform {
  required_version = ">= 1.5.0"
  required_providers {
    aws = {
      source  = "hashicorp/aws"
      version = "~> 5.0"
    }
  }
}

# Cluster security group
resource "aws_security_group" "cluster" {
  name_prefix = "${var.name_prefix}-cluster-"
  description = "Security group for ${var.cluster_name} EKS cluster control plane"
  vpc_id      = var.vpc_id

  tags = merge(
    var.tags,
    {
      Name = "${var.name_prefix}-cluster-sg"
    }
  )
}

# Allow cluster to communicate with nodes
resource "aws_security_group_rule" "cluster_ingress_node" {
  type              = "ingress"
  from_port         = 443
  to_port           = 443
  protocol          = "tcp"
  cidr_blocks       = var.node_security_group_ids != null ? null : var.allowed_cidr_blocks
  source_security_group_id = var.node_security_group_ids != null ? var.node_security_group_ids[0] : null
  security_group_id = aws_security_group.cluster.id

  description = "Allow nodes to communicate with cluster API"
}

# Cluster egress to anywhere
resource "aws_security_group_rule" "cluster_egress" {
  type              = "egress"
  from_port         = 0
  to_port           = 65535
  protocol          = "tcp"
  cidr_blocks       = ["0.0.0.0/0"]
  security_group_id = aws_security_group.cluster.id
  description       = "Allow all outbound traffic from cluster"
}

# Node security group
resource "aws_security_group" "node" {
  name_prefix = "${var.name_prefix}-node-"
  description = "Security group for ${var.cluster_name} EKS worker nodes"
  vpc_id      = var.vpc_id

  tags = merge(
    var.tags,
    {
      Name = "${var.name_prefix}-node-sg"
    }
  )
}

# Nodes can communicate with each other
resource "aws_security_group_rule" "node_ingress_self" {
  type              = "ingress"
  from_port         = 0
  to_port           = 65535
  protocol          = "-1"
  self              = true
  security_group_id = aws_security_group.node.id
  description       = "Allow nodes to communicate with each other"
}

# Nodes can communicate with cluster
resource "aws_security_group_rule" "node_ingress_cluster" {
  type                     = "ingress"
  from_port                = 1025
  to_port                  = 65535
  protocol                 = "tcp"
  source_security_group_id = aws_security_group.cluster.id
  security_group_id        = aws_security_group.node.id
  description              = "Allow nodes to communicate with cluster"
}

# Nodes can communicate with cluster on port 443
resource "aws_security_group_rule" "node_ingress_cluster_https" {
  type                     = "ingress"
  from_port                = 443
  to_port                  = 443
  protocol                 = "tcp"
  source_security_group_id = aws_security_group.cluster.id
  security_group_id        = aws_security_group.node.id
  description              = "Allow nodes to receive API calls from cluster control plane"
}

# Node egress
resource "aws_security_group_rule" "node_egress" {
  type              = "egress"
  from_port         = 0
  to_port           = 0
  protocol          = "-1"
  cidr_blocks       = ["0.0.0.0/0"]
  security_group_id = aws_security_group.node.id
  description       = "Allow all outbound traffic from nodes"
}

# Pod security group (optional, for fine-grained pod networking)
resource "aws_security_group" "pod" {
  name_prefix = "${var.name_prefix}-pod-"
  description = "Security group for ${var.cluster_name} EKS pods"
  vpc_id      = var.vpc_id

  tags = merge(
    var.tags,
    {
      Name = "${var.name_prefix}-pod-sg"
    }
  )
}

# Pods can communicate with each other
resource "aws_security_group_rule" "pod_ingress_self" {
  type              = "ingress"
  from_port         = 0
  to_port           = 65535
  protocol          = "-1"
  self              = true
  security_group_id = aws_security_group.pod.id
  description       = "Allow pods to communicate with each other"
}

# Pod egress
resource "aws_security_group_rule" "pod_egress" {
  type              = "egress"
  from_port         = 0
  to_port           = 0
  protocol          = "-1"
  cidr_blocks       = ["0.0.0.0/0"]
  security_group_id = aws_security_group.pod.id
  description       = "Allow all outbound traffic from pods"
}
