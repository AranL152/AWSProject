# Running the Project & Interview Prep

## How to Run the Code

### Step 1: Quick Test (5 minutes)
Verify everything works:
```bash
cd ai-prediction-logger
python quick_test.py
```

**Expected output:**
```
Test 1: Inserting a prediction...
✓ Inserted prediction: abc123...
Test 2: Reading the prediction...
✓ Successfully retrieved:
  Prediction: positive
  Confidence: 0.85
Test 3: Deleting the prediction...
✓ Deleted successfully
✅ All tests passed!
```

### Step 2: Full Demonstration (10 minutes)
Run the complete demo:
```bash
python prediction_logger.py
```

This will execute all CRUD operations and display results.

---

## Understanding the Code

### Key Boto3 Concepts

**1. Resource vs Client:**
```python
# Resource (higher-level, Pythonic)
dynamodb = boto3.resource('dynamodb')
table = dynamodb.Table('ModelPredictions')
table.put_item(Item={...})

# Client (low-level, more control)
client = boto3.client('dynamodb')
client.put_item(TableName='ModelPredictions', Item={...})
```
**We use Resource** - easier to work with, less verbose.

**2. Primary Key Structure:**
```python
Key={
    'model_name': 'fraud-detector-v2',    # Partition key (HASH)
    'prediction_id': 'uuid-string'        # Sort key (RANGE)
}
```

**3. Decimal Type for Numbers:**
```python
from decimal import Decimal

# DynamoDB requires Decimal for precision
confidence = Decimal('0.85')  # ✓ Correct
# confidence = 0.85            # ✗ Will cause error
```

**4. Query vs Scan:**
- **Query:** Efficient, uses partition key
  ```python
  table.query(KeyConditionExpression=Key('model_name').eq('fraud-detector-v2'))
  ```
- **Scan:** Reads entire table, expensive
  ```python
  table.scan(FilterExpression=Attr('confidence_score').lt(0.7))
  ```

---

## Interview Talking Points

### 1. Project Overview
*"I built a prediction logging system using DynamoDB and Boto3 in Python. The system logs ML model predictions with features like input data, confidence scores, and timestamps, then allows querying and monitoring of predictions over time."*

### 2. Why DynamoDB?
*"I chose DynamoDB because:*
- *Serverless and managed - no infrastructure to maintain*
- *Scales automatically with usage*
- *Fast, consistent performance for reads/writes*
- *Perfect for time-series data like prediction logs*
- *Cost-effective with pay-per-request pricing"*

### 3. Table Design Decisions
*"I used a composite primary key:*
- *Partition key: `model_name` - distributes data evenly across partitions*
- *Sort key: `prediction_id` - enables efficient querying of all predictions per model*
- *This design supports the access pattern: 'Get all predictions for model X' efficiently"*

### 4. Key Operations Implemented

**CREATE:**
```python
table.put_item(Item={...})          # Single item
table.batch_writer()                # Multiple items efficiently
```

**READ:**
```python
table.get_item(Key={...})           # Single item by key
table.query(KeyConditionExpression=...) # Multiple items by partition key
```

**UPDATE:**
```python
table.update_item(
    Key={...},
    UpdateExpression='SET field = :value',
    ExpressionAttributeValues={':value': new_value}
)
```

**DELETE:**
```python
table.delete_item(Key={...})
```

### 5. Real-World Use Cases at Intact
*"This pattern is directly applicable to:*
- *Claims processing: Log claim assessments and track accuracy*
- *Fraud detection: Store fraud predictions and validate against outcomes*
- *Risk scoring: Monitor model predictions vs actual claim results*
- *A/B testing: Compare multiple model versions*
- *Model monitoring: Identify drift by analyzing prediction confidence over time"*

### 6. Production Considerations
*"For production, I'd add:*
- *Error handling and retries (exponential backoff)*
- *CloudWatch metrics for monitoring*
- *DynamoDB Streams for triggering downstream processes*
- *Global Secondary Indexes for additional query patterns*
- *Time-to-Live (TTL) for automatic cleanup of old predictions*
- *IAM roles with least-privilege access*
- *Encryption at rest and in transit"*

