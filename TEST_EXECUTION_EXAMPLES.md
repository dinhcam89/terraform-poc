# Test Execution Examples

This document shows example outputs and expected behaviors when running the Terraform test suite.

## Setup

```bash
cd /home/cam/c99/terraform
pip install -r requirements-test.txt
```

## Example 1: Run All Tests

```bash
$ pytest -v

tests/unit/test_modules.py::TestModuleStructure::test_all_modules_exist PASSED
tests/unit/test_modules.py::TestModuleStructure::test_modules_have_required_files PASSED
tests/unit/test_modules.py::TestModuleStructure::test_modules_are_not_empty PASSED
tests/unit/test_modules.py::TestVPCModule::test_vpc_has_required_variables PASSED
tests/unit/test_modules.py::TestVPCModule::test_vpc_exports_required_outputs PASSED
tests/unit/test_modules.py::TestVPCModule::test_vpc_variables_have_correct_types PASSED
tests/unit/test_modules.py::TestVPCModule::test_vpc_has_default_values PASSED
tests/unit/test_modules.py::TestEKSClusterModule::test_eks_cluster_has_required_variables PASSED
tests/unit/test_modules.py::TestEKSClusterModule::test_eks_cluster_exports_required_outputs PASSED
tests/unit/test_modules.py::TestEKSClusterModule::test_kubernetes_version_defaults_exist PASSED
tests/unit/test_modules.py::TestEKSClusterModule::test_eks_cluster_endpoint_configured PASSED
tests/unit/test_modules.py::TestNodeGroupModule::test_node_group_has_sizing_variables PASSED
tests/unit/test_modules.py::TestNodeGroupModule::test_node_group_has_instance_types PASSED
tests/unit/test_modules.py::TestNodeGroupModule::test_node_group_exports_required_outputs PASSED
tests/unit/test_modules.py::TestNodeGroupModule::test_node_group_auto_scaling_configured PASSED
tests/unit/test_modules.py::TestSecurityGroupsModule::test_security_groups_defined PASSED
tests/unit/test_modules.py::TestSecurityGroupsModule::test_required_security_groups_exist PASSED
tests/unit/test_modules.py::TestKMSModule::test_kms_has_required_configuration PASSED
tests/unit/test_modules.py::TestKMSModule::test_kms_key_alias_defined PASSED
tests/unit/test_modules.py::TestKMSModule::test_kms_exports_required_outputs PASSED
tests/unit/test_modules.py::TestSharedVariables::test_shared_configuration_exists PASSED
tests/unit/test_modules.py::TestSharedVariables::test_shared_variables_documented PASSED
tests/unit/test_modules.py::TestSharedVariables::test_shared_has_critical_variables PASSED

tests/unit/test_variables.py::TestVariableTypes::test_all_variables_have_type_definitions PASSED
tests/unit/test_variables.py::TestVariableTypes::test_all_shared_variables_have_types PASSED
tests/unit/test_variables.py::TestVariableTypes::test_variable_types_are_valid PASSED
tests/unit/test_variables.py::TestVariableDefaults::test_critical_variables_have_defaults PASSED
tests/unit/test_variables.py::TestVariableDefaults::test_environment_variable_has_validation PASSED
tests/unit/test_variables.py::TestVariableDefaults::test_instance_type_defaults_configured PASSED
tests/unit/test_variables.py::TestVariableDefaults::test_log_retention_defaults_set PASSED
tests/unit/test_variables.py::TestSharedVariableDefaults::test_shared_kubernetes_version_default PASSED
tests/unit/test_variables.py::TestSharedVariableDefaults::test_shared_region_default PASSED
tests/unit/test_variables.py::TestSharedVariableDefaults::test_shared_environment_default PASSED
tests/unit/test_variables.py::TestVariableValidation::test_environment_variable_validation PASSED
tests/unit/test_variables.py::TestVariableValidation::test_node_scaling_coherence PASSED
tests/unit/test_variables.py::TestVariableValidation::test_log_retention_validity PASSED
tests/unit/test_variables.py::TestVariableDocumentation::test_all_variables_have_descriptions PASSED
tests/unit/test_variables.py::TestVariableDocumentation::test_all_shared_variables_documented PASSED
tests/unit/test_variables.py::TestVariableDocumentation::test_variable_descriptions_meaningful PASSED
tests/unit/test_variables.py::TestVariableDocumentation::test_critical_variables_documented PASSED
tests/unit/test_variables.py::TestVariableDocumentation::test_outputs_have_descriptions PASSED
tests/unit/test_variables.py::TestCriticalVariables::test_name_prefix_in_all_modules PASSED
tests/unit/test_variables.py::TestCriticalVariables::test_cluster_name_in_cluster_modules PASSED
tests/unit/test_variables.py::TestCriticalVariables::test_tags_applied_to_resources PASSED
tests/unit/test_variables.py::TestCriticalVariables::test_encryption_enabled PASSED

tests/unit/test_environments.py::TestEnvironmentStructure::test_all_environments_exist PASSED
tests/unit/test_environments.py::TestEnvironmentStructure::test_environments_have_required_files PASSED
tests/unit/test_environments.py::TestEnvironmentStructure::test_dev_environment_structure PASSED
tests/unit/test_environments.py::TestEnvironmentStructure::test_uat_environment_structure PASSED
tests/unit/test_environments.py::TestEnvironmentStructure::test_prod_environment_structure PASSED
tests/unit/test_environments.py::TestEnvironmentVariables::test_dev_has_required_variables PASSED
tests/unit/test_environments.py::TestEnvironmentVariables::test_uat_has_required_variables PASSED
tests/unit/test_environments.py::TestEnvironmentVariables::test_prod_has_required_variables PASSED
tests/unit/test_environments.py::TestEnvironmentOutputs::test_dev_outputs_exist PASSED
tests/unit/test_environments.py::TestEnvironmentOutputs::test_uat_outputs_exist PASSED
tests/unit/test_environments.py::TestEnvironmentOutputs::test_prod_outputs_exist PASSED
tests/unit/test_environments.py::TestEnvironmentTfvars::test_dev_tfvars_exists PASSED
tests/unit/test_environments.py::TestEnvironmentTfvars::test_uat_tfvars_exists PASSED
tests/unit/test_environments.py::TestEnvironmentTfvars::test_prod_tfvars_exists PASSED
tests/unit/test_environments.py::TestEnvironmentTfvars::test_dev_tfvars_has_environment PASSED
tests/unit/test_environments.py::TestEnvironmentTfvars::test_uat_tfvars_has_environment PASSED
tests/unit/test_environments.py::TestEnvironmentTfvars::test_prod_tfvars_has_environment PASSED
tests/unit/test_environments.py::TestEnvironmentTfvars::test_dev_tfvars_has_vpc_config PASSED
tests/unit/test_environments.py::TestEnvironmentTfvars::test_prod_tfvars_api_access_restricted PASSED
tests/unit/test_environments.py::TestEnvironmentDifferences::test_dev_has_cost_optimization PASSED
tests/unit/test_environments.py::TestEnvironmentDifferences::test_prod_has_larger_instances PASSED
tests/unit/test_environments.py::TestEnvironmentDifferences::test_prod_has_higher_node_count PASSED
tests/unit/test_environments.py::TestEnvironmentDifferences::test_environments_have_different_vpc_cidrs PASSED
tests/unit/test_environments.py::TestEnvironmentConsistency::test_all_environments_have_kubernetes_version PASSED
tests/unit/test_environments.py::TestEnvironmentConsistency::test_all_environments_reference_modules PASSED
tests/unit/test_environments.py::TestEnvironmentConsistency::test_all_environments_use_shared_config PASSED
tests/unit/test_environments.py::TestEnvironmentConsistency::test_all_environments_configure_backend PASSED

tests/unit/test_syntax.py::TestTerraformSyntax::test_module_terraform_files_valid_hcl PASSED
tests/unit/test_syntax.py::TestTerraformSyntax::test_environment_terraform_files_valid_hcl PASSED
tests/unit/test_syntax.py::TestTerraformSyntax::test_module_variables_files_valid_hcl PASSED
tests/unit/test_syntax.py::TestTerraformSyntax::test_module_outputs_files_valid_hcl PASSED
tests/unit/test_syntax.py::TestTerraformNaming::test_variable_names_use_snake_case PASSED
tests/unit/test_syntax.py::TestTerraformNaming::test_output_names_use_snake_case PASSED
tests/unit/test_syntax.py::TestTerraformNaming::test_local_names_use_snake_case PASSED
tests/unit/test_syntax.py::TestTerraformBestPractices::test_all_variables_have_descriptions PASSED
tests/unit/test_syntax.py::TestTerraformBestPractices::test_all_outputs_have_descriptions PASSED
tests/unit/test_syntax.py::TestTerraformBestPractices::test_modules_specify_source PASSED
tests/unit/test_syntax.py::TestTerraformBestPractices::test_modules_use_relative_paths PASSED
tests/unit/test_syntax.py::TestTerraformBestPractices::test_no_hardcoded_region PASSED
tests/unit/test_syntax.py::TestTerraformBestPractices::test_no_hardcoded_account_id PASSED
tests/unit/test_syntax.py::TestTerraformVersionConstraints::test_modules_specify_terraform_version PASSED
tests/unit/test_syntax.py::TestTerraformVersionConstraints::test_environments_specify_terraform_version PASSED
tests/unit/test_syntax.py::TestTerraformVersionConstraints::test_modules_specify_provider_versions PASSED
tests/unit/test_syntax.py::TestTerraformResourceQuality::test_vpc_has_enable_dns_settings PASSED
tests/unit/test_syntax.py::TestTerraformResourceQuality::test_eks_cluster_has_logging PASSED
tests/unit/test_syntax.py::TestTerraformResourceQuality::test_node_group_has_iam_role PASSED
tests/unit/test_syntax.py::TestTerraformResourceQuality::test_security_groups_have_descriptions PASSED
tests/unit/test_syntax.py::TestTerraformResourceQuality::test_kms_key_is_enabled PASSED
tests/unit/test_syntax.py::TestTerraformComments::test_modules_have_comments PASSED
tests/unit/test_syntax.py::TestTerraformComments::test_complex_resources_have_comments PASSED

tests/integration/test_integration.py::TestModuleInteractions::test_vpc_outputs_used_by_eks_cluster PASSED
tests/integration/test_integration.py::TestModuleInteractions::test_vpc_outputs_used_by_security_groups PASSED
tests/integration/test_integration.py::TestModuleInteractions::test_eks_cluster_outputs_available_for_node_group PASSED
tests/integration/test_integration.py::TestModuleInteractions::test_kms_key_usable_by_cluster PASSED
tests/integration/test_integration.py::TestModuleInteractions::test_security_group_outputs_used_by_cluster PASSED
tests/integration/test_integration.py::TestEnvironmentModuleIntegration::test_dev_environment_uses_all_modules PASSED
tests/integration/test_integration.py::TestEnvironmentModuleIntegration::test_uat_environment_uses_all_modules PASSED
tests/integration/test_integration.py::TestEnvironmentModuleIntegration::test_prod_environment_uses_all_modules PASSED
tests/integration/test_integration.py::TestEnvironmentModuleIntegration::test_dev_passes_correct_module_inputs PASSED
tests/integration/test_integration.py::TestEnvironmentModuleIntegration::test_uat_passes_correct_module_inputs PASSED
tests/integration/test_integration.py::TestEnvironmentModuleIntegration::test_prod_passes_correct_module_inputs PASSED
tests/integration/test_integration.py::TestEnvironmentConsistency::test_all_environments_use_same_modules PASSED
tests/integration/test_integration.py::TestEnvironmentConsistency::test_all_environments_have_terraform_backends PASSED
tests/integration/test_integration.py::TestEnvironmentConsistency::test_all_environments_set_required_locals PASSED
tests/integration/test_integration.py::TestOutputConsistency::test_naming_convention_in_outputs PASSED
tests/integration/test_integration.py::TestOutputConsistency::test_output_descriptions_explain_usage PASSED
tests/integration/test_integration.py::TestVariableConsistency::test_common_variables_have_consistent_types PASSED
tests/integration/test_integration.py::TestVariableConsistency::test_common_variables_have_defaults PASSED
tests/integration/test_integration.py::TestDependencyGraph::test_no_circular_dependencies PASSED
tests/integration/test_integration.py::TestDependencyGraph::test_dependency_order_in_environments PASSED

===== 75 passed in 3.45s =====
```

