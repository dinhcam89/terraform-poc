# Terraform EKS Multi-Environment Deployment

This repository contains a complete Terraform configuration for deploying Amazon EKS (Elastic Kubernetes Service) clusters across three environments: **dev**, **uat**, and **prod**.

## Directory Structure

```
terraform/
├── environments/          # Environment-specific configurations
│   ├── dev/               # Development environment
│   ├── uat/               # User Acceptance Testing environment
│   └── prod/              # Production environment
├── modules/               # Reusable Terraform modules
│   ├── vpc/               # VPC and networking module
│   ├── eks_cluster/       # EKS cluster module
│   ├── eks_node_group/    # EKS managed node group module
│   ├── security_groups/   # Security groups for cluster and nodes
│   └── kms/               # KMS encryption key module
├── shared/                # Shared variables and locals
│   ├── variables.tf       # Common variables for all environments
│   └── locals.tf          # Environment-specific local values
├── tests/                 # Python pytest-based test suite
│   ├── conftest.py        # Pytest configuration and fixtures
│   ├── unit/              # Unit tests for structure and content
│   ├── integration/       # Integration tests for module dependencies
│   └── README.md          # Complete testing guide
├── scripts/               # Helper scripts for deployment
├── README.md              # This file
├── SETUP.md               # Setup and deployment guide
└── TEST_SUITE_SUMMARY.md  # Comprehensive test suite documentation

```

## Key Features

✅ **Modular Architecture** - Reusable modules for VPC, EKS, security, and KMS  
✅ **Multi-Environment Support** - Separate configurations for dev, uat, and prod  
✅ **Security Best Practices**:
- KMS encryption for EKS secrets and EBS volumes
- Security group management for cluster and nodes
- IMDSv2 enforced on EC2 instances
- Private API endpoint for production
- Systems Manager access enabled

✅ **High Availability**:
- Multi-AZ deployment
- Auto-scaling node groups
- Managed node groups for automatic updates

✅ **Logging & Monitoring**:
- CloudWatch control plane logging enabled
- VPC Flow Logs configuration
- Configurable log retention per environment

✅ **Cost Optimization**:
- Dev environment uses single NAT gateway and smaller instances
- Production uses on-demand capacity type
- Configurable node scaling

## Prerequisites

1. **AWS Account** with appropriate permissions
2. **Terraform** >= 1.5.0
3. **AWS CLI** configured with credentials
4. **S3 bucket** and **DynamoDB table** for state management (see SETUP.md)

## Quick Start

### 1. Create Backend Resources (One-time setup)

```bash
# Create S3 buckets for each environment
aws s3api create-bucket \
  --bucket terraform-state-dev \
  --region us-west-2

aws s3api create-bucket \
  --bucket terraform-state-uat \
  --region us-west-2

aws s3api create-bucket \
  --bucket terraform-state-prod \
  --region us-west-2

# Enable versioning on all buckets
aws s3api put-bucket-versioning \
  --bucket terraform-state-dev \
  --versioning-configuration Status=Enabled

# Create DynamoDB table for state locking
aws dynamodb create-table \
  --table-name terraform-locks \
  --attribute-definitions AttributeName=LockID,AttributeType=S \
  --key-schema AttributeName=LockID,KeyType=HASH \
  --provisioned-throughput ReadCapacityUnits=5,WriteCapacityUnits=5 \
  --region us-west-2
```

### 2. Update Configuration

Update the `terraform.tfvars` file in each environment directory:

```bash
# For each environment (dev, uat, prod)
cd environments/dev

# Edit terraform.tfvars to set:
# - project_name: Your project name
# - AWS region (if not us-west-2)
# - Availability zones
# - CIDR blocks
# - Instance types
# - Other parameters as needed
```

### 3. Initialize Terraform

```bash
cd environments/dev

# Initialize Terraform (downloads providers and modules)
terraform init

# Validate configuration
terraform validate
```

### 4. Plan Deployment

```bash
# Review what will be created
terraform plan -out=tfplan

# For specific environment
terraform plan -var-file="terraform.tfvars" -out=tfplan
```

### 5. Apply Configuration

```bash
# Deploy resources
terraform apply tfplan

# This will create:
# - VPC with public/private subnets across 3 AZs
# - EKS cluster with managed control plane
# - Managed node group with auto-scaling
# - Security groups for cluster/nodes/pods
# - KMS encryption keys
# - CloudWatch log groups
```

### 6. Configure kubectl

```bash
# Get cluster credentials
aws eks update-kubeconfig \
  --region us-west-2 \
  --name myproject-dev-eks

# Verify cluster access
kubectl cluster-info
kubectl get nodes
```

## Environment Configurations

### Development (dev)
- **Purpose**: Development and testing
- **Instance Types**: t3.medium
- **Node Count**: 2-5 (desired: 2)
- **API Access**: Public + Private
- **KMS Encryption**: Optional (disabled by default for cost)
- **Log Retention**: 7 days
- **NAT Gateway**: Single (cost optimization)

### UAT (uat)
- **Purpose**: User acceptance testing, mirrors production
- **Instance Types**: t3.large
- **Node Count**: 3-8 (desired: 4)
- **API Access**: Public + Private
- **KMS Encryption**: Enabled
- **Log Retention**: 30 days
- **NAT Gateway**: Multiple (HA)

### Production (prod)
- **Purpose**: Production workloads
- **Instance Types**: m5.xlarge, m5.2xlarge
- **Node Count**: 3-15 (desired: 6)
- **API Access**: Private only (restricted)
- **KMS Encryption**: Required (enabled)
- **Log Retention**: 90 days
- **NAT Gateway**: Multiple (HA)
- **Security**: Strictest controls

