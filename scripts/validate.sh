#!/bin/bash
# Check Terraform configuration syntax and best practices
# Usage: ./validate.sh

set -e

SCRIPT_DIR=$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)
TERRAFORM_DIR=$(dirname "$SCRIPT_DIR")

echo "================================"
echo "Terraform Configuration Check"
echo "================================"
echo ""

# Check each environment
for env in dev uat prod; do
  echo "Checking $env environment..."
  cd "$TERRAFORM_DIR/environments/$env"
  
  # Initialize if needed
  if [[ ! -d ".terraform" ]]; then
    terraform init -input=false > /dev/null 2>&1
  fi
  
  # Validate
  if terraform validate > /dev/null 2>&1; then
    echo "  ✓ Syntax is valid"
  else
    echo "  ✗ Syntax errors found"
    terraform validate
    exit 1
  fi
  
  # Format check
  if terraform fmt -check -recursive . > /dev/null 2>&1; then
    echo "  ✓ Formatting is correct"
  else
    echo "  ⚠ Formatting issues found (run: terraform fmt -recursive)"
    terraform fmt -check -recursive .
  fi
  
  echo ""
done

echo "================================"
echo "All checks passed!"
echo "================================"
