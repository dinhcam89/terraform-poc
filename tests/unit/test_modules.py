"""
Unit tests for Terraform modules.
Tests module structure, variables, and outputs.
"""

import pytest
from pathlib import Path


@pytest.mark.unit
@pytest.mark.module
class TestModuleStructure:
    """Test that all modules have required files and structure."""

    def test_all_modules_exist(self, module_paths):
        """Test that all required modules exist."""
        expected_modules = ["vpc", "eks_cluster", "eks_node_group", "security_groups", "kms"]
        for module_name in expected_modules:
            assert module_name in module_paths, f"Module {module_name} not found"
            assert module_paths[module_name].exists(), f"Module path for {module_name} doesn't exist"

    def test_modules_have_required_files(self, module_paths, required_module_files, file_validator):
        """Test that each module has required files."""
        for module_name, module_path in module_paths.items():
            for required_file in required_module_files:
                file_path = module_path / required_file
                assert file_validator.file_exists(file_path), \
                    f"Module {module_name} missing {required_file}"

    def test_vpc_module_structure(self, module_paths, required_module_files, file_validator):
        """Test VPC module has all required files."""
        vpc_path = module_paths["vpc"]
        for required_file in required_module_files:
            file_path = vpc_path / required_file
            assert file_validator.file_exists(file_path)

    def test_eks_cluster_module_structure(self, module_paths, required_module_files, file_validator):
        """Test EKS cluster module has all required files."""
        eks_path = module_paths["eks_cluster"]
        for required_file in required_module_files:
            file_path = eks_path / required_file
            assert file_validator.file_exists(file_path)

    def test_eks_node_group_module_structure(self, module_paths, required_module_files, file_validator):
        """Test EKS node group module has all required files."""
        node_path = module_paths["eks_node_group"]
        for required_file in required_module_files:
            file_path = node_path / required_file
            assert file_validator.file_exists(file_path)

    def test_security_groups_module_structure(self, module_paths, required_module_files, file_validator):
        """Test security groups module has all required files."""
        sg_path = module_paths["security_groups"]
        for required_file in required_module_files:
            file_path = sg_path / required_file
            assert file_validator.file_exists(file_path)

    def test_kms_module_structure(self, module_paths, required_module_files, file_validator):
        """Test KMS module has all required files."""
        kms_path = module_paths["kms"]
        for required_file in required_module_files:
            file_path = kms_path / required_file
            assert file_validator.file_exists(file_path)


@pytest.mark.unit
@pytest.mark.module
class TestVPCModule:
    """Test VPC module variables and outputs."""

    def test_vpc_has_required_variables(self, module_paths, terraform_parser, hcl_validator):
        """Test VPC module has required variables."""
        vpc_path = module_paths["vpc"]
        variables = terraform_parser.parse_variables(vpc_path)
        
        required_vars = [
            "name_prefix", "cluster_name", "vpc_cidr", "azs",
            "private_subnets", "public_subnets"
        ]
        
        for var_name in required_vars:
            assert hcl_validator.has_variable(variables, var_name), \
                f"VPC module missing variable: {var_name}"

    def test_vpc_has_required_outputs(self, module_paths, terraform_parser, hcl_validator):
        """Test VPC module has required outputs."""
        vpc_path = module_paths["vpc"]
        outputs = terraform_parser.parse_outputs(vpc_path)
        
        required_outputs = [
            "vpc_id", "vpc_cidr_block", "private_subnets", "public_subnets"
        ]
        
        for output_name in required_outputs:
            assert output_name in outputs, f"VPC module missing output: {output_name}"

    def test_vpc_variables_have_descriptions(self, module_paths, terraform_parser, hcl_validator):
        """Test that VPC variables have descriptions."""
        vpc_path = module_paths["vpc"]
        variables = terraform_parser.parse_variables(vpc_path)
        
        for var_name in variables.keys():
            assert hcl_validator.variable_has_description(variables, var_name), \
                f"VPC variable {var_name} missing description"

    def test_vpc_outputs_have_descriptions(self, module_paths, terraform_parser, hcl_validator):
        """Test that VPC outputs have descriptions."""
        vpc_path = module_paths["vpc"]
        outputs = terraform_parser.parse_outputs(vpc_path)
        
        for output_name in outputs.keys():
            assert hcl_validator.output_has_description(outputs, output_name), \
                f"VPC output {output_name} missing description"


