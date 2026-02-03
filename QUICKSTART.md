# Quick Start Guide

Get your EKS clusters up and running quickly with this step-by-step guide.

## 5-Minute Setup

### 1. Prerequisites Check (2 min)

```bash
# Verify installations
terraform version  # Should be >= 1.5.0
aws --version      # Should be >= 2.x
kubectl version    # Should be >= 1.33

# Verify AWS credentials
aws sts get-caller-identity
```

### 2. Backend Setup (2 min)

```bash
# Run backend setup script
cd /home/cam/c99/terraform
./scripts/setup-backend.sh us-west-2 myproject

# This creates:
# - 3 S3 buckets (dev, uat, prod)
# - 1 DynamoDB table for locking
```

### 3. Deploy Development Cluster (1 min setup)

```bash
# Update configuration
cd environments/dev
vim terraform.tfvars
# Change: project_name = "myproject"

# Deploy
../../scripts/deploy.sh dev
```

## Deployment Checklist

- [ ] AWS account with permissions configured
- [ ] Terraform installed (>= 1.5.0)
- [ ] AWS CLI installed (>= 2.x)
- [ ] kubectl installed (>= 1.33)
- [ ] Run `./scripts/setup-backend.sh` once
- [ ] Update `environments/dev/terraform.tfvars` with your project name
- [ ] Run `./scripts/deploy.sh dev`
- [ ] Verify cluster: `kubectl cluster-info`
- [ ] Update `environments/uat/terraform.tfvars`
- [ ] Run `./scripts/deploy.sh uat`
- [ ] Update `environments/prod/terraform.tfvars`
- [ ] Run `./scripts/deploy.sh prod`

## Common Commands

```bash
# Initialize environment
terraform init

# Validate configuration
terraform validate

# Plan changes
terraform plan

# Apply changes
terraform apply

# View outputs
terraform output

# Destroy resources
terraform destroy

# Connect to cluster
aws eks update-kubeconfig --region us-west-2 --name myproject-dev-eks
kubectl get nodes
```

## File Structure

```
terraform/
├── environments/
│   ├── dev/      ← Start here
│   ├── uat/
│   └── prod/
├── modules/      ← Reusable components
├── shared/       ← Common variables
├── scripts/      ← Helper scripts
├── README.md     ← Full documentation
├── SETUP.md      ← Detailed setup guide
└── VARIABLES.md  ← Variable reference
```

## Customization

Edit `terraform.tfvars` in each environment to customize:

**Dev**
```hcl
project_name = "myproject"
node_instance_types = ["t3.medium"]
node_group_desired_size = 2
```

**Prod**
```hcl
project_name = "myproject"
node_instance_types = ["m5.xlarge"]
node_group_desired_size = 6
cluster_endpoint_public_access = false  # Private only
```

## Troubleshooting

| Issue | Solution |
|-------|----------|
| `terraform init` fails | Check AWS credentials: `aws sts get-caller-identity` |
| S3 bucket already exists | Use unique bucket names or check AWS account |
| Cluster not accessible | Verify security groups allow your IP |
| Nodes not ready | Check node group status: `aws eks describe-nodegroup` |

## Support

- Read [README.md](README.md) for full documentation
- Check [SETUP.md](SETUP.md) for detailed steps
- Review [VARIABLES.md](VARIABLES.md) for all configuration options

## Next Steps

1. ✅ Deploy clusters (done above)
2. Install add-ons (CoreDNS, VPC-CNI, kube-proxy)
3. Install ingress controller (AWS Load Balancer Controller)
4. Deploy sample application
5. Set up monitoring (Prometheus, Grafana)
6. Configure CI/CD pipeline
7. Set up backup and disaster recovery