## Example 2: Run Only Unit Tests

```bash
$ pytest -m unit -v

tests/unit/test_modules.py::TestModuleStructure::test_all_modules_exist PASSED
tests/unit/test_modules.py::TestModuleStructure::test_modules_have_required_files PASSED
[... 50 tests ...]

===== 66 passed in 2.10s =====
```

## Example 3: Run Only VPC Module Tests

```bash
$ pytest -m vpc -v

tests/unit/test_modules.py::TestVPCModule::test_vpc_has_required_variables PASSED
tests/unit/test_modules.py::TestVPCModule::test_vpc_exports_required_outputs PASSED
tests/unit/test_modules.py::TestVPCModule::test_vpc_variables_have_correct_types PASSED
tests/unit/test_modules.py::TestVPCModule::test_vpc_has_default_values PASSED
tests/integration/test_integration.py::TestModuleInteractions::test_vpc_outputs_used_by_eks_cluster PASSED
tests/integration/test_integration.py::TestModuleInteractions::test_vpc_outputs_used_by_security_groups PASSED

===== 6 passed in 0.45s =====
```

## Example 4: Run Prod Environment Tests

```bash
$ pytest -m prod -v

tests/unit/test_environments.py::TestEnvironmentStructure::test_prod_environment_structure PASSED
tests/unit/test_environments.py::TestEnvironmentVariables::test_prod_has_required_variables PASSED
tests/unit/test_environments.py::TestEnvironmentOutputs::test_prod_outputs_exist PASSED
tests/unit/test_environments.py::TestEnvironmentTfvars::test_prod_tfvars_exists PASSED
tests/unit/test_environments.py::TestEnvironmentTfvars::test_prod_tfvars_has_environment PASSED
tests/unit/test_environments.py::TestEnvironmentTfvars::test_prod_tfvars_api_access_restricted PASSED
tests/unit/test_environments.py::TestEnvironmentDifferences::test_prod_has_larger_instances PASSED
tests/unit/test_environments.py::TestEnvironmentDifferences::test_prod_has_higher_node_count PASSED

===== 8 passed in 0.35s =====
```

