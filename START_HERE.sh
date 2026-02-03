#!/bin/bash
# START_HERE.sh - Quick initialization script
# This script helps you get started with the Terraform EKS project

set -e

echo "╔════════════════════════════════════════════════════════════════╗"
echo "║  Terraform EKS Multi-Environment Deployment - START HERE       ║"
echo "╚════════════════════════════════════════════════════════════════╝"
echo ""

# Color codes
GREEN='\033[0;32m'
BLUE='\033[0;34m'
YELLOW='\033[1;33m'
NC='\033[0m' # No Color

# Step 1: Check prerequisites
echo -e "${BLUE}Step 1: Checking Prerequisites${NC}"
echo "================================"

check_tool() {
  if command -v $1 &> /dev/null; then
    version=$($1 --version | head -n1)
    echo -e "${GREEN}✓${NC} $1: $version"
    return 0
  else
    echo -e "${YELLOW}✗${NC} $1: NOT FOUND - Please install it"
    return 1
  fi
}

failed=0
check_tool terraform || failed=$((failed+1))
check_tool aws || failed=$((failed+1))
check_tool kubectl || failed=$((failed+1))

echo ""

if [ $failed -gt 0 ]; then
  echo -e "${YELLOW}⚠ Please install missing tools before continuing${NC}"
  echo "  - Terraform: https://learn.hashicorp.com/tutorials/terraform/install-cli"
  echo "  - AWS CLI: https://docs.aws.amazon.com/cli/latest/userguide/getting-started-install.html"
  echo "  - kubectl: https://kubernetes.io/docs/tasks/tools/"
  exit 1
fi

echo -e "${GREEN}✓ All prerequisites installed${NC}"
echo ""

# Step 2: Check AWS credentials
echo -e "${BLUE}Step 2: Verifying AWS Credentials${NC}"
echo "===================================="

if aws sts get-caller-identity > /dev/null 2>&1; then
  user=$(aws sts get-caller-identity --query 'Arn' --output text)
  echo -e "${GREEN}✓${NC} AWS credentials valid"
  echo "  User/Role: $user"
else
  echo -e "${YELLOW}✗${NC} AWS credentials not configured"
  echo "  Run: aws configure"
  exit 1
fi

echo ""

# Step 3: Project overview
echo -e "${BLUE}Step 3: Project Overview${NC}"
echo "========================="
echo ""
echo "Your Terraform EKS project is structured as:"
echo ""
echo "  terraform/"
echo "  ├── modules/          ← Reusable components (VPC, EKS, etc.)"
echo "  ├── environments/      ← Environment configs (dev, uat, prod)"
echo "  ├── shared/           ← Common variables"
echo "  ├── scripts/          ← Helper automation scripts"
echo "  └── docs/             ← Comprehensive documentation"
echo ""

# Step 4: Guide user through next steps
echo -e "${BLUE}Step 4: What's Next?${NC}"
echo "===================="
echo ""
echo "Choose one of the following paths:"
echo ""
echo "  ${GREEN}Option A: Quick 5-Minute Setup${NC}"
echo "  ────────────────────────────────"
echo "  1. Read: QUICKSTART.md"
echo "     cat QUICKSTART.md"
echo ""
echo "  2. Setup backend: ./scripts/setup-backend.sh us-west-2 myproject"
echo ""
echo "  3. Deploy dev:   cd environments/dev && vim terraform.tfvars"
echo "                   ../../scripts/deploy.sh dev"
echo ""
echo "  ${GREEN}Option B: Detailed Step-by-Step Setup${NC}"
echo "  ──────────────────────────────────────"
echo "  1. Read: SETUP.md"
echo "     cat SETUP.md"
echo ""
echo "  2. Follow all step-by-step instructions"
echo ""
echo "  ${GREEN}Option C: Full Project Understanding${NC}"
echo "  ────────────────────────────────────"
echo "  1. Read: README.md (complete project guide)"
echo "  2. Read: STRUCTURE.md (directory organization)"
echo "  3. Read: VARIABLES.md (configuration reference)"
echo ""

# Step 5: Ask user what to do
echo ""
echo -e "${BLUE}Step 5: Let's Get Started${NC}"
echo "========================="
echo ""

read -p "What's your preferred approach? (quick/detailed/full): " -r approach

case $approach in
  quick|q)
    echo ""
    echo -e "${GREEN}Great! Let's do the quick setup.${NC}"
    echo ""
    echo "Run these commands:"
    echo ""
    echo "  1. Setup backend (one-time):"
    echo "     cd $(pwd)"
    echo "     ./scripts/setup-backend.sh us-west-2 myproject"
    echo ""
    echo "  2. Configure development:"
    echo "     cd environments/dev"
    echo "     # Edit terraform.tfvars - change project_name to your project"
    echo "     vim terraform.tfvars"
    echo ""
    echo "  3. Deploy:"
    echo "     ../../scripts/deploy.sh dev"
    echo ""
    echo -e "${YELLOW}Then read: QUICKSTART.md${NC}"
    echo ""
    ;;
  detailed|d)
    echo ""
    echo -e "${GREEN}Perfect! Let's follow the detailed guide.${NC}"
    echo ""
    echo "Read this file next:"
    echo "  cat SETUP.md"
    echo ""
    echo "It includes:"
    echo "  - Prerequisites check"
    echo "  - Backend setup (S3 + DynamoDB)"
    echo "  - Step-by-step deployment for each environment"
    echo "  - Post-deployment configuration"
    echo "  - Troubleshooting guide"
    echo ""
    ;;
  full|f)
    echo ""
    echo -e "${GREEN}Excellent! Let's dive deep into the project.${NC}"
    echo ""
    echo "Read these files in order:"
    echo ""
    echo "  1. README.md"
    echo "     cat README.md"
    echo "     → Complete project documentation and features"
    echo ""
    echo "  2. STRUCTURE.md"
    echo "     cat STRUCTURE.md"
    echo "     → Directory organization and file purposes"
    echo ""
    echo "  3. VARIABLES.md"
    echo "     cat VARIABLES.md"
    echo "     → All configuration variables and defaults"
    echo ""
    echo "  4. SETUP.md"
    echo "     cat SETUP.md"
    echo "     → Step-by-step deployment instructions"
    echo ""
    ;;
  *)
    echo -e "${YELLOW}Invalid choice. Here's the quick path:${NC}"
    echo ""
    echo "  1. Run: ./scripts/setup-backend.sh us-west-2 myproject"
    echo "  2. Edit: environments/dev/terraform.tfvars"
    echo "  3. Deploy: ./scripts/deploy.sh dev"
    echo ""
    echo "For more info, read: README.md"
    echo ""
    exit 0
    ;;
esac

echo ""
echo "╔════════════════════════════════════════════════════════════════╗"
echo "║  Happy deploying! 🚀                                           ║"
echo "╚════════════════════════════════════════════════════════════════╝"
echo ""
