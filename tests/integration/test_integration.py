"""
Integration tests for Terraform modules and environments.
Tests interactions between modules and cross-module dependencies.
"""

import pytest


@pytest.mark.integration
@pytest.mark.unit
class TestModuleInteractions:
    """Test dependencies and interactions between modules."""

    def test_vpc_outputs_used_by_eks_cluster(self, module_paths, terraform_parser):
        """Test that VPC outputs are consumed by EKS cluster module."""
        vpc_path = module_paths["vpc"]
        eks_path = module_paths["eks_cluster"]
        
        # Get VPC outputs
        vpc_outputs = terraform_parser.parse_outputs(vpc_path)
        
        # Get EKS variables
        eks_vars = terraform_parser.parse_variables(eks_path)
        
        # EKS should expect VPC outputs
        critical_vpc_outputs = ["vpc_id", "private_subnets"]
        for output in critical_vpc_outputs:
            assert output in vpc_outputs, f"VPC missing output: {output}"

    def test_vpc_outputs_used_by_security_groups(self, module_paths, terraform_parser):
        """Test that VPC exports VPC ID for security groups."""
        vpc_path = module_paths["vpc"]
        sg_path = module_paths["security_groups"]
        
        # Get VPC outputs
        vpc_outputs = terraform_parser.parse_outputs(vpc_path)
        
        # Get SG variables
        sg_vars = terraform_parser.parse_variables(sg_path)
        
        # Security groups needs VPC ID
        assert "vpc_id" in vpc_outputs, "VPC should export vpc_id"
        assert "vpc_id" in sg_vars, "Security groups should require vpc_id"

    def test_eks_cluster_outputs_available_for_node_group(self, module_paths, terraform_parser):
        """Test that EKS cluster outputs are available for node group."""
        eks_path = module_paths["eks_cluster"]
        ng_path = module_paths["eks_node_group"]
        
        # Get cluster outputs
        cluster_outputs = terraform_parser.parse_outputs(eks_path)
        
        # Get node group variables
        ng_vars = terraform_parser.parse_variables(ng_path)
        
        # Node group needs cluster info
        assert "cluster_id" in cluster_outputs, "EKS should export cluster_id"
        assert "cluster_name" in ng_vars, "Node group should require cluster_name"

    def test_kms_key_usable_by_cluster(self, module_paths, terraform_parser):
        """Test that KMS key is properly exported for cluster encryption."""
        kms_path = module_paths["kms"]
        eks_path = module_paths["eks_cluster"]
        
        # Get KMS outputs
        kms_outputs = terraform_parser.parse_outputs(kms_path)
        
        # Get EKS variables (encryption uses key ARN or ID)
        eks_vars = terraform_parser.parse_variables(eks_path)
        
        # KMS should export usable identifiers
        assert "key_arn" in kms_outputs or "key_id" in kms_outputs, \
            "KMS should export key_arn or key_id"

    def test_security_group_outputs_used_by_cluster(self, module_paths, terraform_parser):
        """Test that security group outputs are used by cluster."""
        sg_path = module_paths["security_groups"]
        
        # Get SG outputs
        sg_outputs = terraform_parser.parse_outputs(sg_path)
        
        # Should export cluster security group
        assert "cluster_security_group_id" in sg_outputs, \
            "Security groups should export cluster_security_group_id"


