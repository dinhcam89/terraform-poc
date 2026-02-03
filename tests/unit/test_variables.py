"""
Variable validation tests for Terraform configurations.
Tests variable types, defaults, and validation rules.
"""

import pytest


@pytest.mark.unit
class TestVariableTypes:
    """Test variable type definitions."""

    def test_vpc_variables_have_types(self, module_paths, terraform_parser, hcl_validator):
        """Test VPC module variables have type definitions."""
        vpc_path = module_paths["vpc"]
        variables = terraform_parser.parse_variables(vpc_path)
        
        for var_name in variables.keys():
            var_type = hcl_validator.get_variable_type(variables, var_name)
            assert var_type is not None, f"VPC variable {var_name} missing type definition"

    def test_eks_cluster_variables_have_types(self, module_paths, terraform_parser, hcl_validator):
        """Test EKS cluster variables have type definitions."""
        eks_path = module_paths["eks_cluster"]
        variables = terraform_parser.parse_variables(eks_path)
        
        for var_name in variables.keys():
            var_type = hcl_validator.get_variable_type(variables, var_name)
            assert var_type is not None, f"EKS cluster variable {var_name} missing type definition"

    def test_node_group_variables_have_types(self, module_paths, terraform_parser, hcl_validator):
        """Test node group variables have type definitions."""
        node_path = module_paths["eks_node_group"]
        variables = terraform_parser.parse_variables(node_path)
        
        for var_name in variables.keys():
            var_type = hcl_validator.get_variable_type(variables, var_name)
            assert var_type is not None, f"Node group variable {var_name} missing type definition"


@pytest.mark.unit
class TestVariableDefaults:
    """Test variable default values."""

    def test_kubernetes_version_has_default(self, module_paths, terraform_parser, hcl_validator):
        """Test Kubernetes version has a default value."""
        eks_path = module_paths["eks_cluster"]
        variables = terraform_parser.parse_variables(eks_path)
        
        default = hcl_validator.get_variable_default(variables, "kubernetes_version")
        assert default is not None, "kubernetes_version should have a default"

    def test_node_scaling_defaults_exist(self, module_paths, terraform_parser, hcl_validator):
        """Test node scaling variables have defaults."""
        node_path = module_paths["eks_node_group"]
        variables = terraform_parser.parse_variables(node_path)
        
        # At least min_size should have a default
        min_default = hcl_validator.get_variable_default(variables, "min_size")
        assert min_default is not None, "min_size should have a default"

    def test_instance_types_has_default(self, module_paths, terraform_parser, hcl_validator):
        """Test instance_types variable has a default."""
        node_path = module_paths["eks_node_group"]
        variables = terraform_parser.parse_variables(node_path)
        
        default = hcl_validator.get_variable_default(variables, "instance_types")
        assert default is not None, "instance_types should have a default"

    def test_vpc_cidr_has_default(self, module_paths, terraform_parser, hcl_validator):
        """Test VPC CIDR has a default value."""
        vpc_path = module_paths["vpc"]
        variables = terraform_parser.parse_variables(vpc_path)
        
        default = hcl_validator.get_variable_default(variables, "vpc_cidr")
        assert default is not None, "vpc_cidr should have a default"


@pytest.mark.unit
class TestSharedVariableDefaults:
    """Test shared variables have proper defaults."""

    def test_environment_variable_exists(self, shared_dir, terraform_parser, hcl_validator):
        """Test environment variable is defined in shared."""
        variables = terraform_parser.parse_variables(shared_dir)
        assert hcl_validator.has_variable(variables, "environment"), \
            "environment variable not found in shared"

    def test_kubernetes_version_default_in_shared(self, shared_dir, terraform_parser, hcl_validator):
        """Test Kubernetes version has default in shared."""
        variables = terraform_parser.parse_variables(shared_dir)
        
        if hcl_validator.has_variable(variables, "kubernetes_version"):
            default = hcl_validator.get_variable_default(variables, "kubernetes_version")
            assert default is not None

    def test_aws_region_has_default_in_shared(self, shared_dir, terraform_parser, hcl_validator):
        """Test AWS region has default in shared."""
        variables = terraform_parser.parse_variables(shared_dir)
        
        if hcl_validator.has_variable(variables, "aws_region"):
            default = hcl_validator.get_variable_default(variables, "aws_region")
            assert default is not None, "aws_region should have a default"


