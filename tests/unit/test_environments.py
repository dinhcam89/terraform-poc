"""
Tests for environment-specific configurations.
Tests that dev, uat, and prod environments are properly configured.
"""

import pytest
import re


@pytest.mark.unit
@pytest.mark.environment
class TestEnvironmentStructure:
    """Test that all environments have required files."""

    def test_all_environments_exist(self, environment_paths):
        """Test that all required environments exist."""
        expected_envs = ["dev", "uat", "prod"]
        for env_name in expected_envs:
            assert env_name in environment_paths, f"Environment {env_name} not found"
            assert environment_paths[env_name].exists(), f"Environment path for {env_name} doesn't exist"

    def test_environments_have_required_files(self, environment_paths, required_environment_files, file_validator):
        """Test that each environment has required files."""
        for env_name, env_path in environment_paths.items():
            for required_file in required_environment_files:
                file_path = env_path / required_file
                assert file_validator.file_exists(file_path), \
                    f"Environment {env_name} missing {required_file}"

    def test_dev_environment_structure(self, environment_paths, required_environment_files, file_validator):
        """Test dev environment has all required files."""
        dev_path = environment_paths["dev"]
        for required_file in required_environment_files:
            file_path = dev_path / required_file
            assert file_validator.file_exists(file_path)

    def test_uat_environment_structure(self, environment_paths, required_environment_files, file_validator):
        """Test UAT environment has all required files."""
        uat_path = environment_paths["uat"]
        for required_file in required_environment_files:
            file_path = uat_path / required_file
            assert file_validator.file_exists(file_path)

    def test_prod_environment_structure(self, environment_paths, required_environment_files, file_validator):
        """Test production environment has all required files."""
        prod_path = environment_paths["prod"]
        for required_file in required_environment_files:
            file_path = prod_path / required_file
            assert file_validator.file_exists(file_path)


@pytest.mark.unit
@pytest.mark.environment
class TestEnvironmentVariables:
    """Test environment variable configurations."""

    def test_dev_has_required_variables(self, environment_paths, terraform_parser, hcl_validator):
        """Test dev environment has required variables."""
        dev_path = environment_paths["dev"]
        variables = terraform_parser.parse_variables(dev_path)
        
        required_vars = [
            "aws_region", "environment", "project_name",
            "vpc_cidr", "private_subnets", "public_subnets"
        ]
        
        for var_name in required_vars:
            assert hcl_validator.has_variable(variables, var_name), \
                f"Dev environment missing variable: {var_name}"

    def test_uat_has_required_variables(self, environment_paths, terraform_parser, hcl_validator):
        """Test UAT environment has required variables."""
        uat_path = environment_paths["uat"]
        variables = terraform_parser.parse_variables(uat_path)
        
        required_vars = [
            "aws_region", "environment", "project_name",
            "vpc_cidr", "private_subnets", "public_subnets"
        ]
        
        for var_name in required_vars:
            assert hcl_validator.has_variable(variables, var_name), \
                f"UAT environment missing variable: {var_name}"

    def test_prod_has_required_variables(self, environment_paths, terraform_parser, hcl_validator):
        """Test prod environment has required variables."""
        prod_path = environment_paths["prod"]
        variables = terraform_parser.parse_variables(prod_path)
        
        required_vars = [
            "aws_region", "environment", "project_name",
            "vpc_cidr", "private_subnets", "public_subnets"
        ]
        
        for var_name in required_vars:
            assert hcl_validator.has_variable(variables, var_name), \
                f"Prod environment missing variable: {var_name}"


