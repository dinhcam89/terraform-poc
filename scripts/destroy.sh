#!/bin/bash
# Destroy Terraform resources for specified environment
# Usage: ./destroy.sh [dev|uat|prod]

set -e

ENVIRONMENT=${1:-dev}
SCRIPT_DIR=$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)
TERRAFORM_DIR=$(dirname "$SCRIPT_DIR")
ENV_DIR="$TERRAFORM_DIR/environments/$ENVIRONMENT"

# Validate environment
if [[ ! "$ENVIRONMENT" =~ ^(dev|uat|prod)$ ]]; then
  echo "Error: Invalid environment '$ENVIRONMENT'"
  echo "Usage: ./destroy.sh [dev|uat|prod]"
  exit 1
fi

if [[ ! -d "$ENV_DIR" ]]; then
  echo "Error: Environment directory not found: $ENV_DIR"
  exit 1
fi

echo "================================"
echo "⚠️  TERRAFORM DESTROY WARNING"
echo "================================"
echo "Environment: $ENVIRONMENT"
echo ""
echo "This will PERMANENTLY DELETE:"
echo "  - EKS Cluster"
echo "  - All worker nodes"
echo "  - VPC and subnets"
echo "  - Security groups"
echo "  - KMS keys"
echo "  - CloudWatch logs"
echo ""
echo "All running applications and data will be lost!"
echo ""

# Ask for confirmation
read -p "Type 'destroy $ENVIRONMENT' to confirm: " -r confirmation

if [[ "$confirmation" == "destroy $ENVIRONMENT" ]]; then
  cd "$ENV_DIR"
  
  echo ""
  echo "Destroying resources..."
  terraform destroy -auto-approve
  
  echo ""
  echo "✓ Destruction complete"
else
  echo "Destruction cancelled"
  exit 1
fi