### 7. Cost Optimization
*"To optimize costs:*
- *Use batch operations to reduce request count*
- *Implement pagination for large queries*
- *Set up DynamoDB auto-scaling*
- *Use on-demand pricing for unpredictable workloads*
- *Archive old data to S3 for long-term storage"*

---

## Common Interview Questions & Answers

**Q: Why use DynamoDB over a relational database?**
*"DynamoDB excels for:*
- *High-throughput write operations (logging predictions)*
- *Horizontal scaling without downtime*
- *Predictable single-digit millisecond latency*
- *No schema migrations needed*
- *For structured analytics, I'd use RDS/Athena on exported data"*

**Q: How would you handle querying by timestamp?**
*"I'd create a Global Secondary Index (GSI) with:*
- *Partition key: model_name*
- *Sort key: timestamp*
- *This enables efficient time-range queries while maintaining the original access pattern"*

**Q: What about data consistency?**
*"DynamoDB offers:*
- *Eventually consistent reads (default, faster, cheaper)*
- *Strongly consistent reads (when you need immediate consistency)*
- *For ML predictions, eventual consistency is usually fine as predictions aren't mission-critical within milliseconds"*

**Q: How do you handle errors?**
```python
from botocore.exceptions import ClientError

try:
    table.put_item(Item=item)
except ClientError as e:
    if e.response['Error']['Code'] == 'ConditionalCheckFailedException':
        print("Item already exists")
    elif e.response['Error']['Code'] == 'ProvisionedThroughputExceededException':
        print("Too many requests, implement exponential backoff")
    else:
        print(f"Unexpected error: {e}")
```

**Q: How would you integrate this with a model deployment pipeline?**
*"I'd:*
- *Use Lambda to trigger logging when model is invoked*
- *SageMaker endpoint calls Lambda → logs prediction to DynamoDB*
- *Set up DynamoDB Streams → trigger Lambda for real-time monitoring*
- *Use EventBridge for scheduled model retraining based on performance"*

---

## Next Steps for Learning

1. **Add S3 Integration:**
   - Store large input data in S3
   - Store S3 object key reference in DynamoDB

2. **Add Lambda Function:**
   - Create a Lambda that processes new predictions
   - Trigger from DynamoDB Streams

3. **Create API Gateway:**
   - Expose predictions via REST API
   - Connect to Lambda for serverless backend

4. **Add CloudWatch Monitoring:**
   - Track prediction volumes
   - Alert on low confidence predictions

5. **Implement SageMaker:**
   - Deploy actual ML model
   - Integrate with this logging system

---

## Cleanup (Important!)

To avoid AWS charges after practice:

```bash
# Delete the DynamoDB table
aws dynamodb delete-table --table-name ModelPredictions

# Verify deletion
aws dynamodb list-tables
```

Or via console:
1. Go to https://console.aws.amazon.com/dynamodb/
2. Select `ModelPredictions` table
3. Click "Delete" → Confirm

**Note:** First 25 GB and 200M requests/month are free, so normal practice won't cost anything.

---

## Quick Reference Card

```python
# Initialize
import boto3
dynamodb = boto3.resource('dynamodb', region_name='us-east-1')
table = dynamodb.Table('TableName')

# Create
table.put_item(Item={'key': 'value', ...})

# Read
response = table.get_item(Key={'partition_key': 'value'})
item = response['Item']

# Update
table.update_item(
    Key={'pk': 'value'},
    UpdateExpression='SET field = :val',
    ExpressionAttributeValues={':val': new_value}
)

# Delete
table.delete_item(Key={'pk': 'value'})

# Query (efficient)
from boto3.dynamodb.conditions import Key
response = table.query(KeyConditionExpression=Key('pk').eq('value'))

# Scan (expensive)
from boto3.dynamodb.conditions import Attr
response = table.scan(FilterExpression=Attr('field').lt(value))
```
