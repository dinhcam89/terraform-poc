# Terraform Testing Guide

This directory contains a comprehensive Python-based test suite for validating the Terraform EKS infrastructure code without requiring AWS deployment.

## Overview

The test suite includes:
- **Unit tests** for module structure, variables, and outputs
- **Environment tests** for environment-specific configurations
- **Syntax tests** for Terraform best practices and formatting
- **Integration tests** (in progress) for cross-module validation

Total: **60+ test methods** across 4 test modules validating code quality and consistency.

## Quick Start

### Install Dependencies

```bash
# Install pytest and required libraries
pip install -r requirements-test.txt
```

### Run All Tests

```bash
# Run all tests with verbose output
pytest -v

# Run tests with coverage report
pytest --cov=. --cov-report=html

# Run tests in parallel (faster execution)
pytest -n auto
```

### Run Specific Test Categories

```bash
# Run only unit tests
pytest -m unit

# Run only module tests
pytest -m module

# Run only environment tests
pytest -m environment

# Run only syntax tests
pytest -m syntax

# Run only integration tests
pytest -m integration
```

### Run Specific Test Files

```bash
# Test module structure
pytest tests/unit/test_modules.py -v

# Test variable definitions
pytest tests/unit/test_variables.py -v

# Test environment configurations
pytest tests/unit/test_environments.py -v

# Test Terraform syntax
pytest tests/unit/test_syntax.py -v
```

### Run Tests for Specific Components

```bash
# Test only VPC module
pytest -m vpc

# Test only EKS cluster module
pytest -m eks_cluster

# Test only prod environment
pytest -m prod

# Test dev and UAT environments
pytest -m "dev or uat"
```

## Test Suite Organization

### conftest.py (Pytest Configuration)

Contains all fixtures and utility classes used across tests:

#### Fixtures
- `terraform_root` - Path to Terraform root directory
- `modules_dir` - Path to modules directory
- `environments_dir` - Path to environments directory
- `shared_dir` - Path to shared configuration directory
- `module_paths` - Dictionary of module paths
- `environment_paths` - Dictionary of environment paths
- `terraform_parser` - TerraformParser utility instance
- `hcl_validator` - HCLValidator utility instance
- `file_validator` - FileValidator utility instance
- `sample_tfvars` - Sample terraform.tfvars for testing

#### Utility Classes

**TerraformParser**
- `parse_hcl_file(filepath)` - Parse HCL file content
- `parse_variables(filepath)` - Extract variables from files
- `parse_outputs(filepath)` - Extract outputs from files
- `validate_syntax(filepath)` - Validate Terraform syntax
- `format_check(filepath)` - Check Terraform formatting

**HCLValidator**
- `has_required_blocks()` - Check for required blocks
- `has_variable(variables, name)` - Check if variable exists
- `get_variable_type(variables, name)` - Get variable type
- `get_variable_default(variables, name)` - Get default value
- `variable_has_description(variables, name)` - Check variable documentation
- `output_has_description(outputs, name)` - Check output documentation

**FileValidator**
- `file_exists(filepath)` - Check if file exists
- `directory_exists(dirpath)` - Check if directory exists
- `get_files_in_directory(dirpath, pattern)` - List matching files
- `read_file(filepath)` - Read file contents
- `file_contains(filepath, text)` - Check file content

### test_modules.py (Module Structure Tests)

**25+ test methods** validating module structure and content:

#### TestModuleStructure (6 tests)
- All modules exist
- Modules have required files (main.tf, variables.tf, outputs.tf)
- Modules are not empty

#### TestVPCModule (4 tests)
- VPC has required variables (name_prefix, cluster_name, vpc_cidr, etc.)
- VPC exports required outputs (vpc_id, vpc_cidr_block, etc.)
- VPC has proper variable types and defaults

#### TestEKSClusterModule (4 tests)
- EKS cluster has required variables
- EKS cluster exports required outputs
- Kubernetes version defaults are set
- Endpoint configuration is present

#### TestNodeGroupModule (4 tests)
- Node group has sizing variables
- Node group has instance type configuration
- Node group exports required outputs
- Auto-scaling is configured

#### TestSecurityGroupsModule (2 tests)
- Security groups defined with required variables
- Required security groups exist (cluster, node, pod)

#### TestKMSModule (3 tests)
- KMS key configuration present
- Key alias defined
- Required outputs exported

#### TestSharedVariables (3 tests)
- Shared configuration exists
- Shared variables are documented
- Critical variables present in shared config

### test_variables.py (Variable Validation Tests)

**20+ test methods** validating variable definitions and documentation:

