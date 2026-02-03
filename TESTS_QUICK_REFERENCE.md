# Terraform Tests - Quick Reference

## Installation

```bash
cd /home/cam/c99/terraform
pip install -r requirements-test.txt
```

## Run All Tests

```bash
pytest -v                          # Verbose output
pytest --tb=short                  # Short traceback
pytest --tb=long                   # Detailed traceback
pytest -x                          # Stop on first failure
pytest -n auto                     # Run in parallel
```

## Run by Category

```bash
pytest -m unit                     # Unit tests (structure)
pytest -m integration              # Integration tests
pytest -m syntax                   # Code quality tests
pytest -m module                   # Module tests
pytest -m environment              # Environment tests
```

## Run by Component

```bash
pytest -m vpc                      # VPC module tests
pytest -m eks_cluster              # EKS cluster module tests
pytest -m eks_node_group           # Node group module tests
pytest -m security_groups          # Security groups module tests
pytest -m kms                      # KMS module tests
```

## Run by Environment

```bash
pytest -m dev                      # Dev environment tests
pytest -m uat                      # UAT environment tests
pytest -m prod                     # Prod environment tests
pytest -m "dev or uat"             # Dev and UAT tests
```

## Run by File

```bash
pytest tests/unit/test_modules.py              # Module structure tests
pytest tests/unit/test_variables.py            # Variable tests
pytest tests/unit/test_environments.py         # Environment tests
pytest tests/unit/test_syntax.py               # Syntax tests
pytest tests/integration/test_integration.py   # Integration tests
```

## Run Specific Test

```bash
# Run specific test class
pytest tests/unit/test_modules.py::TestVPCModule

# Run specific test method
pytest tests/unit/test_modules.py::TestVPCModule::test_vpc_has_required_variables

# Run tests matching pattern
pytest -k "vpc"                    # All tests with "vpc" in name
pytest -k "not slow"               # All tests except slow
```

## Coverage

```bash
pytest --cov=.                     # Show coverage
pytest --cov=. --cov-report=html   # Generate HTML report
pytest --cov=. --cov-report=term-missing  # Show missing lines
```

## Debugging

```bash
pytest -vv                         # Very verbose
pytest -s                          # Show print statements
pytest --lf                        # Run last failed
pytest --ff                        # Run failed first
pytest --setup-show                # Show fixture setup/teardown
pytest --collect-only              # Show what would run
pytest --fixtures                  # List available fixtures
```

## Common Patterns

```bash
# Run fast tests first, show progress
pytest -v --tb=short -x

# Run with coverage and parallel execution
pytest --cov=. -n auto

# Run specific component with details
pytest tests/unit/test_modules.py::TestVPCModule -vv

# Run and stop on first failure, show output
pytest -x -s -vv

# Generate detailed coverage report
pytest --cov=. --cov-report=html --cov-report=term

# Run all tests except slow ones
pytest -m "not slow" -v
```

## Test Organization

```
tests/
├── conftest.py                 # Fixtures and utilities
├── unit/
│   ├── test_modules.py         # 25+ tests for module structure
│   ├── test_variables.py       # 20+ tests for variables
│   ├── test_environments.py    # 25+ tests for environments
│   └── test_syntax.py          # 24+ tests for syntax
└── integration/
    └── test_integration.py     # 20+ tests for cross-module
```

## What Each Test File Covers

| File | Tests | Purpose |
|------|-------|---------|
| test_modules.py | 25+ | Module existence, files, content |
| test_variables.py | 20+ | Variable types, defaults, docs |
| test_environments.py | 25+ | Environment configs, tfvars |
| test_syntax.py | 24+ | Naming, best practices, quality |
| test_integration.py | 20+ | Module interactions, consistency |

## Available Markers

```
@pytest.mark.unit               # Fast unit tests
@pytest.mark.integration        # Cross-module tests
@pytest.mark.syntax             # Code quality tests
@pytest.mark.module             # Module-specific
@pytest.mark.environment        # Environment-specific
@pytest.mark.dev                # Dev environment
@pytest.mark.uat                # UAT environment
@pytest.mark.prod               # Prod environment
@pytest.mark.vpc                # VPC module
@pytest.mark.eks_cluster        # EKS cluster module
@pytest.mark.eks_node_group     # Node group module
@pytest.mark.security_groups    # Security groups module
@pytest.mark.kms                # KMS module
```

## Test Fixtures Available

```python
# In any test, you can use:
terraform_root              # Path to terraform directory
modules_dir                 # Path to modules directory
environments_dir            # Path to environments directory
shared_dir                  # Path to shared directory
module_paths                # Dict of module paths
environment_paths           # Dict of environment paths
terraform_parser            # HCL parser utility
hcl_validator              # HCL validator utility
file_validator             # File validator utility
required_module_files      # List of required files per module
required_environment_files # List of required files per env
sample_tfvars              # Sample tfvars content
```

## Quick Test Commands

```bash
# Test everything
pytest

# Test only fast unit tests
pytest -m unit

# Test VPC module specifically
pytest tests/unit/test_modules.py::TestVPCModule

# Test prod environment configs
pytest -m prod

# Test with coverage
pytest --cov

# Test in parallel (4 workers)
pytest -n 4

# Test with HTML report
pytest --cov --cov-report=html
open htmlcov/index.html
```

## Environment

- **Location**: `/home/cam/c99/terraform/`
- **Test Location**: `/home/cam/c99/terraform/tests/`
- **Config Files**: `pytest.ini`, `requirements-test.txt`
- **Dependencies**: pytest, hcl2, pytest-cov, pytest-xdist

## Typical Output

```
tests/unit/test_modules.py::TestModuleStructure::test_all_modules_exist PASSED
tests/unit/test_modules.py::TestVPCModule::test_vpc_has_required_variables PASSED
tests/unit/test_variables.py::TestVariableTypes::test_all_variables_have_types PASSED
tests/unit/test_environments.py::TestEnvironmentStructure::test_all_environments_exist PASSED
tests/unit/test_syntax.py::TestTerraformSyntax::test_module_terraform_files_valid_hcl PASSED

===== 75 passed in 3.45s =====
```

## More Information

See `tests/README.md` for complete documentation including:
- How to write new tests
- CI/CD integration
- Troubleshooting
- Performance tips
- Detailed test descriptions

---

**Quick links:**
- [Complete Test Guide](tests/README.md)
- [Test Suite Summary](TEST_SUITE_SUMMARY.md)
- [Terraform Code](modules/) and [Environments](environments/)
