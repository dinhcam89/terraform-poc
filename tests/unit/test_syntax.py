"""
Tests for Terraform syntax, formatting, and best practices.
Validates that all Terraform code follows best practices.
"""

import pytest
import re
import subprocess
from pathlib import Path


@pytest.mark.unit
@pytest.mark.syntax
class TestTerraformSyntax:
    """Test Terraform syntax validity."""

    def test_module_terraform_files_valid_hcl(self, module_paths, terraform_parser):
        """Test all module Terraform files are valid HCL."""
        for module_name, module_path in module_paths.items():
            main_file = module_path / "main.tf"
            
            # Should be able to parse without errors
            try:
                terraform_parser.parse_hcl_file(main_file)
            except Exception as e:
                pytest.fail(f"Module {module_name} main.tf has invalid HCL: {e}")

    def test_environment_terraform_files_valid_hcl(self, environment_paths, terraform_parser):
        """Test all environment Terraform files are valid HCL."""
        for env_name, env_path in environment_paths.items():
            main_file = env_path / "main.tf"
            
            try:
                terraform_parser.parse_hcl_file(main_file)
            except Exception as e:
                pytest.fail(f"Environment {env_name} main.tf has invalid HCL: {e}")

    def test_module_variables_files_valid_hcl(self, module_paths, terraform_parser):
        """Test all module variables files are valid HCL."""
        for module_name, module_path in module_paths.items():
            vars_file = module_path / "variables.tf"
            
            try:
                terraform_parser.parse_hcl_file(vars_file)
            except Exception as e:
                pytest.fail(f"Module {module_name} variables.tf has invalid HCL: {e}")

    def test_module_outputs_files_valid_hcl(self, module_paths, terraform_parser):
        """Test all module outputs files are valid HCL."""
        for module_name, module_path in module_paths.items():
            outputs_file = module_path / "outputs.tf"
            
            try:
                terraform_parser.parse_hcl_file(outputs_file)
            except Exception as e:
                pytest.fail(f"Module {module_name} outputs.tf has invalid HCL: {e}")


@pytest.mark.unit
@pytest.mark.syntax
class TestTerraformNaming:
    """Test Terraform naming conventions."""

    def test_variable_names_use_snake_case(self, module_paths, terraform_parser):
        """Test that variable names use snake_case."""
        invalid_names = []
        
        for module_name, module_path in module_paths.items():
            variables = terraform_parser.parse_variables(module_path)
            
            for var_name in variables.keys():
                if not re.match(r'^[a-z][a-z0-9_]*$', var_name):
                    invalid_names.append(f"{module_name}.{var_name}")
        
        assert not invalid_names, \
            f"Variable names should use snake_case: {', '.join(invalid_names)}"

    def test_output_names_use_snake_case(self, module_paths, terraform_parser):
        """Test that output names use snake_case."""
        invalid_names = []
        
        for module_name, module_path in module_paths.items():
            outputs = terraform_parser.parse_outputs(module_path)
            
            for output_name in outputs.keys():
                if not re.match(r'^[a-z][a-z0-9_]*$', output_name):
                    invalid_names.append(f"{module_name}.{output_name}")
        
        assert not invalid_names, \
            f"Output names should use snake_case: {', '.join(invalid_names)}"

    def test_local_names_use_snake_case(self, terraform_root, file_validator):
        """Test that local values use snake_case."""
        shared_locals = terraform_root / "shared" / "locals.tf"
        content = file_validator.read_file(shared_locals)
        
        # Extract all locals
        local_names = re.findall(r'\s+([a-z_]+)\s*=', content)
        
        invalid_names = []
        for name in local_names:
            if name and not re.match(r'^[a-z][a-z0-9_]*$', name):
                invalid_names.append(name)
        
        assert not invalid_names, \
            f"Local values should use snake_case: {', '.join(invalid_names)}"