#### TestVariableTypes (3 tests)
- All module variables have type definitions
- Shared variables have proper types
- Variable types are valid (string, number, list, map, etc.)

#### TestVariableDefaults (4 tests)
- Critical variables have defaults
- Environment variable has validation
- Instance type defaults are set
- Log retention defaults configured

#### TestSharedVariableDefaults (3 tests)
- Shared defaults for kubernetes_version
- Region defaults configured
- Environment variable defaults

#### TestVariableValidation (3 tests)
- Environment variable has validation rules
- Node scaling parameters are coherent
- Log retention values are reasonable

#### TestVariableDocumentation (5 tests)
- All variables have descriptions
- Descriptions are meaningful
- Critical variables are documented
- Shared variables are documented

#### TestCriticalVariables (4 tests)
- name_prefix in all modules
- cluster_name in all cluster modules
- tags applied to all resources
- Encryption enabled where required

### test_environments.py (Environment Configuration Tests)

**25+ test methods** validating environment-specific configurations:

#### TestEnvironmentStructure (6 tests)
- All environments exist (dev, uat, prod)
- Each environment has required files
- Individual environment structure validation

#### TestEnvironmentVariables (3 tests)
- Dev environment has required variables
- UAT environment has required variables
- Prod environment has required variables

#### TestEnvironmentOutputs (3 tests)
- Dev exports cluster_id, endpoint, vpc_id
- UAT exports required outputs
- Prod exports required outputs

#### TestEnvironmentTfvars (6 tests)
- terraform.tfvars files exist
- Environment variable set correctly
- VPC configuration present
- Prod API access is restricted

#### TestEnvironmentDifferences (5 tests)
- Dev uses cost optimization (small instances)
- Prod uses larger instances
- Prod has higher node count
- Environments use different VPC CIDR blocks

#### TestEnvironmentConsistency (2 tests)
- All environments specify Kubernetes version
- All environments reference required modules

### test_syntax.py (Syntax Validation Tests)

**20+ test methods** validating Terraform best practices:

#### TestTerraformSyntax (5 tests)
- Module .tf files are valid HCL
- Environment .tf files are valid HCL
- Variables files are valid HCL
- Outputs files are valid HCL

#### TestTerraformNaming (3 tests)
- Variable names use snake_case
- Output names use snake_case
- Local values use snake_case

#### TestTerraformBestPractices (6 tests)
- All variables have descriptions
- All outputs have descriptions
- Modules specify source
- Modules use relative paths
- No hardcoded regions
- No hardcoded credentials

#### TestTerraformVersionConstraints (3 tests)
- Modules specify Terraform version
- Environments specify Terraform version
- AWS provider version specified

#### TestTerraformResourceQuality (5 tests)
- VPC enables DNS
- EKS cluster enables logging
- Node group has IAM role
- Security groups have descriptions
- KMS key is enabled

#### TestTerraformComments (2 tests)
- Modules have explanatory comments
- Complex resources are documented

## Test Markers

Custom pytest markers for selective test execution:

```bash
# By test type
pytest -m unit              # Structure and validation tests
pytest -m integration       # Cross-module tests
pytest -m syntax           # Code quality tests

# By component
pytest -m module           # Module structure tests
pytest -m environment      # Environment tests
pytest -m vpc              # VPC module tests
pytest -m eks_cluster      # EKS cluster tests
pytest -m eks_node_group   # Node group tests
pytest -m security_groups  # Security group tests
pytest -m kms              # KMS module tests

# By environment
pytest -m dev              # Dev environment tests
pytest -m uat              # UAT environment tests
pytest -m prod             # Prod environment tests
pytest -m "dev or uat"     # Dev and UAT tests

# Complex combinations
pytest -m "unit and module"      # Unit tests for modules
pytest -m "not slow"             # Exclude slow tests
pytest -m "(unit or integration) and not slow"  # Specific tests
```

## Writing New Tests

### Basic Test Structure

```python
import pytest

@pytest.mark.unit  # Marker for test type
@pytest.mark.module  # Component marker
class TestNewModule:
    """Test documentation."""
    
    def test_something(self, fixture_name):
        """Test specific behavior."""
        # Arrange
        expected = "value"
        
        # Act
        actual = some_function(fixture_name)
        
        # Assert
        assert actual == expected
```

### Using Fixtures

```python
def test_module_structure(self, module_paths, file_validator):
    """Use fixtures for reusable test setup."""
    vpc_path = module_paths["vpc"]
    main_file = vpc_path / "main.tf"
    
    assert file_validator.file_exists(main_file)
```

### Testing Terraform Files