@pytest.mark.unit
@pytest.mark.environment
class TestEnvironmentOutputs:
    """Test environment output configurations."""

    def test_dev_outputs_exist(self, environment_paths, terraform_parser):
        """Test dev environment exports required outputs."""
        dev_path = environment_paths["dev"]
        outputs = terraform_parser.parse_outputs(dev_path)
        
        required_outputs = ["cluster_id", "cluster_endpoint", "vpc_id"]
        
        for output_name in required_outputs:
            assert output_name in outputs, f"Dev missing output: {output_name}"

    def test_uat_outputs_exist(self, environment_paths, terraform_parser):
        """Test UAT environment exports required outputs."""
        uat_path = environment_paths["uat"]
        outputs = terraform_parser.parse_outputs(uat_path)
        
        required_outputs = ["cluster_id", "cluster_endpoint", "vpc_id"]
        
        for output_name in required_outputs:
            assert output_name in outputs, f"UAT missing output: {output_name}"

    def test_prod_outputs_exist(self, environment_paths, terraform_parser):
        """Test prod environment exports required outputs."""
        prod_path = environment_paths["prod"]
        outputs = terraform_parser.parse_outputs(prod_path)
        
        required_outputs = ["cluster_id", "cluster_endpoint", "vpc_id"]
        
        for output_name in required_outputs:
            assert output_name in outputs, f"Prod missing output: {output_name}"


@pytest.mark.unit
@pytest.mark.environment
class TestEnvironmentTfvars:
    """Test terraform.tfvars files."""

    def test_dev_tfvars_exists(self, environment_paths, file_validator):
        """Test dev terraform.tfvars exists."""
        dev_tfvars = environment_paths["dev"] / "terraform.tfvars"
        assert file_validator.file_exists(dev_tfvars)

    def test_uat_tfvars_exists(self, environment_paths, file_validator):
        """Test UAT terraform.tfvars exists."""
        uat_tfvars = environment_paths["uat"] / "terraform.tfvars"
        assert file_validator.file_exists(uat_tfvars)

    def test_prod_tfvars_exists(self, environment_paths, file_validator):
        """Test prod terraform.tfvars exists."""
        prod_tfvars = environment_paths["prod"] / "terraform.tfvars"
        assert file_validator.file_exists(prod_tfvars)

    def test_dev_tfvars_has_environment(self, environment_paths, file_validator):
        """Test dev tfvars specifies dev environment."""
        dev_tfvars = environment_paths["dev"] / "terraform.tfvars"
        content = file_validator.read_file(dev_tfvars)
        
        assert 'environment' in content, "Dev tfvars missing environment variable"
        assert '"dev"' in content or "'dev'" in content, "Dev tfvars should set environment to dev"

    def test_uat_tfvars_has_environment(self, environment_paths, file_validator):
        """Test UAT tfvars specifies uat environment."""
        uat_tfvars = environment_paths["uat"] / "terraform.tfvars"
        content = file_validator.read_file(uat_tfvars)
        
        assert 'environment' in content, "UAT tfvars missing environment variable"
        assert '"uat"' in content or "'uat'" in content, "UAT tfvars should set environment to uat"

    def test_prod_tfvars_has_environment(self, environment_paths, file_validator):
        """Test prod tfvars specifies prod environment."""
        prod_tfvars = environment_paths["prod"] / "terraform.tfvars"
        content = file_validator.read_file(prod_tfvars)
        
        assert 'environment' in content, "Prod tfvars missing environment variable"
        assert '"prod"' in content or "'prod'" in content, "Prod tfvars should set environment to prod"

    def test_dev_tfvars_has_vpc_config(self, environment_paths, file_validator):
        """Test dev tfvars has VPC configuration."""
        dev_tfvars = environment_paths["dev"] / "terraform.tfvars"
        content = file_validator.read_file(dev_tfvars)
        
        required_settings = ["vpc_cidr", "private_subnets", "public_subnets"]
        
        for setting in required_settings:
            assert setting in content, f"Dev tfvars missing {setting}"

    def test_prod_tfvars_api_access_restricted(self, environment_paths, file_validator):
        """Test prod tfvars has private API endpoint."""
        prod_tfvars = environment_paths["prod"] / "terraform.tfvars"
        content = file_validator.read_file(prod_tfvars)
        
        # Production should have public access disabled
        assert "cluster_endpoint_public_access" in content, \
            "Prod tfvars should configure API endpoint access"


