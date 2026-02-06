#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
Environment Check Script
Check current environment and prompt for missing dependencies
"""

import sys
import subprocess
from typing import List, Tuple


def run_command(cmd: List[str], capture_output: bool = True) -> Tuple[bool, str]:
    """Run command and return result"""
    try:
        result = subprocess.run(
            cmd,
            capture_output=capture_output,
            text=True,
            timeout=60
        )
        return (result.returncode == 0, result.stdout + result.stderr)
    except subprocess.TimeoutExpired:
        return (False, "Command timed out")
    except Exception as e:
        return (False, str(e))


def check_python_version():
    """Check Python version"""
    print("\n" + "="*60)
    print("1. Checking Python Version")
    print("="*60)
    
    version = sys.version_info
    print(f"Current Python version: {version.major}.{version.minor}.{version.micro}")
    
    if version.major == 3 and version.minor >= 9:
        print("[OK] Python version meets requirements (>= 3.9)")
        return True
    else:
        print("[FAIL] Python version does not meet requirements (>= 3.9)")
        return False


def check_package(package_name: str, import_name: str = None) -> bool:
    """Check if Python package is installed"""
    import_name = import_name or package_name
    
    try:
        __import__(import_name)
        print(f"[OK] {package_name} installed")
        return True
    except ImportError:
        print(f"[MISSING] {package_name} not installed")
        return False


def check_packages():
    """Check all dependency packages"""
    print("\n" + "="*60)
    print("2. Checking Dependency Packages")
    print("="*60)
    
    # Core dependencies
    core_packages = [
        ("numpy", "numpy"),
        ("pandas", "pandas"),
        ("scipy", "scipy"),
        ("tqdm", "tqdm"),
        ("matplotlib", "matplotlib"),
        ("pytest", "pytest"),
    ]
    
    # Optional but recommended
    optional_packages = [
        ("langchain", "langchain"),
        ("sentence-transformers", "sentence_transformers"),
        ("beir", "beir"),
        ("rank-bm25", "rank_bm25"),
        ("nltk", "nltk"),
        ("spacy", "spacy"),
        ("hydra-core", "hydra_core"),
        ("omegaconf", "omegaconf"),
        ("plotly", "plotly"),
        ("jupyter", "jupyter"),
    ]
    
    print("\nCore dependencies:")
    core_installed = sum(1 for pkg, imp in core_packages if check_package(pkg, imp))
    print(f"\nCore dependency progress: {core_installed}/{len(core_packages)}")
    
    print("\nOptional dependencies:")
    optional_installed = sum(1 for pkg, imp in optional_packages if check_package(pkg, imp))
    print(f"\nOptional dependency progress: {optional_installed}/{len(optional_packages)}")
    
    return core_installed == len(core_packages), optional_installed == len(optional_packages)


def check_conda():
    """Check if conda is available"""
    print("\n" + "="*60)
    print("3. Checking Conda")
    print("="*60)
    
    success, output = run_command(["conda", "--version"])
    
    if success:
        print(f"[OK] Conda installed\n{output.strip()}")
        return True
    else:
        print("[MISSING] Conda not installed")
        print("\nInstall Conda:")
        print("  Visit: https://docs.conda.io/en/latest/miniconda.html")
        print("  Download: Miniconda3 Windows 64-bit")
        return False


def check_venv():
    """Check if venv module is available"""
    print("\n" + "="*60)
    print("4. Checking venv")
    print("="*60)
    
    try:
        import venv
        print("[OK] venv module available")
        return True
    except ImportError:
        print("[MISSING] venv module not available")
        return False


def check_disk_space(min_gb: int = 10):
    """Check disk space"""
    print("\n" + "="*60)
    print("5. Checking Disk Space")
    print("="*60)
    
    try:
        import shutil
        total, used, free = shutil.disk_usage(".")
        free_gb = free // (1024**3)
        print(f"Available disk space: {free_gb:.1f} GB")
        
        if free_gb >= min_gb:
            print(f"[OK] Disk space sufficient (requires >= {min_gb} GB)")
            return True
        else:
            print(f"[FAIL] Disk space insufficient (requires >= {min_gb} GB)")
            return False
    except Exception as e:
        print(f"[FAIL] Cannot check disk space: {e}")
        return False


def print_installation_guide():
    """Print installation guide"""
    print("\n" + "="*60)
    print("Installation Guide")
    print("="*60)
    
    print("\nOption 1: Using Conda (Recommended)")
    print("-"*60)
    print("# Create full environment")
    print("conda env create -f environment.yml")
    print("\n# Create minimal environment (core features only)")
    print("conda env create -f environment-minimal.yml")
    print("\n# Activate environment")
    print("conda activate chunking-validator")
    
    print("\n\nOption 2: Using venv")
    print("-"*60)
    print("# Create virtual environment")
    print("python -m venv venv")
    print("\n# Activate environment (Windows)")
    print("venv\\Scripts\\activate")
    print("\n# Activate environment (Linux/macOS)")
    print("source venv/bin/activate")
    print("\n# Upgrade pip")
    print("python -m pip install --upgrade pip")
    print("\n# Install dependencies")
    print("pip install -r requirements.txt")
    
    print("\n\nOption 3: Quick Test (minimal dependencies)")
    print("-"*60)
    print("# Install only core dependencies")
    print("pip install numpy tqdm")
    
    print("\n\nDetailed documentation: ENVIRONMENT_GUIDE.md")
    print("="*60)


def print_quick_test():
    """Print quick test commands"""
    print("\n" + "="*60)
    print("Quick Test")
    print("="*60)
    
    print("\n# Check Python version")
    print("python --version")
    
    print("\n# Run unit tests")
    print("python tests/test_chunkers.py")
    
    print("\n# Run prototype demo")
    print("python experiments/prototype_demo.py")
    
    print("\n# View help")
    print("python -m src.chunkers --help")
    print("="*60)


def main():
    """Main function"""
    print("\n" + "="*60)
    print("Text Chunking Validator - Environment Check")
    print("="*60)
    
    # Check Python version
    python_ok = check_python_version()
    if not python_ok:
        print("\nPlease upgrade Python to 3.9 or higher")
        sys.exit(1)
    
    # Check dependency packages
    core_ok, optional_ok = check_packages()
    
    # Check environment management tools
    conda_ok = check_conda()
    venv_ok = check_venv()
    
    # Check disk space
    disk_ok = check_disk_space()
    
    # Print summary
    print("\n" + "="*60)
    print("Check Summary")
    print("="*60)
    
    print(f"Python version: {'[OK]' if python_ok else '[FAIL]'}")
    print(f"Core dependencies: {'[OK] All installed' if core_ok else '[FAIL] Missing dependencies'}")
    print(f"Optional dependencies: {'[OK] All installed' if optional_ok else '[PARTIAL] Partially installed'}")
    print(f"Conda: {'[OK] Available' if conda_ok else '[MISSING] Not installed'}")
    print(f"venv: {'[OK] Available' if venv_ok else '[FAIL] Not available'}")
    print(f"Disk space: {'[OK] Sufficient' if disk_ok else '[FAIL] Insufficient'}")
    
    # Print installation guide
    print_installation_guide()
    
    # Print quick test
    print_quick_test()
    
    # Exit code
    if core_ok and disk_ok:
        print("\n[OK] Environment is ready, you can run the prototype!")
        sys.exit(0)
    else:
        print("\n[WARNING] Environment needs configuration, please install dependencies as per guide above")
        sys.exit(1)


if __name__ == "__main__":
    main()
