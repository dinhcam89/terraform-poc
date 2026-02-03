# Project Structure Reference

Complete overview of the Terraform EKS project structure and what each directory contains.

## Root Directory: `terraform/`

Main Terraform project directory containing all configurations, modules, and documentation.

### 📁 `environments/` - Environment-Specific Configurations

Contains separate Terraform configurations for each environment (dev, uat, prod).

```
environments/
├── dev/
│   ├── main.tf              # Main configuration, module calls
│   ├── variables.tf         # Variable declarations
│   ├── outputs.tf          # Output definitions
│   ├── terraform.tfvars    # Environment values
│   └── .terraform/         # Local Terraform state (ignored by git)
├── uat/
│   ├── main.tf
│   ├── variables.tf
│   ├── outputs.tf
│   ├── terraform.tfvars
│   └── .terraform/
└── prod/
    ├── main.tf
    ├── variables.tf
    ├── outputs.tf
    ├── terraform.tfvars
    └── .terraform/
```

**Key Files:**
- `main.tf`: Calls shared modules with environment-specific values
- `variables.tf`: Declares all input variables for the environment
- `outputs.tf`: Defines outputs (cluster endpoints, IDs, etc.)
- `terraform.tfvars`: **EDIT THIS** - Contains actual values for your environment

### 📁 `modules/` - Reusable Terraform Modules

Modular components that can be used across environments. Each module is self-contained and tested.

```
modules/
├── vpc/
│   ├── main.tf             # VPC module implementation
│   ├── variables.tf        # VPC-specific variables
│   └── outputs.tf          # VPC outputs (VPC ID, subnet IDs, etc.)
│
├── eks_cluster/
│   ├── main.tf             # EKS cluster implementation
│   ├── variables.tf        # Cluster variables
│   └── outputs.tf          # Cluster outputs (endpoint, ARN, etc.)
│
├── eks_node_group/
│   ├── main.tf             # Node group implementation
│   ├── variables.tf        # Node group variables
│   └── outputs.tf          # Node group outputs
│
├── security_groups/
│   ├── main.tf             # Security group rules
│   ├── variables.tf        # Security group variables
│   └── outputs.tf          # Security group IDs
│
└── kms/
    ├── main.tf             # KMS encryption key
    ├── variables.tf        # KMS variables
    └── outputs.tf          # KMS key details
```