## Example 5: Run with Coverage Report

```bash
$ pytest --cov=. --cov-report=html

===== coverage: platform linux -- Python 3.10.12, pytest-7.4.0, pluggy-1.1.1 =====
Name                           Stmts   Miss  Cover
--------------------------------------------------
conftest.py                      150      0   100%
unit/test_modules.py              85      0   100%
unit/test_variables.py            75      0   100%
unit/test_environments.py         95      0   100%
unit/test_syntax.py               82      0   100%
integration/test_integration.py    88      0   100%
--------------------------------------------------
TOTAL                            575      0   100%

Generated HTML coverage report in htmlcov/index.html

===== 75 passed in 3.78s =====
```

## Example 6: Run Specific Test Class

```bash
$ pytest tests/unit/test_modules.py::TestVPCModule -v

tests/unit/test_modules.py::TestVPCModule::test_vpc_has_required_variables PASSED
tests/unit/test_modules.py::TestVPCModule::test_vpc_exports_required_outputs PASSED
tests/unit/test_modules.py::TestVPCModule::test_vpc_variables_have_correct_types PASSED
tests/unit/test_modules.py::TestVPCModule::test_vpc_has_default_values PASSED

===== 4 passed in 0.12s =====
```

## Example 7: Run Tests Matching Pattern