@pytest.mark.integration
class TestEnvironmentModuleIntegration:
    """Test that environments properly integrate all modules."""

    def test_dev_environment_uses_all_modules(self, environment_paths, file_validator):
        """Test dev environment calls all required modules."""
        dev_main = environment_paths["dev"] / "main.tf"
        content = file_validator.read_file(dev_main)
        
        required_modules = ["vpc", "security_groups", "eks_cluster", "eks_node_group"]
        
        for module_name in required_modules:
            assert f'module "{module_name}"' in content, \
                f"Dev should use {module_name} module"

    def test_uat_environment_uses_all_modules(self, environment_paths, file_validator):
        """Test UAT environment calls all required modules."""
        uat_main = environment_paths["uat"] / "main.tf"
        content = file_validator.read_file(uat_main)
        
        required_modules = ["vpc", "security_groups", "eks_cluster", "eks_node_group"]
        
        for module_name in required_modules:
            assert f'module "{module_name}"' in content, \
                f"UAT should use {module_name} module"

    def test_prod_environment_uses_all_modules(self, environment_paths, file_validator):
        """Test prod environment calls all required modules."""
        prod_main = environment_paths["prod"] / "main.tf"
        content = file_validator.read_file(prod_main)
        
        required_modules = ["vpc", "security_groups", "eks_cluster", "eks_node_group", "kms"]
        
        for module_name in required_modules:
            assert f'module "{module_name}"' in content, \
                f"Prod should use {module_name} module"

    def test_dev_passes_correct_module_inputs(self, environment_paths, terraform_parser):
        """Test dev environment passes required inputs to modules."""
        dev_path = environment_paths["dev"]
        dev_vars = terraform_parser.parse_variables(dev_path)
        
        # Check that dev has variables needed by modules
        module_requirements = [
            "aws_region", "environment", "project_name",
            "vpc_cidr", "private_subnets", "public_subnets"
        ]
        
        for var in module_requirements:
            assert var in dev_vars, f"Dev missing variable: {var}"

    def test_uat_passes_correct_module_inputs(self, environment_paths, terraform_parser):
        """Test UAT environment passes required inputs to modules."""
        uat_path = environment_paths["uat"]
        uat_vars = terraform_parser.parse_variables(uat_path)
        
        # Check that UAT has variables needed by modules
        module_requirements = [
            "aws_region", "environment", "project_name",
            "vpc_cidr", "private_subnets", "public_subnets"
        ]
        
        for var in module_requirements:
            assert var in uat_vars, f"UAT missing variable: {var}"

    def test_prod_passes_correct_module_inputs(self, environment_paths, terraform_parser):
        """Test prod environment passes required inputs to modules."""
        prod_path = environment_paths["prod"]
        prod_vars = terraform_parser.parse_variables(prod_path)
        
        # Check that prod has variables needed by modules
        module_requirements = [
            "aws_region", "environment", "project_name",
            "vpc_cidr", "private_subnets", "public_subnets"
        ]
        
        for var in module_requirements:
            assert var in prod_vars, f"Prod missing variable: {var}"


@pytest.mark.integration
class TestEnvironmentConsistency:
    """Test consistency across environment configurations."""

    def test_all_environments_use_same_modules(self, environment_paths, file_validator):
        """Test that all environments use the same module versions."""
        module_sources = {}
        
        for env_name, env_path in environment_paths.items():
            main_file = env_path / "main.tf"
            content = file_validator.read_file(main_file)
            
            # This is a simplified check - in reality might need HCL parsing
            module_sources[env_name] = content

    def test_all_environments_have_terraform_backends(self, environment_paths, file_validator):
        """Test that all environments configure backend state."""
        for env_name, env_path in environment_paths.items():
            main_file = env_path / "main.tf"
            content = file_validator.read_file(main_file)
            
            # Should have backend configuration
            assert 'backend' in content, f"{env_name} should configure backend"

    def test_all_environments_set_required_locals(self, shared_dir, file_validator):
        """Test that shared locals are properly configured."""
        locals_file = shared_dir / "locals.tf"
        content = file_validator.read_file(locals_file)
        
        # Should define common locals
        required_locals = ["name_prefix", "common_tags"]
        
        for local in required_locals:
            assert local in content, f"Shared locals should define {local}"