## Testing

The repository includes a comprehensive Python pytest-based test suite for validating Terraform code **without requiring AWS deployment**.

### Quick Test Commands

```bash
# Install test dependencies
pip install -r requirements-test.txt

# Run all tests
pytest -v

# Run specific test category
pytest -m unit                # Unit tests
pytest -m integration         # Integration tests
pytest -m syntax              # Code quality tests
pytest -m module              # Module tests
pytest -m environment         # Environment tests

# Run specific component
pytest -m vpc                 # VPC module tests
pytest -m eks_cluster         # EKS cluster tests
pytest -m prod                # Prod environment tests

# Generate coverage report
pytest --cov --cov-report=html
```

### Test Coverage

The test suite validates:
- ✅ Module structure and content (25+ tests)
- ✅ Variable definitions and documentation (20+ tests)
- ✅ Environment configurations (25+ tests)
- ✅ Terraform syntax and best practices (24+ tests)
- ✅ Module interactions and dependencies (20+ tests)

**Total: 75+ test methods** validating:
- All required files exist
- All variables have proper types and descriptions
- All outputs are documented
- Environment-specific configurations are correct
- No hardcoded values or credentials
- Proper naming conventions
- Code quality and best practices

### See Also

- [Complete Testing Guide](tests/README.md)
- [Test Suite Summary](TEST_SUITE_SUMMARY.md)
- [Test Quick Reference](TESTS_QUICK_REFERENCE.md)
- [Test Execution Examples](TEST_EXECUTION_EXAMPLES.md)

## Customization

### Adding Node Groups

To add additional node groups (e.g., for GPU workloads):

```hcl
# In environments/{env}/main.tf
module "eks_node_group_gpu" {
  source = "../../modules/eks_node_group"

  name_prefix       = local.name_prefix
  cluster_name      = local.cluster_name
  node_group_name   = "gpu-nodes"
  kubernetes_version = var.kubernetes_version
  subnet_ids        = module.vpc.private_subnets
  node_security_group_id = module.security_groups.node_security_group_id
  
  instance_types = ["g4dn.xlarge"]
  labels = {
    workload = "gpu"
  }
  
  depends_on = [module.eks_cluster]
}
```

### Modifying Security Groups

Edit [security_groups/main.tf](modules/security_groups/main.tf) to add custom ingress/egress rules.

### Changing Kubernetes Version

Update `kubernetes_version` in environment `terraform.tfvars`:

```hcl
kubernetes_version = "1.34"  # Change version
terraform apply
```

## Outputs

After deployment, Terraform outputs include:

- `cluster_id`: EKS cluster name
- `cluster_endpoint`: Kubernetes API endpoint
- `cluster_version`: Active Kubernetes version
- `vpc_id`: VPC identifier
- `private_subnets`: Private subnet IDs
- `node_group_id`: Managed node group identifier
- `kms_key_id`: KMS key for encryption (prod only)

Access outputs:

```bash
terraform output cluster_endpoint
terraform output -json vpc_id
```

## Monitoring & Logging

### CloudWatch Logs

View cluster logs:

```bash
aws logs tail /aws/eks/myproject-dev-eks --follow
```

### Auto-Scaling

Nodes auto-scale based on resource requests. Configure via:

```bash
# Install Cluster Autoscaler add-on (optional)
helm repo add autoscaling https://kubernetes.github.io/autoscaler
helm install cluster-autoscaler autoscaling/cluster-autoscaler
```

## Cleanup

To delete all resources in an environment:

```bash
cd environments/dev

terraform destroy

# Confirm deletion when prompted
```

⚠️ **WARNING**: This will delete the EKS cluster, VPC, and all associated resources. Ensure data is backed up.

## Best Practices

1. **State Management**:
   - Always use remote S3 backend with encryption
   - Enable versioning on state buckets
   - Use DynamoDB for state locking

2. **Code Management**:
   - Review all changes with `terraform plan` before applying
   - Use separate workspaces or directories per environment
   - Keep sensitive values in `*.tfvars` (add to `.gitignore`)

3. **Security**:
   - Enable KMS encryption for production
   - Use private API endpoints in production
   - Restrict CIDR blocks for public access
   - Regularly update Kubernetes versions

4. **Cost Optimization**:
   - Use single NAT gateway in dev
   - Consider spot instances for non-critical workloads
   - Monitor and optimize instance types
   - Set appropriate auto-scaling limits

## Troubleshooting

### State Lock Issues

```bash
# Force unlock if state is locked
terraform force-unlock LOCK_ID
```

### Cluster Not Accessible

```bash
# Verify security group rules
aws ec2 describe-security-groups --group-ids sg-xxxxx

# Check cluster status
aws eks describe-cluster --name myproject-dev-eks
```

### Node Group Issues

```bash
# Check node group status
aws eks describe-nodegroup \
  --cluster-name myproject-dev-eks \
  --nodegroup-name general

# View node group events
aws eks describe-nodegroup \
  --cluster-name myproject-dev-eks \
  --nodegroup-name general \
  --query 'nodegroup.resources.autoscalingGroups'
```

## Support & Documentation

- [AWS EKS Documentation](https://docs.aws.amazon.com/eks/)
- [Terraform AWS Provider](https://registry.terraform.io/providers/hashicorp/aws/latest/docs)
- [Kubernetes Documentation](https://kubernetes.io/docs/)

## License

This Terraform configuration is provided as-is for internal use.

## Contributing

To improve this configuration:

1. Create a feature branch
2. Make changes with proper testing
3. Submit pull request with description
4. Ensure `terraform validate` and `terraform fmt` pass