```python
def test_variable_defaults(self, module_paths, terraform_parser, hcl_validator):
    """Parse and validate Terraform content."""
    vpc_path = module_paths["vpc"]
    variables = terraform_parser.parse_variables(vpc_path)
    
    # Check variable exists
    assert hcl_validator.has_variable(variables, "vpc_cidr")
    
    # Check type
    assert hcl_validator.get_variable_type(variables, "vpc_cidr") == "string"
```

## CI/CD Integration

### GitHub Actions Example

Create `.github/workflows/terraform-tests.yml`:

```yaml
name: Terraform Tests

on: [push, pull_request]

jobs:
  test:
    runs-on: ubuntu-latest
    
    steps:
    - uses: actions/checkout@v3
    
    - name: Set up Python
      uses: actions/setup-python@v4
      with:
        python-version: '3.10'
    
    - name: Install dependencies
      run: |
        pip install -r terraform/requirements-test.txt
    
    - name: Run tests
      run: |
        cd terraform
        pytest -v --cov=. --cov-report=xml
    
    - name: Upload coverage
      uses: codecov/codecov-action@v3
      with:
        files: ./terraform/coverage.xml
```

## Test Output Examples

### Successful Test Run

```
tests/unit/test_modules.py::TestModuleStructure::test_all_modules_exist PASSED
tests/unit/test_modules.py::TestModuleStructure::test_modules_have_required_files PASSED
tests/unit/test_variables.py::TestVariableTypes::test_all_variables_have_types PASSED
tests/unit/test_environments.py::TestEnvironmentStructure::test_all_environments_exist PASSED
tests/unit/test_syntax.py::TestTerraformSyntax::test_module_terraform_files_valid_hcl PASSED

===== 60 passed in 2.34s =====
```

### With Coverage Report

```
Name                           Stmts   Miss  Cover
--------------------------------------------------
vpc/main.tf                      23      0   100%
eks_cluster/main.tf              34      0   100%
eks_node_group/main.tf           28      0   100%
security_groups/main.tf          31      0   100%
kms/main.tf                      18      0   100%
--------------------------------------------------
TOTAL                           134      0   100%

===== Coverage report generated =====
```

## Troubleshooting

### Common Issues

**ImportError: No module named 'hcl2'**
```bash
pip install hcl2
```

**ModuleNotFoundError in conftest**
```bash
# Ensure you're running from terraform directory
cd /path/to/c99/terraform
pytest
```

**Tests not being discovered**
```bash
# Verify test file naming
# Files must match: test_*.py
# Classes must start with: Test
# Methods must start with: test_

# Run with verbosity to see discovery
pytest --collect-only
```

**Fixture not found errors**
```bash
# Ensure conftest.py is in tests/ directory
# Check fixture names match exactly
pytest -v --fixtures  # List all available fixtures
```

### Debug Mode

```bash
# Run with debug output
pytest -vv --tb=long

# Show print statements
pytest -s

# Stop on first failure
pytest -x

# Run specific test with debug
pytest tests/unit/test_modules.py::TestModuleStructure::test_all_modules_exist -vv -s
```

## Performance Optimization

### Run Tests in Parallel

```bash
# Install pytest-xdist
pip install pytest-xdist

# Run with N workers
pytest -n auto           # Auto-detect CPU count
pytest -n 4              # Use 4 workers
```

### Focus on Changed Files

```bash
# Test only changed modules
pytest tests/unit/test_modules.py

# Test specific component
pytest -k vpc
pytest -k eks_cluster
```

## Maintenance

### Updating Tests

When Terraform code changes:

1. Run tests to identify failures
2. Update test assertions as needed
3. Add new test cases for new functionality
4. Ensure all variables have descriptions
5. Verify naming conventions

### Adding New Modules

For each new module:

1. Create tests in `test_modules.py`
2. Add variable validation tests in `test_variables.py`
3. Add syntax tests in `test_syntax.py`
4. Mark tests with appropriate markers
5. Document the module requirements

### Version Updates

When updating Terraform or dependencies:

1. Update version constraints in pytest.ini
2. Run full test suite
3. Add tests for new features
4. Update documentation

## Summary

This test suite provides:
- ✅ 60+ test methods validating code quality
- ✅ No AWS credentials or deployment required
- ✅ Fast execution (typically < 5 seconds)
- ✅ Clear, descriptive test names
- ✅ Comprehensive fixture library for extension
- ✅ CI/CD ready configuration
- ✅ Extensible architecture for new tests

All tests validate the Terraform code WITHOUT requiring AWS deployment, making it safe to run in any environment.