@pytest.mark.unit
@pytest.mark.module
class TestEKSClusterModule:
    """Test EKS cluster module variables and outputs."""

    def test_eks_cluster_has_required_variables(self, module_paths, terraform_parser, hcl_validator):
        """Test EKS cluster module has required variables."""
        eks_path = module_paths["eks_cluster"]
        variables = terraform_parser.parse_variables(eks_path)
        
        required_vars = [
            "name_prefix", "cluster_name", "kubernetes_version",
            "subnet_ids", "cluster_security_group_id"
        ]
        
        for var_name in required_vars:
            assert hcl_validator.has_variable(variables, var_name), \
                f"EKS cluster module missing variable: {var_name}"

    def test_eks_cluster_has_required_outputs(self, module_paths, terraform_parser):
        """Test EKS cluster module has required outputs."""
        eks_path = module_paths["eks_cluster"]
        outputs = terraform_parser.parse_outputs(eks_path)
        
        required_outputs = [
            "cluster_id", "cluster_arn", "cluster_endpoint", "cluster_version"
        ]
        
        for output_name in required_outputs:
            assert output_name in outputs, f"EKS cluster missing output: {output_name}"

    def test_eks_cluster_version_has_default(self, module_paths, terraform_parser, hcl_validator):
        """Test EKS cluster has default Kubernetes version."""
        eks_path = module_paths["eks_cluster"]
        variables = terraform_parser.parse_variables(eks_path)
        
        default_version = hcl_validator.get_variable_default(variables, "kubernetes_version")
        assert default_version is not None, "Kubernetes version should have a default"

    def test_eks_cluster_endpoint_settings_exist(self, module_paths, terraform_parser, hcl_validator):
        """Test EKS cluster has endpoint access configuration variables."""
        eks_path = module_paths["eks_cluster"]
        variables = terraform_parser.parse_variables(eks_path)
        
        endpoint_vars = [
            "cluster_endpoint_private_access",
            "cluster_endpoint_public_access"
        ]
        
        for var_name in endpoint_vars:
            assert hcl_validator.has_variable(variables, var_name), \
                f"EKS cluster missing endpoint variable: {var_name}"


@pytest.mark.unit
@pytest.mark.module
class TestNodeGroupModule:
    """Test EKS node group module variables and outputs."""

    def test_node_group_has_required_variables(self, module_paths, terraform_parser, hcl_validator):
        """Test node group module has required variables."""
        node_path = module_paths["eks_node_group"]
        variables = terraform_parser.parse_variables(node_path)
        
        required_vars = [
            "name_prefix", "cluster_name", "node_group_name",
            "kubernetes_version", "subnet_ids", "node_security_group_id",
            "min_size", "max_size", "desired_size"
        ]
        
        for var_name in required_vars:
            assert hcl_validator.has_variable(variables, var_name), \
                f"Node group missing variable: {var_name}"

    def test_node_group_has_required_outputs(self, module_paths, terraform_parser):
        """Test node group module has required outputs."""
        node_path = module_paths["eks_node_group"]
        outputs = terraform_parser.parse_outputs(node_path)
        
        required_outputs = [
            "node_group_id", "node_group_arn", "node_iam_role_arn"
        ]
        
        for output_name in required_outputs:
            assert output_name in outputs, f"Node group missing output: {output_name}"

    def test_node_group_scaling_variables_exist(self, module_paths, terraform_parser, hcl_validator):
        """Test node group has scaling variables."""
        node_path = module_paths["eks_node_group"]
        variables = terraform_parser.parse_variables(node_path)
        
        scaling_vars = ["min_size", "max_size", "desired_size"]
        
        for var_name in scaling_vars:
            assert hcl_validator.has_variable(variables, var_name), \
                f"Node group missing scaling variable: {var_name}"

    def test_node_group_instance_type_variable(self, module_paths, terraform_parser, hcl_validator):
        """Test node group has instance type variable."""
        node_path = module_paths["eks_node_group"]
        variables = terraform_parser.parse_variables(node_path)
        
        assert hcl_validator.has_variable(variables, "instance_types"), \
            "Node group missing instance_types variable"