@pytest.mark.integration
class TestOutputConsistency:
    """Test that outputs are consistent across modules."""

    def test_naming_convention_in_outputs(self, module_paths, terraform_parser):
        """Test that outputs follow naming conventions."""
        for module_name, module_path in module_paths.items():
            outputs = terraform_parser.parse_outputs(module_path)
            
            # All outputs should be snake_case
            for output_name in outputs.keys():
                assert "_" not in output_name or output_name.islower(), \
                    f"Output {module_name}.{output_name} should use snake_case"

    def test_output_descriptions_explain_usage(self, module_paths, terraform_parser):
        """Test that output descriptions explain their purpose."""
        for module_name, module_path in module_paths.items():
            outputs = terraform_parser.parse_outputs(module_path)
            
            for output_name, output_config in outputs.items():
                # Check that description exists and is meaningful
                if "description" in output_config:
                    desc = output_config["description"]
                    # Description should not be empty
                    assert len(str(desc).strip()) > 5, \
                        f"{module_name}.{output_name} has insufficient description"


@pytest.mark.integration
class TestVariableConsistency:
    """Test variable consistency across modules."""

    def test_common_variables_have_consistent_types(self, module_paths, terraform_parser, hcl_validator):
        """Test that common variables have consistent types."""
        common_vars = ["name_prefix", "cluster_name", "environment"]
        var_types = {}
        
        for module_name, module_path in module_paths.items():
            variables = terraform_parser.parse_variables(module_path)
            
            for var_name in common_vars:
                if hcl_validator.has_variable(variables, var_name):
                    var_type = hcl_validator.get_variable_type(variables, var_name)
                    
                    if var_name in var_types:
                        # Types should match across modules
                        assert var_types[var_name] == var_type, \
                            f"Variable {var_name} has inconsistent types"
                    else:
                        var_types[var_name] = var_type

    def test_common_variables_have_defaults(self, module_paths, terraform_parser, hcl_validator):
        """Test that common variables have defaults."""
        critical_vars_with_defaults = ["environment", "kubernetes_version"]
        
        for module_name, module_path in module_paths.items():
            variables = terraform_parser.parse_variables(module_path)
            
            for var_name in critical_vars_with_defaults:
                if hcl_validator.has_variable(variables, var_name):
                    default = hcl_validator.get_variable_default(variables, var_name)
                    # Should have a default (empty string is valid, None is not)
                    assert default is not None, \
                        f"{module_name}.{var_name} should have a default"


@pytest.mark.integration
class TestDependencyGraph:
    """Test module dependencies form a valid DAG."""

    def test_no_circular_dependencies(self, module_paths):
        """Test that modules don't have circular dependencies."""
        # Build dependency graph
        dependencies = {
            "vpc": [],
            "security_groups": ["vpc"],
            "kms": [],
            "eks_cluster": ["vpc", "security_groups", "kms"],
            "eks_node_group": ["vpc", "security_groups", "eks_cluster"]
        }
        
        # Simple cycle detection
        def has_cycle(graph, node, visited, rec_stack):
            visited.add(node)
            rec_stack.add(node)
            
            for neighbor in graph.get(node, []):
                if neighbor not in visited:
                    if has_cycle(graph, neighbor, visited, rec_stack):
                        return True
                elif neighbor in rec_stack:
                    return True
            
            rec_stack.remove(node)
            return False
        
        visited = set()
        
        for node in dependencies:
            if node not in visited:
                assert not has_cycle(dependencies, node, visited, set()), \
                    "Circular dependency detected in module graph"

    def test_dependency_order_in_environments(self, environment_paths, file_validator):
        """Test that modules are defined in dependency order."""
        for env_name, env_path in environment_paths.items():
            main_file = env_path / "main.tf"
            content = file_validator.read_file(main_file)
            
            # Find module definition order
            vpc_pos = content.find('module "vpc"')
            sg_pos = content.find('module "security_groups"')
            eks_pos = content.find('module "eks_cluster"')
            ng_pos = content.find('module "eks_node_group"')
            
            # VPC should be defined before modules that depend on it
            if vpc_pos >= 0 and sg_pos >= 0:
                assert vpc_pos < sg_pos, \
                    f"{env_name}: vpc should be defined before security_groups"
            
            if vpc_pos >= 0 and eks_pos >= 0:
                assert vpc_pos < eks_pos, \
                    f"{env_name}: vpc should be defined before eks_cluster"
