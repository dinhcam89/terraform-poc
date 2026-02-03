# Terraform EKS Setup Guide

This guide provides step-by-step instructions to set up and deploy EKS clusters across dev, uat, and prod environments.

## Table of Contents

1. [Prerequisites](#prerequisites)
2. [Initial Setup](#initial-setup)
3. [Backend Configuration](#backend-configuration)
4. [Deploying Each Environment](#deploying-each-environment)
5. [Post-Deployment](#post-deployment)
6. [Useful Commands](#useful-commands)

## Prerequisites

### Required Tools

- **Terraform** >= 1.5.0: [Install Terraform](https://learn.hashicorp.com/tutorials/terraform/install-cli)
- **AWS CLI** >= 2.x: [Install AWS CLI](https://docs.aws.amazon.com/cli/latest/userguide/getting-started-install.html)
- **kubectl** >= 1.33: [Install kubectl](https://kubernetes.io/docs/tasks/tools/)
- **AWS Account** with appropriate IAM permissions

### AWS Permissions

Your AWS user/role needs permissions for:
- EC2 (VPC, subnets, security groups, NAT gateways)
- EKS (clusters, node groups)
- IAM (roles, policies)
- KMS (encryption keys)
- CloudWatch (log groups)
- S3 (state files)
- DynamoDB (state locking)

### Quick Permissions Policy

```json
{
  "Version": "2012-10-17",
  "Statement": [
    {
      "Effect": "Allow",
      "Action": [
        "ec2:*",
        "eks:*",
        "iam:*",
        "kms:*",
        "logs:*",
        "s3:*",
        "dynamodb:*",
        "autoscaling:*"
      ],
      "Resource": "*"
    }
  ]
}
```

## Initial Setup

### Step 1: Clone/Download Repository

```bash
cd /home/cam/c99
# Repository already set up in terraform/ directory
```

### Step 2: Configure AWS Credentials

```bash
aws configure

# Enter:
# AWS Access Key ID: your_access_key
# AWS Secret Access Key: your_secret_key
# Default region: us-west-2
# Default output format: json
```

### Step 3: Verify AWS Access

```bash
aws sts get-caller-identity
aws ec2 describe-regions
```

## Backend Configuration

### Step 1: Create S3 Buckets for State

Create separate buckets for each environment:

```bash
# Development bucket
aws s3api create-bucket \
  --bucket terraform-state-dev \
  --region us-west-2 \
  --create-bucket-configuration LocationConstraint=us-west-2

# UAT bucket
aws s3api create-bucket \
  --bucket terraform-state-uat \
  --region us-west-2 \
  --create-bucket-configuration LocationConstraint=us-west-2

# Production bucket (highest security)
aws s3api create-bucket \
  --bucket terraform-state-prod \
  --region us-west-2 \
  --create-bucket-configuration LocationConstraint=us-west-2
```

### Step 2: Enable Versioning on Buckets

```bash
# Enable versioning for all buckets (allows state recovery)
for bucket in terraform-state-dev terraform-state-uat terraform-state-prod; do
  aws s3api put-bucket-versioning \
    --bucket $bucket \
    --versioning-configuration Status=Enabled
done
```

### Step 3: Enable Encryption on Buckets

```bash
# Enable server-side encryption
for bucket in terraform-state-dev terraform-state-uat terraform-state-prod; do
  aws s3api put-bucket-encryption \
    --bucket $bucket \
    --server-side-encryption-configuration '{
      "Rules": [{
        "ApplyServerSideEncryptionByDefault": {
          "SSEAlgorithm": "AES256"
        }
      }]
    }'
done
```

### Step 4: Block Public Access

```bash
# Block all public access to state buckets
for bucket in terraform-state-dev terraform-state-uat terraform-state-prod; do
  aws s3api put-public-access-block \
    --bucket $bucket \
    --public-access-block-configuration \
    "BlockPublicAcls=true,IgnorePublicAcls=true,BlockPublicPolicy=true,RestrictPublicBuckets=true"
done
```

### Step 5: Create DynamoDB Table for State Locking

```bash
aws dynamodb create-table \
  --table-name terraform-locks \
  --attribute-definitions AttributeName=LockID,AttributeType=S \
  --key-schema AttributeName=LockID,KeyType=HASH \
  --provisioned-throughput ReadCapacityUnits=5,WriteCapacityUnits=5 \
  --region us-west-2

# Wait for table creation
aws dynamodb wait table-exists --table-name terraform-locks --region us-west-2

# Enable point-in-time recovery
aws dynamodb update-continuous-backups \
  --table-name terraform-locks \
  --point-in-time-recovery-specification PointInTimeRecoveryEnabled=true \
  --region us-west-2
```

### Step 6: Update Backend Configuration

Update backend.tf files with your bucket names:

```bash
# Edit these files and update bucket names if different:
# - environments/dev/main.tf (backend "s3" block)
# - environments/uat/main.tf (backend "s3" block)
# - environments/prod/main.tf (backend "s3" block)
```

## Deploying Each Environment

### Development Environment

```bash
cd environments/dev

# Update terraform.tfvars with your values
vim terraform.tfvars
# Change:
# - project_name to your project name
# - AWS region if different
# - Other parameters as needed

# Initialize Terraform
terraform init

# Validate configuration
terraform validate

# Plan deployment
terraform plan -out=tfplan

# Review plan output, then apply
terraform apply tfplan

# Wait for cluster creation (10-15 minutes)
```

### UAT Environment

```bash
cd environments/uat

# Update terraform.tfvars
vim terraform.tfvars

# Initialize, validate, plan, and apply
terraform init
terraform validate
terraform plan -out=tfplan
terraform apply tfplan

# Wait for cluster creation
```

### Production Environment

```bash
cd environments/prod

# Update terraform.tfvars with STRICT security settings
vim terraform.tfvars
# IMPORTANT:
# - Set cluster_endpoint_public_access = false
# - Add your organization IPs to allowed_cidr_blocks
# - Increase node counts for HA
# - Enable all logging

# Initialize, validate, plan, and apply
terraform init
terraform validate

# Review plan carefully for production
terraform plan -out=tfplan

# Apply with confirmation
terraform apply tfplan

# Wait for cluster creation
```

## Post-Deployment

### Step 1: Verify Cluster Creation

```bash
# Check cluster exists in AWS
aws eks describe-cluster --name myproject-dev-eks

# Get cluster status
aws eks describe-cluster \
  --name myproject-dev-eks \
  --query 'cluster.status'
```

### Step 2: Configure kubectl

```bash
# Update kubeconfig for development
aws eks update-kubeconfig \
  --region us-west-2 \
  --name myproject-dev-eks

# Verify cluster access
kubectl cluster-info
kubectl get nodes
kubectl get pods -A
```

### Step 3: Repeat for Other Environments

```bash
# UAT cluster
aws eks update-kubeconfig \
  --region us-west-2 \
  --name myproject-uat-eks

# Production cluster
aws eks update-kubeconfig \
  --region us-west-2 \
  --name myproject-prod-eks

# Switch between clusters
kubectl config use-context myproject-dev-eks@myproject-dev-eks
kubectl config use-context myproject-prod-eks@myproject-prod-eks
```

### Step 4: Install Essential Add-ons

```bash
# Install VPC CNI (already installed, but ensure latest)
kubectl apply -f https://raw.githubusercontent.com/aws/amazon-vpc-cni-k8s/master/config/v1.11/aws-k8s-cni.yaml

# Install CoreDNS
kubectl apply -f https://raw.githubusercontent.com/coredns/deployment/master/kubernetes/coredns.yaml

# Install Kube-proxy
kubectl apply -f https://raw.githubusercontent.com/kubernetes/kops/master/addons/kube-proxy/kube-proxy.yaml
```

### Step 5: Install AWS Load Balancer Controller (Optional)

```bash
# Add Helm repository
helm repo add eks https://aws.github.io/eks-charts
helm repo update

# Install ALB Controller
helm install aws-load-balancer-controller eks/aws-load-balancer-controller \
  -n kube-system \
  --set clusterName=myproject-dev-eks
```

## Useful Commands

### Terraform Commands

```bash
# Validate Terraform configuration
terraform validate

# Format Terraform files
terraform fmt -recursive

# Show current state
terraform show

# Show specific resource
terraform state show 'module.eks_cluster.aws_eks_cluster.main'

# Output specific value
terraform output cluster_endpoint

# Destroy specific resource
terraform destroy -target='module.eks_node_group'
```

### AWS EKS Commands

```bash
# List all clusters
aws eks list-clusters

# Get cluster details
aws eks describe-cluster --name myproject-dev-eks

# Get node group details
aws eks describe-nodegroup \
  --cluster-name myproject-dev-eks \
  --nodegroup-name general

# Scale node group
aws eks update-nodegroup-config \
  --cluster-name myproject-dev-eks \
  --nodegroup-name general \
  --scaling-config minSize=1,maxSize=10,desiredSize=3
```

### Kubernetes Commands

```bash
# Get cluster info
kubectl cluster-info
kubectl get nodes
kubectl top nodes

# Get pod status
kubectl get pods -A
kubectl get pods -n kube-system

# View logs
kubectl logs -n kube-system deployment/coredns

# Describe node
kubectl describe node <node-name>

# Get kubeconfig contexts
kubectl config get-contexts
kubectl config current-context
```

### CloudWatch Logs

```bash
# Tail cluster logs
aws logs tail /aws/eks/myproject-dev-eks --follow

# Get specific log type (api, audit, authenticator, etc.)
aws logs tail /aws/eks/myproject-dev-eks/api --follow

# List log groups
aws logs describe-log-groups --query 'logGroups[*].logGroupName'
```

## Troubleshooting

### Terraform State Lock

```bash
# Check for locks
aws dynamodb scan --table-name terraform-locks

# Force unlock (use with caution!)
terraform force-unlock <LOCK_ID>
```

### Cluster Creation Failing

```bash
# Check VPC and subnets
aws ec2 describe-vpcs
aws ec2 describe-subnets --filters "Name=tag:Environment,Values=dev"

# Check security groups
aws ec2 describe-security-groups --filters "Name=tag:Name,Values=*dev-cluster-sg"

# Check IAM roles
aws iam list-roles --query 'Roles[?contains(RoleName, `dev`)]'
```

### Node Group Not Ready

```bash
# Check node group status
aws eks describe-nodegroup \
  --cluster-name myproject-dev-eks \
  --nodegroup-name general

# Check Auto Scaling Group
aws autoscaling describe-auto-scaling-groups \
  --auto-scaling-group-names <ASG-name>

# Check EC2 instances
aws ec2 describe-instances \
  --filters "Name=tag:eks:nodegroup-name,Values=general"
```

### kubectl Access Issues

```bash
# Check current user
aws sts get-caller-identity

# Re-create kubeconfig
rm ~/.kube/config
aws eks update-kubeconfig --region us-west-2 --name myproject-dev-eks

# Check certificate
kubectl auth can-i get pods
```

## Cleanup

### Remove Single Environment

```bash
cd environments/dev
terraform destroy

# Or specific resources:
terraform destroy -target='module.eks_node_group'
terraform destroy -target='module.eks_cluster'
```

### Remove All Environments

```bash
for env in dev uat prod; do
  cd environments/$env
  terraform destroy
  cd ../..
done
```

### Remove Backend Resources

```bash
# Delete DynamoDB table
aws dynamodb delete-table --table-name terraform-locks

# Delete S3 buckets (empty first)
for bucket in terraform-state-dev terraform-state-uat terraform-state-prod; do
  aws s3 rm s3://$bucket --recursive
  aws s3api delete-bucket --bucket $bucket
done
```

## Next Steps

1. Deploy applications to your EKS clusters
2. Set up monitoring with Prometheus/Grafana
3. Configure ingress controllers
4. Implement CI/CD pipelines
5. Set up backup and disaster recovery

For more information, see [README.md](README.md)