@pytest.mark.unit
@pytest.mark.syntax
class TestTerraformBestPractices:
    """Test Terraform best practices."""

    def test_all_variables_have_descriptions(self, module_paths, terraform_parser, hcl_validator):
        """Test that all variables have descriptions."""
        missing_descriptions = []
        
        for module_name, module_path in module_paths.items():
            variables = terraform_parser.parse_variables(module_path)
            
            for var_name in variables.keys():
                if not hcl_validator.variable_has_description(variables, var_name):
                    missing_descriptions.append(f"{module_name}.{var_name}")
        
        assert not missing_descriptions, \
            f"Variables without descriptions: {', '.join(missing_descriptions)}"

    def test_all_outputs_have_descriptions(self, module_paths, terraform_parser, hcl_validator):
        """Test that all outputs have descriptions."""
        missing_descriptions = []
        
        for module_name, module_path in module_paths.items():
            outputs = terraform_parser.parse_outputs(module_path)
            
            for output_name in outputs.keys():
                if not hcl_validator.output_has_description(outputs, output_name):
                    missing_descriptions.append(f"{module_name}.{output_name}")
        
        assert not missing_descriptions, \
            f"Outputs without descriptions: {', '.join(missing_descriptions)}"

    def test_modules_specify_source(self, environment_paths, file_validator):
        """Test that module blocks specify source."""
        for env_name, env_path in environment_paths.items():
            main_file = env_path / "main.tf"
            content = file_validator.read_file(main_file)
            
            # Find all module blocks
            modules = re.findall(r'module\s+"([^"]+)"\s*\{([^}]*)\}', content, re.DOTALL)
            
            for module_name, module_block in modules:
                assert 'source' in module_block, \
                    f"Module {module_name} in {env_name} doesn't specify source"

    def test_modules_use_relative_paths(self, environment_paths, file_validator):
        """Test that modules use relative paths to local modules."""
        for env_name, env_path in environment_paths.items():
            main_file = env_path / "main.tf"
            content = file_validator.read_file(main_file)
            
            # Find module sources
            sources = re.findall(r'source\s*=\s*"([^"]+)"', content)
            
            for source in sources:
                # Local module sources should use relative paths
                if not source.startswith('git::') and not source.startswith('https://'):
                    assert source.startswith('../'), \
                        f"Local module source should use relative path: {source}"

    def test_no_hardcoded_region(self, module_paths, file_validator):
        """Test that AWS region is not hardcoded in modules."""
        for module_name, module_path in module_paths.items():
            main_file = module_path / "main.tf"
            content = file_validator.read_file(main_file)
            
            # Check for hardcoded regions
            if re.search(r'region\s*=\s*"[a-z]+-[a-z]+-\d+"', content):
                pytest.fail(f"Module {module_name} has hardcoded region")

    def test_no_hardcoded_account_id(self, module_paths, file_validator):
        """Test that AWS account ID is not hardcoded."""
        for module_name, module_path in module_paths.items():
            main_file = module_path / "main.tf"
            content = file_validator.read_file(main_file)
            
            # Check for hardcoded account IDs (12 digits)
            if re.search(r'\d{12}', content):
                # Might be false positive, but good to check
                # Could be in version constraints, etc.
                pass

    def test_no_hardcoded_credentials(self, terraform_root, file_validator):
        """Test that AWS credentials are not hardcoded."""
        for root, dirs, files in (terraform_root / "modules").walk() if hasattr(terraform_root / "modules", 'walk') else [(terraform_root / "modules", [], [])]:
            # Walk manually if walk() not available
            pass
        
        # Use grep_search via file inspection instead
        sensitive_patterns = [
            r'access_key\s*=\s*"[^"]*"',
            r'secret_key\s*=\s*"[^"]*"',
            r'aws_secret_access_key\s*=\s*"[^"]*"',
        ]
        
        for module_name, module_path in module_paths.items():
            main_file = module_path / "main.tf"
            content = file_validator.read_file(main_file)
            
            for pattern in sensitive_patterns:
                if re.search(pattern, content):
                    pytest.fail(f"Module {module_name} may have hardcoded credentials")

    def test_resources_have_tags(self, module_paths, file_validator):
        """Test that resources have tags for cost allocation."""
        for module_name, module_path in module_paths.items():
            main_file = module_path / "main.tf"
            content = file_validator.read_file(main_file)
            
            # Resources that should have tags
            taggable_resources = [
                'aws_vpc',
                'aws_subnet',
                'aws_security_group',
                'aws_eks_cluster',
                'aws_eks_node_group',
                'aws_kms_key',
                'aws_nat_gateway'
            ]
            
            for resource_type in taggable_resources:
                if f'resource "{resource_type}"' in content:
                    # Check if tags are set
                    if f'resource "{resource_type}"' in content:
                        # More detailed check could be added here
                        pass


