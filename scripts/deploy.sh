#!/bin/bash
# Deploy Terraform configuration for specified environment
# Usage: ./deploy.sh [dev|uat|prod]

set -e

ENVIRONMENT=${1:-dev}
SCRIPT_DIR=$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)
TERRAFORM_DIR=$(dirname "$SCRIPT_DIR")
ENV_DIR="$TERRAFORM_DIR/environments/$ENVIRONMENT"

# Validate environment
if [[ ! "$ENVIRONMENT" =~ ^(dev|uat|prod)$ ]]; then
  echo "Error: Invalid environment '$ENVIRONMENT'"
  echo "Usage: ./deploy.sh [dev|uat|prod]"
  exit 1
fi

if [[ ! -d "$ENV_DIR" ]]; then
  echo "Error: Environment directory not found: $ENV_DIR"
  exit 1
fi

echo "================================"
echo "Terraform EKS Deployment"
echo "================================"
echo "Environment: $ENVIRONMENT"
echo "Directory: $ENV_DIR"
echo ""

cd "$ENV_DIR"

# Initialize if needed
if [[ ! -d ".terraform" ]]; then
  echo "Initializing Terraform..."
  terraform init
  echo ""
fi

# Validate configuration
echo "Validating configuration..."
terraform validate
echo "  ✓ Configuration is valid"
echo ""

# Plan deployment
echo "Planning deployment..."
terraform plan -out=tfplan
echo ""

# Ask for confirmation
read -p "Do you want to apply these changes? (yes/no): " -r
echo ""

if [[ $REPLY =~ ^[Yy][Ee][Ss]$ ]]; then
  echo "Applying changes..."
  terraform apply tfplan
  
  echo ""
  echo "================================"
  echo "Deployment Complete!"
  echo "================================"
  echo ""
  echo "Cluster Information:"
  terraform output
  echo ""
  echo "Configure kubectl:"
  CLUSTER_NAME=$(terraform output -raw cluster_id)
  echo "  aws eks update-kubeconfig --region us-west-2 --name $CLUSTER_NAME"
else
  echo "Deployment cancelled"
  rm -f tfplan
fi