**Module Responsibilities:**
- **vpc/** - Creates VPC, subnets, NAT gateways, VPC Flow Logs
- **eks_cluster/** - EKS control plane, IAM roles, CloudWatch logging
- **eks_node_group/** - EC2 nodes, auto-scaling, IAM node roles
- **security_groups/** - Cluster, node, and pod security groups
- **kms/** - KMS encryption key for EKS secrets and EBS volumes

### 📁 `shared/` - Shared Configuration

Common variables and locals used across all environments.

```
shared/
├── variables.tf   # Common variables with defaults
└── locals.tf      # Environment-specific local values
```

**Contents:**
- AWS region, environment, project name
- VPC CIDR and subnet definitions
- Kubernetes version
- Node group sizing
- Security and logging settings
- Common tags for resources

### 📁 `scripts/` - Helper Scripts

Bash scripts to automate common tasks.

```
scripts/
├── setup-backend.sh   # Create S3 buckets and DynamoDB table
├── deploy.sh          # Deploy specific environment
├── validate.sh        # Check Terraform configuration
└── destroy.sh         # Tear down environment
```

**Usage:**
```bash
./scripts/setup-backend.sh us-west-2 myproject
./scripts/deploy.sh dev
./scripts/validate.sh
./scripts/destroy.sh prod
```

### 📄 Documentation Files

```
├── README.md        # Complete project documentation
├── SETUP.md         # Detailed setup and deployment guide
├── VARIABLES.md     # Comprehensive variable reference
├── QUICKSTART.md    # Quick start guide
└── STRUCTURE.md     # This file
```

### 📄 Configuration Files

```
├── .gitignore       # Git ignore patterns (*.tfstate, *.tfvars, etc.)
└── .terraform.lock.hcl  # (if committed) Locks provider versions
```

## Detailed File Descriptions

### Environment Files (e.g., `environments/dev/`)

#### `main.tf`
- Terraform block with backend configuration (S3 + DynamoDB)
- AWS provider setup with tags
- Module instantiation:
  - `module "shared"` - Load common variables
  - `module "kms"` - Create encryption keys
  - `module "vpc"` - Create VPC and subnets
  - `module "security_groups"` - Create security group rules
  - `module "eks_cluster"` - Create EKS control plane
  - `module "eks_node_group"` - Create worker nodes
- Local values for computed properties

#### `variables.tf`
- All input variables for the environment
- Variable descriptions and defaults
- Validation rules (e.g., must be dev/uat/prod)
- Type definitions

#### `outputs.tf`
- `cluster_id` - EKS cluster name
- `cluster_endpoint` - Kubernetes API endpoint
- `vpc_id` - VPC identifier
- `private_subnets` - Private subnet IDs
- `kms_key_id` - Encryption key (prod only)
- Other infrastructure identifiers

#### `terraform.tfvars`
**THIS FILE SHOULD BE EDITED FOR YOUR PROJECT**

Contains actual values:
```hcl
project_name            = "myproject"      # Your project name
node_instance_types     = ["t3.medium"]    # Instance sizes
node_group_desired_size = 2                # Number of nodes
```

### Module Files (e.g., `modules/vpc/`)

#### `main.tf`
- Resource definitions (aws_vpc, aws_subnet, etc.)
- Module instantiation (e.g., terraform-aws-modules/vpc/aws)
- Resource configuration and tagging

#### `variables.tf`
- Input variables for the module
- Descriptions and defaults
- Validation rules

#### `outputs.tf`
- Values exported from module
- Used by parent configuration to reference resources
- Example: `vpc_id`, `subnet_ids`

## Deployment Flow

```
1. Run: terraform init
   └── Downloads modules and initializes .terraform/

2. Run: terraform plan
   └── Reads all .tf files
   └── Evaluates variables from terraform.tfvars
   └── Shows what will be created

3. Run: terraform apply
   └── Executes changes from plan
   └── Writes state to S3 backend
   └── Creates all AWS resources

4. State stored in S3
   └── Shared across your team
   └── Protected with encryption
   └── Locked during operations
```

## File Dependencies

```
environments/dev/main.tf
├── depends on: environments/dev/variables.tf
├── depends on: environments/dev/terraform.tfvars
├── calls: shared/variables.tf
├── calls: modules/vpc/*
├── calls: modules/eks_cluster/*
├── calls: modules/eks_node_group/*
├── calls: modules/security_groups/*
└── calls: modules/kms/*

Each module file:
├── module/*/main.tf
├── depends on: module/*/variables.tf
└── exports: module/*/outputs.tf
```

## Adding New Resources

### To add a new module (e.g., for RDS):

1. Create `modules/rds/`
2. Add `main.tf`, `variables.tf`, `outputs.tf`
3. In each `environments/*/main.tf`:
   ```hcl
   module "rds" {
     source = "../../modules/rds"
     # Pass variables
   }
   ```

### To customize node groups:

Edit `modules/eks_node_group/main.tf` or create additional node group modules for specialized workloads.

### To change variable defaults:

1. **For specific environment**: Edit `environments/dev/terraform.tfvars`
2. **For all environments**: Edit `shared/variables.tf` defaults

## Security Considerations

- ✅ `terraform.tfvars` files are in `.gitignore` - secrets stay local
- ✅ State files stored in encrypted S3 with versioning
- ✅ DynamoDB locking prevents concurrent modifications
- ✅ IAM roles with minimal permissions per component
- ✅ KMS encryption for secrets and EBS volumes
- ✅ VPC Flow Logs for network monitoring

## Troubleshooting File Issues

| Issue | Location | Solution |
|-------|----------|----------|
| Variables not recognized | `variables.tf` | Check spelling matches `terraform.tfvars` |
| Module not found | `modules/` | Verify module directory exists |
| Output errors | `outputs.tf` | Check resource names match in `main.tf` |
| State errors | S3 backend | Check bucket exists, credentials valid |
| Apply fails | Check backend config in `main.tf` |

## Best Practices

1. **Keep environments separate** - Each in its own directory
2. **Use modules for reuse** - Don't duplicate code
3. **Store secrets elsewhere** - Never commit `terraform.tfvars`
4. **Review plans** - Always run `terraform plan` before `apply`
5. **Version lock files** - Commit `.terraform.lock.hcl` for reproducibility
6. **Document changes** - Use `git log` to track modifications

## File Size Expectations

```
modules/vpc/main.tf             ~100 lines
modules/eks_cluster/main.tf     ~100 lines
modules/eks_node_group/main.tf  ~150 lines
modules/security_groups/main.tf ~120 lines
modules/kms/main.tf             ~75 lines
environments/dev/main.tf        ~120 lines
shared/variables.tf             ~300 lines
```

Total: ~1000 lines of well-organized Terraform code for a complete EKS infrastructure.
