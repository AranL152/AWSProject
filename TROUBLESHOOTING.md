# Troubleshooting Guide

## Common Errors and Solutions

### 1. "Unable to locate credentials"
```
botocore.exceptions.NoCredentialsError: Unable to locate credentials
```

**Solution:**
```bash
# Re-run AWS configure
aws configure

# Verify credentials file exists
# Windows: C:\Users\YourName\.aws\credentials
# Mac/Linux: ~/.aws/credentials

# Test credentials
aws sts get-caller-identity
```

---

### 2. "ResourceNotFoundException: Requested resource not found"
```
botocore.exceptions.ClientError: ... ResourceNotFoundException
```

**Solution:**
Table doesn't exist. Create it:
```bash
aws dynamodb create-table \
    --table-name ModelPredictions \
    --attribute-definitions \
        AttributeName=model_name,AttributeType=S \
        AttributeName=prediction_id,AttributeType=S \
    --key-schema \
        AttributeName=model_name,KeyType=HASH \
        AttributeName=prediction_id,KeyType=RANGE \
    --billing-mode PAY_PER_REQUEST \
    --region us-east-1
```

---

### 3. "Float types are not supported. Use Decimal types instead."
```
TypeError: Float types are not supported. Use Decimal types instead.
```

**Solution:**
```python
from decimal import Decimal

# ✗ Wrong
item = {'score': 0.85}

# ✓ Correct
item = {'score': Decimal('0.85')}
```

---

### 4. "An error occurred (ValidationException) when calling the PutItem operation"

**Cause:** Missing partition or sort key in item

**Solution:**
```python
# Both keys must be present
item = {
    'model_name': 'fraud-detector',      # Required (partition key)
    'prediction_id': str(uuid.uuid4()),  # Required (sort key)
    'other_field': 'value'
}
```

---

### 5. "AccessDeniedException: User is not authorized"

**Cause:** IAM permissions not set

**Solution:**
1. Go to AWS Console → IAM → Users → Your user
2. Add policy: `AmazonDynamoDBFullAccess`
3. Or create custom policy with specific permissions

---

### 6. ModuleNotFoundError: No module named 'boto3'

**Solution:**
```bash
pip install boto3

# If using virtual environment
python -m pip install boto3

# Verify
python -c "import boto3; print(boto3.__version__)"
```

---

### 7. "An error occurred (ThrottlingException)"

**Cause:** Too many requests too quickly

**Solution:**
```python
import time
from botocore.exceptions import ClientError

def put_item_with_retry(table, item, max_retries=3):
    for attempt in range(max_retries):
        try:
            table.put_item(Item=item)
            return True
        except ClientError as e:
            if e.response['Error']['Code'] == 'ProvisionedThroughputExceededException':
                wait_time = (2 ** attempt)  # Exponential backoff
                print(f"Throttled, waiting {wait_time}s...")
                time.sleep(wait_time)
            else:
                raise
    return False
```

---

### 8. Table creates but shows "Creating" status forever

**Solution:**
Wait 30-60 seconds. Check status:
```bash
aws dynamodb describe-table --table-name ModelPredictions --query "Table.TableStatus"
```

Should return: `"ACTIVE"`

---

### 9. "Could not connect to the endpoint URL"

**Cause:** Wrong region or endpoint

**Solution:**
```python
# Make sure region matches where table was created
dynamodb = boto3.resource('dynamodb', region_name='us-east-1')

# Check what region your table is in
aws dynamodb list-tables --region us-east-1
aws dynamodb list-tables --region us-west-2
```

---

### 10. Code runs but no data appears

**Solution:**
```python
# Verify item was written
response = table.put_item(
    Item=item,
    ReturnValues='ALL_OLD'  # Returns the old item if it existed
)
print(response)

# Check if item exists
response = table.get_item(Key={'model_name': 'test', 'prediction_id': 'test-id'})
print('Item' in response)  # Should be True
```

---

## Verification Checklist

Before running code:
- [ ] AWS CLI installed: `aws --version`
- [ ] Credentials configured: `aws sts get-caller-identity`
- [ ] boto3 installed: `python -c "import boto3"`
- [ ] Table exists: `aws dynamodb list-tables`
- [ ] Table is ACTIVE: `aws dynamodb describe-table --table-name ModelPredictions`
- [ ] Correct region in code matches table region

---

## Testing Your Setup

Run this diagnostic script:

```python
import boto3
import sys

print("Checking AWS Setup...")
print("-" * 50)

# 1. Check boto3
try:
    import boto3
    print("✓ boto3 installed:", boto3.__version__)
except ImportError:
    print("✗ boto3 not installed")
    sys.exit(1)

# 2. Check credentials
try:
    sts = boto3.client('sts')
    identity = sts.get_caller_identity()
    print("✓ AWS credentials configured")
    print(f"  Account: {identity['Account']}")
    print(f"  User: {identity['Arn'].split('/')[-1]}")
except Exception as e:
    print("✗ AWS credentials not working:", str(e))
    sys.exit(1)

# 3. Check DynamoDB access
try:
    dynamodb = boto3.resource('dynamodb', region_name='us-east-1')
    tables = list(dynamodb.tables.all())
    print("✓ DynamoDB access granted")
    print(f"  Tables found: {len(tables)}")
except Exception as e:
    print("✗ Cannot access DynamoDB:", str(e))
    sys.exit(1)

# 4. Check if ModelPredictions table exists
try:
    table = dynamodb.Table('ModelPredictions')
    table.load()  # This will raise exception if table doesn't exist
    print("✓ ModelPredictions table exists")
    print(f"  Status: {table.table_status}")
    print(f"  Items: {table.item_count}")
except Exception as e:
    print("✗ ModelPredictions table not found:", str(e))
    print("\nCreate it with:")
    print("  aws dynamodb create-table --table-name ModelPredictions ...")
    sys.exit(1)

print("-" * 50)
print("✅ All checks passed! You're ready to run the code.")
```

Save as `check_setup.py` and run: `python check_setup.py`

---

## Getting Help

1. **AWS DynamoDB Documentation:**
   https://docs.aws.amazon.com/dynamodb/

2. **Boto3 Documentation:**
   https://boto3.amazonaws.com/v1/documentation/api/latest/index.html

3. **AWS Free Tier:**
   https://aws.amazon.com/free/

4. **Stack Overflow:**
   Tag: `amazon-dynamodb` + `boto3`

---

## Quick Fixes

```bash
# Delete and recreate table
aws dynamodb delete-table --table-name ModelPredictions
# Wait 30 seconds
aws dynamodb create-table --table-name ModelPredictions ...

# Clear AWS credentials and reconfigure
rm -rf ~/.aws  # Mac/Linux
# or delete C:\Users\YourName\.aws  # Windows
aws configure

# Reinstall boto3
pip uninstall boto3
pip install boto3

# Check what region you're using
aws configure get region
```