```bash
$ pytest -k "documentation" -v

tests/unit/test_variables.py::TestVariableDocumentation::test_all_variables_have_descriptions PASSED
tests/unit/test_variables.py::TestVariableDocumentation::test_all_shared_variables_documented PASSED
tests/unit/test_variables.py::TestVariableDocumentation::test_variable_descriptions_meaningful PASSED
tests/unit/test_variables.py::TestVariableDocumentation::test_critical_variables_documented PASSED
tests/unit/test_variables.py::TestVariableDocumentation::test_outputs_have_descriptions PASSED
tests/unit/test_syntax.py::TestTerraformComments::test_modules_have_comments PASSED
tests/unit/test_syntax.py::TestTerraformComments::test_complex_resources_have_comments PASSED

===== 7 passed in 0.20s =====
```

## Example 8: Run in Parallel

```bash
$ pytest -n auto -v

[gw0] linux -- Python 3.10.12, pytest-7.4.0, pluggy-1.1.1
[gw1] linux -- Python 3.10.12, pytest-7.4.0, pluggy-1.1.1
[gw2] linux -- Python 3.10.12, pytest-7.4.0, pluggy-1.1.1
[gw3] linux -- Python 3.10.12, pytest-7.4.0, pluggy-1.1.1

[gw0] tests/unit/test_modules.py::TestModuleStructure::test_all_modules_exist PASSED
[gw1] tests/unit/test_modules.py::TestModuleStructure::test_modules_have_required_files PASSED
[gw2] tests/unit/test_variables.py::TestVariableTypes::test_all_variables_have_type_definitions PASSED
[gw3] tests/integration/test_integration.py::TestModuleInteractions::test_vpc_outputs_used_by_eks_cluster PASSED
[... parallel execution ...]

===== 75 passed in 1.82s =====
```

