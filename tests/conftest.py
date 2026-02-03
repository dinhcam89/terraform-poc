"""
Pytest configuration and fixtures for Terraform testing.
Provides utilities for testing Terraform modules and configurations.
"""

import os
import sys
import json
import subprocess
from pathlib import Path
from typing import Dict, List, Any
import pytest
import hcl2


# Add project root to path
PROJECT_ROOT = Path(__file__).parent.parent
sys.path.insert(0, str(PROJECT_ROOT))


@pytest.fixture(scope="session")
def terraform_root():
    """Get the root terraform directory."""
    return PROJECT_ROOT


@pytest.fixture(scope="session")
def modules_dir(terraform_root):
    """Get the modules directory path."""
    return terraform_root / "modules"


@pytest.fixture(scope="session")
def environments_dir(terraform_root):
    """Get the environments directory path."""
    return terraform_root / "environments"


@pytest.fixture(scope="session")
def shared_dir(terraform_root):
    """Get the shared directory path."""
    return terraform_root / "shared"


@pytest.fixture
def module_paths(modules_dir) -> Dict[str, Path]:
    """Get paths to all modules."""
    return {
        "vpc": modules_dir / "vpc",
        "eks_cluster": modules_dir / "eks_cluster",
        "eks_node_group": modules_dir / "eks_node_group",
        "security_groups": modules_dir / "security_groups",
        "kms": modules_dir / "kms",
    }


@pytest.fixture
def environment_paths(environments_dir) -> Dict[str, Path]:
    """Get paths to all environments."""
    return {
        "dev": environments_dir / "dev",
        "uat": environments_dir / "uat",
        "prod": environments_dir / "prod",
    }


@pytest.fixture
def required_module_files() -> List[str]:
    """Get list of required files in each module."""
    return ["main.tf", "variables.tf", "outputs.tf"]


@pytest.fixture
def required_environment_files() -> List[str]:
    """Get list of required files in each environment."""
    return ["main.tf", "variables.tf", "outputs.tf", "terraform.tfvars"]


@pytest.fixture
def required_shared_files() -> List[str]:
    """Get list of required files in shared."""
    return ["variables.tf", "locals.tf"]


class TerraformParser:
    """Parse and analyze Terraform files."""

    @staticmethod
    def parse_hcl_file(filepath: Path) -> Dict[str, Any]:
        """Parse an HCL file and return its content."""
        try:
            with open(filepath, "r") as f:
                return hcl2.load(f)
        except Exception as e:
            pytest.fail(f"Failed to parse {filepath}: {str(e)}")

    @staticmethod
    def parse_variables(tf_dir: Path) -> Dict[str, Dict[str, Any]]:
        """Extract all variables from a directory."""
        variables = {}
        variables_file = tf_dir / "variables.tf"
        
        if not variables_file.exists():
            return variables
        
        try:
            with open(variables_file, "r") as f:
                content = hcl2.load(f)
                if "variable" in content:
                    variables = content["variable"]
        except Exception as e:
            pytest.fail(f"Failed to parse variables from {tf_dir}: {str(e)}")
        
        return variables

    @staticmethod
    def parse_outputs(tf_dir: Path) -> Dict[str, Dict[str, Any]]:
        """Extract all outputs from a directory."""
        outputs = {}
        outputs_file = tf_dir / "outputs.tf"
        
        if not outputs_file.exists():
            return outputs
        
        try:
            with open(outputs_file, "r") as f:
                content = hcl2.load(f)
                if "output" in content:
                    outputs = content["output"]
        except Exception as e:
            pytest.fail(f"Failed to parse outputs from {tf_dir}: {str(e)}")
        
        return outputs

    @staticmethod
    def validate_syntax(tf_dir: Path) -> bool:
        """Validate Terraform syntax using terraform validate."""
        try:
            result = subprocess.run(
                ["terraform", "validate"],
                cwd=str(tf_dir),
                capture_output=True,
                text=True,
                timeout=30
            )
            return result.returncode == 0
        except subprocess.TimeoutExpired:
            pytest.fail(f"Terraform validate timed out for {tf_dir}")
        except FileNotFoundError:
            pytest.skip("Terraform not found in PATH")

    @staticmethod
    def format_check(tf_dir: Path) -> bool:
        """Check if Terraform files are properly formatted."""
        try:
            result = subprocess.run(
                ["terraform", "fmt", "-check", "-recursive", str(tf_dir)],
                capture_output=True,
                text=True,
                timeout=30
            )
            return result.returncode == 0
        except subprocess.TimeoutExpired:
            pytest.fail(f"Terraform format check timed out for {tf_dir}")
        except FileNotFoundError:
            pytest.skip("Terraform not found in PATH")