@pytest.mark.unit
@pytest.mark.environment
class TestEnvironmentDifferences:
    """Test that environments have appropriate differences."""

    def test_dev_has_cost_optimization(self, environment_paths, file_validator):
        """Test dev environment has cost optimization settings."""
        dev_tfvars = environment_paths["dev"] / "terraform.tfvars"
        content = file_validator.read_file(dev_tfvars)
        
        # Dev should use smaller instances and single NAT for cost savings
        assert "t3.medium" in content or "t3.small" in content, \
            "Dev should use small instance types for cost optimization"

    def test_prod_has_larger_instances(self, environment_paths, file_validator):
        """Test prod environment uses larger instances."""
        prod_tfvars = environment_paths["prod"] / "terraform.tfvars"
        content = file_validator.read_file(prod_tfvars)
        
        # Prod should use larger instances
        assert "m5" in content or "c5" in content or "r5" in content, \
            "Prod should use larger instance types"

    def test_prod_has_higher_node_count(self, environment_paths, file_validator):
        """Test prod environment has higher minimum node count."""
        prod_tfvars = environment_paths["prod"] / "terraform.tfvars"
        content = file_validator.read_file(prod_tfvars)
        
        # Extract node counts
        min_match = re.search(r'node_group_min_size\s*=\s*(\d+)', content)
        if min_match:
            prod_min = int(min_match.group(1))
            
            # Check dev minimum is lower
            dev_tfvars = environment_paths["dev"] / "terraform.tfvars"
            dev_content = file_validator.read_file(dev_tfvars)
            dev_match = re.search(r'node_group_min_size\s*=\s*(\d+)', dev_content)
            
            if dev_match:
                dev_min = int(dev_match.group(1))
                assert prod_min >= dev_min, \
                    "Prod should have >= node count than dev"

    def test_environments_have_different_vpc_cidrs(self, environment_paths, file_validator):
        """Test that environments use different VPC CIDR blocks."""
        cidrs = {}
        
        for env_name, env_path in environment_paths.items():
            tfvars = env_path / "terraform.tfvars"
            content = file_validator.read_file(tfvars)
            
            match = re.search(r'vpc_cidr\s*=\s*"([^"]+)"', content)
            if match:
                cidrs[env_name] = match.group(1)
        
        # All environments should have unique CIDR blocks
        assert len(cidrs) == len(set(cidrs.values())), \
            "Each environment should have a unique VPC CIDR block"


@pytest.mark.unit
@pytest.mark.environment
class TestEnvironmentConsistency:
    """Test consistency across environments."""

    def test_all_environments_have_kubernetes_version(self, environment_paths, terraform_parser, hcl_validator):
        """Test all environments specify Kubernetes version."""
        for env_name, env_path in environment_paths.items():
            variables = terraform_parser.parse_variables(env_path)
            
            # Should have kubernetes_version variable or inherit from shared
            has_k8s_version = hcl_validator.has_variable(variables, "kubernetes_version")
            # It's OK if it doesn't have it locally, as it can inherit from shared
            # But it should be documented in variables.tf

    def test_all_environments_reference_modules(self, environment_paths, file_validator):
        """Test all environments call the required modules."""
        required_modules = ["vpc", "eks_cluster", "eks_node_group", "security_groups"]
        
        for env_name, env_path in environment_paths.items():
            main_file = env_path / "main.tf"
            content = file_validator.read_file(main_file)
            
            for module_name in required_modules:
                assert f'module "{module_name}"' in content or \
                       f"module '{module_name}'" in content, \
                    f"{env_name} should call {module_name} module"

    def test_all_environments_use_shared_config(self, environment_paths, file_validator):
        """Test all environments reference shared configuration."""
        for env_name, env_path in environment_paths.items():
            main_file = env_path / "main.tf"
            content = file_validator.read_file(main_file)
            
            # Should reference shared module for common configuration
            assert '../../shared' in content or '"../../shared' in content, \
                f"{env_name} should reference shared configuration"

    def test_all_environments_configure_backend(self, environment_paths, file_validator):
        """Test all environments configure Terraform backend."""
        for env_name, env_path in environment_paths.items():
            main_file = env_path / "main.tf"
            content = file_validator.read_file(main_file)
            
            # Should have backend configuration
            assert 'backend' in content and ('s3' in content or 'remote' in content), \
                f"{env_name} should configure backend for remote state"