@pytest.mark.unit
class TestVariableValidation:
    """Test variable validation rules."""

    def test_environment_variable_has_validation(self, shared_dir, file_validator):
        """Test environment variable has validation rules."""
        variables_file = shared_dir / "variables.tf"
        content = file_validator.read_file(variables_file)
        
        # Check for validation block in environment variable
        assert "validation" in content, "Environment variable should have validation"

    def test_log_retention_variable_exists(self, shared_dir, terraform_parser, hcl_validator):
        """Test log retention variable is defined."""
        variables = terraform_parser.parse_variables(shared_dir)
        assert hcl_validator.has_variable(variables, "log_retention_days"), \
            "log_retention_days variable not found"

    def test_node_group_sizing_variables_coherent(self, module_paths, terraform_parser, hcl_validator):
        """Test that node group sizing variables have coherent defaults."""
        node_path = module_paths["eks_node_group"]
        variables = terraform_parser.parse_variables(node_path)
        
        min_size = hcl_validator.get_variable_default(variables, "min_size")
        max_size = hcl_validator.get_variable_default(variables, "max_size")
        
        if min_size is not None and max_size is not None:
            # max_size should be >= min_size
            assert max_size >= min_size, "max_size should be >= min_size"


@pytest.mark.unit
class TestVariableDocumentation:
    """Test that variables are properly documented."""

    def test_all_vpc_variables_documented(self, module_paths, terraform_parser, hcl_validator):
        """Test all VPC variables have descriptions."""
        vpc_path = module_paths["vpc"]
        variables = terraform_parser.parse_variables(vpc_path)
        
        for var_name, var_def in variables.items():
            if isinstance(var_def, dict):
                assert "description" in var_def, \
                    f"VPC variable {var_name} missing description"

    def test_all_cluster_variables_documented(self, module_paths, terraform_parser, hcl_validator):
        """Test all EKS cluster variables have descriptions."""
        eks_path = module_paths["eks_cluster"]
        variables = terraform_parser.parse_variables(eks_path)
        
        for var_name, var_def in variables.items():
            if isinstance(var_def, dict):
                assert "description" in var_def, \
                    f"EKS cluster variable {var_name} missing description"

    def test_all_node_group_variables_documented(self, module_paths, terraform_parser, hcl_validator):
        """Test all node group variables have descriptions."""
        node_path = module_paths["eks_node_group"]
        variables = terraform_parser.parse_variables(node_path)
        
        for var_name, var_def in variables.items():
            if isinstance(var_def, dict):
                assert "description" in var_def, \
                    f"Node group variable {var_name} missing description"

    def test_all_security_group_variables_documented(self, module_paths, terraform_parser, hcl_validator):
        """Test all security group variables have descriptions."""
        sg_path = module_paths["security_groups"]
        variables = terraform_parser.parse_variables(sg_path)
        
        for var_name, var_def in variables.items():
            if isinstance(var_def, dict):
                assert "description" in var_def, \
                    f"Security group variable {var_name} missing description"

    def test_all_kms_variables_documented(self, module_paths, terraform_parser, hcl_validator):
        """Test all KMS variables have descriptions."""
        kms_path = module_paths["kms"]
        variables = terraform_parser.parse_variables(kms_path)
        
        for var_name, var_def in variables.items():
            if isinstance(var_def, dict):
                assert "description" in var_def, \
                    f"KMS variable {var_name} missing description"


@pytest.mark.unit
class TestCriticalVariables:
    """Test critical variables across modules."""

    def test_name_prefix_variable_in_all_modules(self, module_paths, terraform_parser, hcl_validator):
        """Test name_prefix variable exists in all modules."""
        for module_name, module_path in module_paths.items():
            variables = terraform_parser.parse_variables(module_path)
            assert hcl_validator.has_variable(variables, "name_prefix"), \
                f"Module {module_name} missing name_prefix variable"

    def test_cluster_name_variable_in_cluster_modules(self, module_paths, terraform_parser, hcl_validator):
        """Test cluster_name variable in cluster-related modules."""
        cluster_modules = ["vpc", "eks_cluster", "eks_node_group", "security_groups", "kms"]
        
        for module_name in cluster_modules:
            module_path = module_paths[module_name]
            variables = terraform_parser.parse_variables(module_path)
            assert hcl_validator.has_variable(variables, "cluster_name"), \
                f"Module {module_name} missing cluster_name variable"

    def test_tags_variable_in_all_modules(self, module_paths, terraform_parser, hcl_validator):
        """Test tags variable exists in all modules for tagging."""
        for module_name, module_path in module_paths.items():
            variables = terraform_parser.parse_variables(module_path)
            assert hcl_validator.has_variable(variables, "tags"), \
                f"Module {module_name} missing tags variable"

    def test_encryption_variable_in_relevant_modules(self, module_paths, terraform_parser, hcl_validator):
        """Test encryption variables in relevant modules."""
        encryption_modules = ["eks_cluster", "eks_node_group", "kms"]
        
        for module_name in encryption_modules:
            module_path = module_paths[module_name]
            variables = terraform_parser.parse_variables(module_path)
            
            # At least one encryption-related variable should exist
            encryption_vars = [v for v in variables.keys() if "encrypt" in v.lower() or "kms" in v.lower()]
            assert len(encryption_vars) > 0, \
                f"Module {module_name} should have encryption-related variables"
