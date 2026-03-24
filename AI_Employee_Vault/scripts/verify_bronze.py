#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Bronze Tier Verification Script

Verifies that all Bronze Tier requirements are met:
1. Obsidian vault with Dashboard.md and Company_Handbook.md
2. One working Watcher script (File System monitoring)
3. Qwen Code integration (orchestrator)
4. Basic folder structure: /Inbox, /Needs_Action, /Done

Usage:
    python verify_bronze.py /path/to/vault
"""

import sys
from pathlib import Path


def check_file(path: Path, description: str) -> bool:
    """Check if a file exists."""
    exists = path.exists()
    status = "✓" if exists else "✗"
    print(f"  {status} {description}: {path}")
    return exists


def check_directory(path: Path, description: str) -> bool:
    """Check if a directory exists."""
    exists = path.exists() and path.is_dir()
    status = "✓" if exists else "✗"
    print(f"  {status} {description}: {path}")
    return exists


def check_import(module_name: str, class_name: str = None) -> bool:
    """Check if a Python module can be imported."""
    try:
        if class_name:
            exec(f"from {module_name} import {class_name}")
            print(f"  ✓ Python import: {module_name} ({class_name})")
        else:
            __import__(module_name)
            print(f"  ✓ Python import: {module_name}")
        return True
    except ImportError as e:
        print(f"  ✗ Python import: {module_name} - {e}")
        return False


def verify_bronze_tier(vault_path: Path) -> bool:
    """
    Verify all Bronze Tier requirements.
    
    Returns:
        True if all requirements are met
    """
    print("\n" + "=" * 60)
    print("BRONZE TIER VERIFICATION")
    print("=" * 60)
    
    all_passed = True
    
    # 1. Required Files
    print("\n📄 Required Files:")
    all_passed &= check_file(vault_path / "Dashboard.md", "Dashboard")
    all_passed &= check_file(vault_path / "Company_Handbook.md", "Company Handbook")
    all_passed &= check_file(vault_path / "Business_Goals.md", "Business Goals")
    
    # 2. Required Folders
    print("\n📁 Required Folders:")
    all_passed &= check_directory(vault_path / "Inbox", "Inbox")
    all_passed &= check_directory(vault_path / "Needs_Action", "Needs_Action")
    all_passed &= check_directory(vault_path / "Done", "Done")
    all_passed &= check_directory(vault_path / "Drop", "Drop folder")
    
    # 3. Watcher Scripts
    print("\n🔧 Watcher Scripts:")
    scripts_path = vault_path / "scripts"
    all_passed &= check_file(scripts_path / "base_watcher.py", "Base Watcher")
    all_passed &= check_file(scripts_path / "filesystem_watcher.py", "File System Watcher")
    all_passed &= check_file(scripts_path / "orchestrator.py", "Orchestrator")
    all_passed &= check_file(scripts_path / "requirements.txt", "Requirements")
    
    # 4. Python Dependencies
    print("\n📦 Python Dependencies:")
    all_passed &= check_import("watchdog.observers", "Observer")
    
    # 5. Script Imports
    print("\n🔍 Script Imports:")
    import sys
    sys.path.insert(0, str(scripts_path))
    all_passed &= check_import("base_watcher", "BaseWatcher")
    all_passed &= check_import("filesystem_watcher", "FileSystemWatcher")
    all_passed &= check_import("orchestrator", "Orchestrator")
    
    # Summary
    print("\n" + "=" * 60)
    if all_passed:
        print("✅ BRONZE TIER: ALL REQUIREMENTS MET")
        print("\nNext steps:")
        print("1. Run: start-watcher.bat (to start file monitoring)")
        print("2. Drop files into the Drop/ folder")
        print("3. Run: process-tasks.bat (to process with Qwen Code)")
    else:
        print("❌ BRONZE TIER: SOME REQUIREMENTS MISSING")
        print("\nReview the failed checks above and fix them.")
    print("=" * 60 + "\n")
    
    return all_passed


def main():
    if len(sys.argv) < 2:
        # Default to vault in parent directory (scripts is inside vault)
        vault_path = Path(__file__).parent.parent
    else:
        vault_path = Path(sys.argv[1])
    
    if not vault_path.exists():
        print(f"Error: Vault path does not exist: {vault_path}")
        sys.exit(1)
    
    success = verify_bronze_tier(vault_path)
    sys.exit(0 if success else 1)


if __name__ == "__main__":
    main()