@pytest.fixture
def terraform_parser():
    """Provide Terraform parser utility."""
    return TerraformParser()


class HCLValidator:
    """Validate HCL structure and content."""

    @staticmethod
    def has_required_blocks(data: Dict, required_blocks: List[str]) -> bool:
        """Check if data contains required blocks."""
        return all(block in data for block in required_blocks)

    @staticmethod
    def has_variable(variables: Dict, var_name: str) -> bool:
        """Check if variable exists."""
        return var_name in variables

    @staticmethod
    def get_variable_type(variables: Dict, var_name: str) -> str:
        """Get the type of a variable."""
        if var_name in variables:
            var_def = variables[var_name]
            if isinstance(var_def, dict) and "type" in var_def:
                return var_def["type"]
        return None

    @staticmethod
    def get_variable_default(variables: Dict, var_name: str) -> Any:
        """Get the default value of a variable."""
        if var_name in variables:
            var_def = variables[var_name]
            if isinstance(var_def, dict) and "default" in var_def:
                return var_def["default"]
        return None

    @staticmethod
    def variable_has_description(variables: Dict, var_name: str) -> bool:
        """Check if variable has a description."""
        if var_name in variables:
            var_def = variables[var_name]
            if isinstance(var_def, dict):
                return "description" in var_def
        return False

    @staticmethod
    def output_has_description(outputs: Dict, output_name: str) -> bool:
        """Check if output has a description."""
        if output_name in outputs:
            output_def = outputs[output_name]
            if isinstance(output_def, dict):
                return "description" in output_def
        return False


@pytest.fixture
def hcl_validator():
    """Provide HCL validator utility."""
    return HCLValidator()


class FileValidator:
    """Validate file structure."""

    @staticmethod
    def file_exists(filepath: Path) -> bool:
        """Check if a file exists."""
        return filepath.exists() and filepath.is_file()

    @staticmethod
    def directory_exists(dirpath: Path) -> bool:
        """Check if a directory exists."""
        return dirpath.exists() and dirpath.is_dir()

    @staticmethod
    def get_files_in_directory(dirpath: Path, extension: str = "*.tf") -> List[Path]:
        """Get all files with specific extension in directory."""
        if not dirpath.exists():
            return []
        return list(dirpath.glob(extension))

    @staticmethod
    def read_file(filepath: Path) -> str:
        """Read file content."""
        if not filepath.exists():
            return ""
        with open(filepath, "r") as f:
            return f.read()

    @staticmethod
    def file_contains(filepath: Path, search_string: str) -> bool:
        """Check if file contains a string."""
        content = FileValidator.read_file(filepath)
        return search_string in content


@pytest.fixture
def file_validator():
    """Provide file validator utility."""
    return FileValidator()


@pytest.fixture
def sample_tfvars():
    """Provide sample terraform.tfvars values for testing."""
    return {
        "aws_region": "us-west-2",
        "environment": "dev",
        "project_name": "testproject",
        "vpc_cidr": "10.0.0.0/16",
        "private_subnets": ["10.0.1.0/24", "10.0.2.0/24", "10.0.3.0/24"],
        "public_subnets": ["10.0.101.0/24", "10.0.102.0/24", "10.0.103.0/24"],
        "kubernetes_version": "1.33",
        "node_group_min_size": 2,
        "node_group_max_size": 5,
        "node_group_desired_size": 2,
        "node_instance_types": ["t3.medium"],
    }


# Pytest markers
def pytest_configure(config):
    """Register custom markers."""
    config.addinivalue_line(
        "markers", "unit: mark test as a unit test"
    )
    config.addinivalue_line(
        "markers", "integration: mark test as an integration test"
    )
    config.addinivalue_line(
        "markers", "syntax: mark test as a syntax validation test"
    )
    config.addinivalue_line(
        "markers", "module: mark test as a module test"
    )
    config.addinivalue_line(
        "markers", "environment: mark test as an environment test"
    )