@pytest.mark.unit
@pytest.mark.module
class TestSecurityGroupsModule:
    """Test security groups module variables and outputs."""

    def test_security_groups_has_required_variables(self, module_paths, terraform_parser, hcl_validator):
        """Test security groups module has required variables."""
        sg_path = module_paths["security_groups"]
        variables = terraform_parser.parse_variables(sg_path)
        
        required_vars = [
            "name_prefix", "cluster_name", "vpc_id"
        ]
        
        for var_name in required_vars:
            assert hcl_validator.has_variable(variables, var_name), \
                f"Security groups module missing variable: {var_name}"

    def test_security_groups_has_required_outputs(self, module_paths, terraform_parser):
        """Test security groups module has required outputs."""
        sg_path = module_paths["security_groups"]
        outputs = terraform_parser.parse_outputs(sg_path)
        
        required_outputs = [
            "cluster_security_group_id",
            "node_security_group_id",
            "pod_security_group_id"
        ]
        
        for output_name in required_outputs:
            assert output_name in outputs, f"Security groups missing output: {output_name}"


@pytest.mark.unit
@pytest.mark.module
class TestKMSModule:
    """Test KMS module variables and outputs."""

    def test_kms_has_required_variables(self, module_paths, terraform_parser, hcl_validator):
        """Test KMS module has required variables."""
        kms_path = module_paths["kms"]
        variables = terraform_parser.parse_variables(kms_path)
        
        required_vars = ["name_prefix", "cluster_name"]
        
        for var_name in required_vars:
            assert hcl_validator.has_variable(variables, var_name), \
                f"KMS module missing variable: {var_name}"

    def test_kms_has_required_outputs(self, module_paths, terraform_parser):
        """Test KMS module has required outputs."""
        kms_path = module_paths["kms"]
        outputs = terraform_parser.parse_outputs(kms_path)
        
        required_outputs = ["key_id", "key_arn", "alias_name"]
        
        for output_name in required_outputs:
            assert output_name in outputs, f"KMS module missing output: {output_name}"

    def test_kms_deletion_window_variable(self, module_paths, terraform_parser, hcl_validator):
        """Test KMS module has deletion window variable with default."""
        kms_path = module_paths["kms"]
        variables = terraform_parser.parse_variables(kms_path)
        
        assert hcl_validator.has_variable(variables, "deletion_window_in_days"), \
            "KMS module missing deletion_window_in_days variable"
        
        default = hcl_validator.get_variable_default(variables, "deletion_window_in_days")
        assert default is not None, "deletion_window_in_days should have a default"


@pytest.mark.unit
class TestSharedVariables:
    """Test shared variables and configuration."""

    def test_shared_variables_file_exists(self, shared_dir, file_validator):
        """Test that shared variables file exists."""
        variables_file = shared_dir / "variables.tf"
        assert file_validator.file_exists(variables_file)

    def test_shared_locals_file_exists(self, shared_dir, file_validator):
        """Test that shared locals file exists."""
        locals_file = shared_dir / "locals.tf"
        assert file_validator.file_exists(locals_file)

    def test_shared_variables_have_descriptions(self, shared_dir, terraform_parser, hcl_validator):
        """Test that shared variables have descriptions."""
        variables = terraform_parser.parse_variables(shared_dir)
        
        # Test a few key shared variables
        key_vars = ["environment", "project_name", "vpc_cidr"]
        
        for var_name in key_vars:
            if var_name in variables:
                assert hcl_validator.variable_has_description(variables, var_name), \
                    f"Shared variable {var_name} missing description"