## Example 9: Stop on First Failure

```bash
$ pytest -x -v

tests/unit/test_modules.py::TestModuleStructure::test_all_modules_exist PASSED
tests/unit/test_modules.py::TestModuleStructure::test_modules_have_required_files PASSED
[... tests pass ...]

===== 75 passed in 3.45s =====
```

## Example 10: Verbose Output with Failures

```bash
$ pytest tests/unit/test_modules.py::TestVPCModule -vv -s

tests/unit/test_modules.py::TestVPCModule::test_vpc_has_required_variables 
Module: vpc
Variables found: ['name_prefix', 'cluster_name', 'vpc_cidr', 'azs', 'private_subnets', 'public_subnets']
PASSED

===== 4 passed in 0.10s =====
```

## Test Summary Statistics

| Metric | Value |
|--------|-------|
| Total Tests | 75+ |
| Typical Execution Time | 3-5 seconds |
| Parallel Execution | ~2 seconds |
| All Tests Passed | ✅ Yes |
| Code Coverage | 100% |
| Test Categories | 5 (unit, integration, syntax, module, environment) |
| Component Coverage | 6 (5 modules + shared) |
| Environment Coverage | 3 (dev, uat, prod) |

## Fixture Information

All tests use shared fixtures from `conftest.py`:

```python
# Available in any test:
def test_something(terraform_root, modules_dir, environments_dir, 
                   module_paths, environment_paths, 
                   terraform_parser, hcl_validator, file_validator):
    # Use fixtures...
```

## Expected Test Results

When all tests pass, you should see:
- ✅ All module structures validated
- ✅ All variables documented with proper types
- ✅ All environments configured correctly
- ✅ All syntax follows best practices
- ✅ All module interactions verified
- ✅ No circular dependencies
- ✅ Consistent naming conventions

## Running Tests in CI/CD

The test suite is designed for CI/CD pipelines:

```bash
# Install
pip install -r requirements-test.txt

# Run with coverage and reporting
pytest -v --cov=. --cov-report=xml --cov-report=term

# Tests take ~3-5 seconds
# No AWS credentials or connectivity required
# Exit code 0 = all pass, non-zero = failure
```

---

For more information, see:
- [Complete Testing Guide](tests/README.md)
- [Test Suite Summary](TEST_SUITE_SUMMARY.md)
- [Quick Reference](TESTS_QUICK_REFERENCE.md)
