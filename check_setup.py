"""
Setup Verification Script
Run this to ensure everything is configured correctly before starting the project
"""

import sys
import subprocess

def check_python():
    """Check Python version"""
    print("1. Checking Python installation...")
    version = sys.version_info
    if version.major >= 3 and version.minor >= 9:
        print(f"   ✓ Python {version.major}.{version.minor}.{version.micro} installed")
        return True
    else:
        print(f"   ✗ Python {version.major}.{version.minor} found. Need 3.9+")
        return False

def check_aws_cli():
    """Check AWS CLI installation"""
    print("\n2. Checking AWS CLI installation...")
    try:
        result = subprocess.run(['aws', '--version'], capture_output=True, text=True)
        if result.returncode == 0:
            version = result.stdout.strip() or result.stderr.strip()
            print(f"   ✓ AWS CLI installed: {version.split()[0]}")
            return True
        else:
            print("   ✗ AWS CLI not found")
            return False
    except FileNotFoundError:
        print("   ✗ AWS CLI not installed")
        print("   Install from: https://aws.amazon.com/cli/")
        return False

def check_boto3():
    """Check boto3 installation"""
    print("\n3. Checking boto3 installation...")
    try:
        import boto3
        print(f"   ✓ boto3 {boto3.__version__} installed")
        return True
    except ImportError:
        print("   ✗ boto3 not installed")
        print("   Run: pip install boto3")
        return False

def check_aws_credentials():
    """Check AWS credentials configuration"""
    print("\n4. Checking AWS credentials...")
    try:
        import boto3
        sts = boto3.client('sts')
        identity = sts.get_caller_identity()
        print("   ✓ AWS credentials configured")
        print(f"   Account ID: {identity['Account']}")
        print(f"   User ARN: {identity['Arn']}")
        return True
    except Exception as e:
        print("   ✗ AWS credentials not configured")
        print(f"   Error: {str(e)}")
        print("   Run: aws configure")
        return False

def check_dynamodb_access():
    """Check DynamoDB access"""
    print("\n5. Checking DynamoDB access...")
    try:
        import boto3
        dynamodb = boto3.resource('dynamodb', region_name='us-east-2')
        tables = list(dynamodb.tables.all())
        print(f"   ✓ Can access DynamoDB")
        print(f"   Tables found: {len(tables)}")
        if len(tables) > 0:
            print(f"   Existing tables: {', '.join([t.name for t in tables[:5]])}")
        return True
    except Exception as e:
        print("   ✗ Cannot access DynamoDB")
        print(f"   Error: {str(e)}")
        return False

def check_table_exists():
    """Check if ModelPredictions table exists"""
    print("\n6. Checking ModelPredictions table...")
    try:
        import boto3
        dynamodb = boto3.resource('dynamodb', region_name='us-east-2')
        table = dynamodb.Table('ModelPredictions')
        table.load()
        print(f"   ✓ ModelPredictions table exists")
        print(f"   Status: {table.table_status}")
        print(f"   Item count: {table.item_count}")
        print(f"   Keys: {table.key_schema}")
        return True
    except Exception as e:
        print("   ⚠ ModelPredictions table not found")
        print("   This is OK if you haven't created it yet")
        print("   Follow SETUP_GUIDE.md to create it")
        return None  # None means optional, not a failure

def main():
    """Run all checks"""
    print("=" * 60)
    print("AWS DYNAMODB PROJECT - SETUP VERIFICATION")
    print("=" * 60)
    
    checks = [
        check_python(),
        check_aws_cli(),
        check_boto3(),
        check_aws_credentials(),
        check_dynamodb_access(),
        check_table_exists()
    ]
    
    # Remove None values (optional checks)
    required_checks = [c for c in checks if c is not None]
    
    print("\n" + "=" * 60)
    print("SUMMARY")
    print("=" * 60)
    
    passed = sum(1 for c in required_checks if c)
    total = len(required_checks)
    
    if passed == total:
        print(f"✅ All checks passed! ({passed}/{total})")
        print("\nYou're ready to start the project!")
        print("Next step: Run 'python quick_test.py'")
    else:
        print(f"⚠ {passed}/{total} checks passed")
        print("\nFix the issues above before proceeding.")
        print("Refer to SETUP_GUIDE.md for detailed instructions.")
    
    print("=" * 60)

if __name__ == "__main__":
    main()
