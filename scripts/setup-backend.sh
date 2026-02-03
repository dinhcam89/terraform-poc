#!/bin/bash
# Initialize Terraform state backend resources
# Run this once before deploying any environments

set -e

AWS_REGION=${1:-us-west-2}
PROJECT_NAME=${2:-myproject}

echo "================================"
echo "Terraform EKS Backend Setup"
echo "================================"
echo "Region: $AWS_REGION"
echo "Project: $PROJECT_NAME"
echo ""

# Create S3 buckets
echo "Creating S3 buckets..."
for env in dev uat prod; do
  bucket_name="terraform-state-${env}"
  echo "  Creating bucket: $bucket_name"
  
  if aws s3api create-bucket \
    --bucket "$bucket_name" \
    --region "$AWS_REGION" \
    --create-bucket-configuration LocationConstraint="$AWS_REGION" 2>/dev/null; then
    echo "    ✓ Bucket created"
  else
    echo "    ⚠ Bucket already exists or error creating"
  fi
  
  # Enable versioning
  echo "  Enabling versioning for: $bucket_name"
  aws s3api put-bucket-versioning \
    --bucket "$bucket_name" \
    --versioning-configuration Status=Enabled
  echo "    ✓ Versioning enabled"
  
  # Enable encryption
  echo "  Enabling encryption for: $bucket_name"
  aws s3api put-bucket-encryption \
    --bucket "$bucket_name" \
    --server-side-encryption-configuration '{
      "Rules": [{
        "ApplyServerSideEncryptionByDefault": {
          "SSEAlgorithm": "AES256"
        }
      }]
    }'
  echo "    ✓ Encryption enabled"
  
  # Block public access
  echo "  Blocking public access for: $bucket_name"
  aws s3api put-public-access-block \
    --bucket "$bucket_name" \
    --public-access-block-configuration \
    "BlockPublicAcls=true,IgnorePublicAcls=true,BlockPublicPolicy=true,RestrictPublicBuckets=true"
  echo "    ✓ Public access blocked"
  
  echo ""
done

# Create DynamoDB table for state locking
echo "Creating DynamoDB table for state locking..."
table_name="terraform-locks"

if aws dynamodb create-table \
  --table-name "$table_name" \
  --attribute-definitions AttributeName=LockID,AttributeType=S \
  --key-schema AttributeName=LockID,KeyType=HASH \
  --provisioned-throughput ReadCapacityUnits=5,WriteCapacityUnits=5 \
  --region "$AWS_REGION" 2>/dev/null; then
  echo "  ✓ Table created: $table_name"
  
  # Wait for table to be created
  echo "  Waiting for table to be active..."
  aws dynamodb wait table-exists \
    --table-name "$table_name" \
    --region "$AWS_REGION"
  echo "    ✓ Table is active"
  
  # Enable point-in-time recovery
  echo "  Enabling point-in-time recovery..."
  aws dynamodb update-continuous-backups \
    --table-name "$table_name" \
    --point-in-time-recovery-specification PointInTimeRecoveryEnabled=true \
    --region "$AWS_REGION"
  echo "    ✓ Point-in-time recovery enabled"
else
  echo "  ⚠ Table already exists or error creating"
fi

echo ""
echo "================================"
echo "Backend Setup Complete!"
echo "================================"
echo ""
echo "Next steps:"
echo "1. Update terraform.tfvars in each environment directory"
echo "2. Run: cd environments/dev && terraform init"
echo "3. Run: terraform plan"
echo "4. Run: terraform apply"
echo ""
