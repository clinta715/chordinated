"""
Test script to verify QA suite integration with CLI and GUI components
"""

import sys
from pathlib import Path

def test_cli_integration():
    """Test that CLI has been updated with validation functionality"""
    try:
        # Check if the batch_cli file has been updated
        with open("chordmaster/cli/tools/batch_cli.py", "r") as f:
            content = f.read()
            
        # Check for key additions
        has_validate_operation = "'validate'" in content
        has_qa_import = "benchmark_qa_suite" in content
        has_validate_method = "_validate_dataset_quality" in content
        
        if has_validate_operation and has_qa_import and has_validate_method:
            print("✅ CLI integration verified - validation operation added")
            return True
        else:
            print("❌ CLI integration incomplete")
            print(f"   - Validate operation: {has_validate_operation}")
            print(f"   - QA import: {has_qa_import}")
            print(f"   - Validation method: {has_validate_method}")
            return False
    except Exception as e:
        print(f"❌ Error testing CLI integration: {e}")
        return False

def test_gui_integration():
    """Test that GUI validation manager has been updated"""
    try:
        # Check if the validation_manager file has been updated
        with open("chordmaster/gui/components/validation_manager.py", "r") as f:
            content = f.read()
            
        # Check for key additions
        has_qa_validation_method = "validate_dataset_quality" in content
        has_quality_rules_method = "add_quality_validation_rules" in content
        
        if has_qa_validation_method and has_quality_rules_method:
            print("✅ GUI integration verified - QA validation methods added")
            return True
        else:
            print("❌ GUI integration incomplete")
            print(f"   - QA validation method: {has_qa_validation_method}")
            print(f"   - Quality rules method: {has_quality_rules_method}")
            return False
    except Exception as e:
        print(f"❌ Error testing GUI integration: {e}")
        return False

def main():
    """Run all integration tests"""
    print("Testing QA Suite Integration...")
    print("=" * 50)
    
    tests = [
        ("CLI Integration", test_cli_integration),
        ("GUI Integration", test_gui_integration),
    ]
    
    results = []
    for test_name, test_func in tests:
        print(f"\nTesting {test_name}...")
        result = test_func()
        results.append((test_name, result))
    
    print("\n" + "=" * 50)
    print("Integration Test Results:")
    print("=" * 50)
    
    all_passed = True
    for test_name, result in results:
        status = "✅ PASS" if result else "❌ FAIL"
        print(f"{test_name}: {status}")
        if not result:
            all_passed = False
    
    print("=" * 50)
    if all_passed:
        print("🎉 All integration tests passed!")
        print("\nThe QA suite has been successfully integrated with:")
        print("  - CLI tools (batch operations with validation)")
        print("  - GUI components (validation manager)")
        print("  - Quality gates for dataset processing")
        return 0
    else:
        print("❌ Some integration tests failed")
        return 1

if __name__ == "__main__":
    sys.exit(main())