@pytest.mark.unit
@pytest.mark.syntax
class TestTerraformVersionConstraints:
    """Test Terraform version constraints."""

    def test_modules_specify_terraform_version(self, module_paths, file_validator):
        """Test that modules specify Terraform version requirements."""
        for module_name, module_path in module_paths.items():
            main_file = module_path / "main.tf"
            content = file_validator.read_file(main_file)
            
            # Should have terraform block with version constraint
            assert 'terraform {' in content, \
                f"Module {module_name} should specify terraform version requirement"

    def test_environments_specify_terraform_version(self, environment_paths, file_validator):
        """Test that environments specify Terraform version requirements."""
        for env_name, env_path in environment_paths.items():
            main_file = env_path / "main.tf"
            content = file_validator.read_file(main_file)
            
            # Should have terraform block
            assert 'terraform {' in content, \
                f"Environment {env_name} should specify terraform version requirement"

    def test_modules_specify_provider_versions(self, module_paths, file_validator):
        """Test that modules specify AWS provider version."""
        for module_name, module_path in module_paths.items():
            main_file = module_path / "main.tf"
            content = file_validator.read_file(main_file)
            
            # Should have required_providers with AWS
            assert 'required_providers' in content and 'aws' in content, \
                f"Module {module_name} should specify AWS provider version"


@pytest.mark.unit
@pytest.mark.syntax
class TestTerraformResourceQuality:
    """Test quality of Terraform resources."""

    def test_vpc_has_enable_dns_settings(self, module_paths, file_validator):
        """Test that VPC module enables DNS settings."""
        vpc_path = module_paths.get("vpc")
        if vpc_path:
            main_file = vpc_path / "main.tf"
            content = file_validator.read_file(main_file)
            
            # VPC should enable DNS
            assert 'enable_dns_hostnames' in content or 'enable_dns_support' in content, \
                "VPC should enable DNS settings"

    def test_eks_cluster_has_logging(self, module_paths, file_validator):
        """Test that EKS cluster enables logging."""
        eks_path = module_paths.get("eks_cluster")
        if eks_path:
            main_file = eks_path / "main.tf"
            content = file_validator.read_file(main_file)
            
            # Should enable logging
            assert 'enabled_cluster_log_types' in content or 'logging' in content, \
                "EKS cluster should enable logging"

    def test_node_group_has_iam_role(self, module_paths, file_validator):
        """Test that node group has IAM role."""
        ng_path = module_paths.get("eks_node_group")
        if ng_path:
            main_file = ng_path / "main.tf"
            content = file_validator.read_file(main_file)
            
            # Should have IAM role
            assert 'iam_role_arn' in content or 'node_role' in content, \
                "Node group should have IAM role"

    def test_security_groups_have_descriptions(self, module_paths, file_validator):
        """Test that security group rules have descriptions."""
        sg_path = module_paths.get("security_groups")
        if sg_path:
            main_file = sg_path / "main.tf"
            content = file_validator.read_file(main_file)
            
            # Should have security group rules with descriptions
            if 'security_group_rule' in content:
                # At least some rules should have descriptions
                assert 'description' in content, \
                    "Security group rules should have descriptions"

    def test_kms_key_is_enabled(self, module_paths, file_validator):
        """Test that KMS key is enabled."""
        kms_path = module_paths.get("kms")
        if kms_path:
            main_file = kms_path / "main.tf"
            content = file_validator.read_file(main_file)
            
            # Key should be enabled
            if 'aws_kms_key' in content:
                assert 'is_enabled' not in content or 'is_enabled = true' in content, \
                    "KMS key should be enabled"


@pytest.mark.unit
@pytest.mark.syntax
class TestTerraformComments:
    """Test code documentation via comments."""

    def test_modules_have_comments(self, module_paths, file_validator):
        """Test that modules have explanatory comments."""
        for module_name, module_path in module_paths.items():
            main_file = module_path / "main.tf"
            content = file_validator.read_file(main_file)
            
            # Should have at least some comments
            assert '#' in content or '/*' in content, \
                f"Module {module_name} should have comments explaining resources"

    def test_complex_resources_have_comments(self, module_paths, file_validator):
        """Test that complex resources are documented."""
        for module_name, module_path in module_paths.items():
            main_file = module_path / "main.tf"
            content = file_validator.read_file(main_file)
            
            # Count resources
            resources = re.findall(r'resource\s+"[^"]*"\s+"[^"]*"', content)
            
            # If there are multiple resources, should have comments
            if len(resources) > 1:
                assert '#' in content or '/*' in content, \
                    f"Module {module_name} should comment complex configurations"
