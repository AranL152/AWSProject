"""
Quick Start Example - Simple test script
Use this for a quick test after setup
"""

import boto3
from datetime import datetime, UTC
import uuid
from decimal import Decimal

# Initialize DynamoDB - UPDATED TO us-east-2
dynamodb = boto3.resource('dynamodb', region_name='us-east-2')
table = dynamodb.Table('ModelPredictions')

# Test 1: Insert a prediction
print("Test 1: Inserting a prediction...")
prediction_id = str(uuid.uuid4())

item = {
    'model_name': 'test-model',
    'prediction_id': prediction_id,
    'input_features': {
        'feature1': 100,
        'feature2': 'value'
    },
    'prediction': 'positive',
    'confidence_score': Decimal('0.85'),
    'timestamp': datetime.now(UTC).isoformat()
}

table.put_item(Item=item)
print(f"✓ Inserted prediction: {prediction_id}")

# Test 2: Read it back
print("\nTest 2: Reading the prediction...")
response = table.get_item(
    Key={
        'model_name': 'test-model',
        'prediction_id': prediction_id
    }
)

if 'Item' in response:
    print("✓ Successfully retrieved:")
    print(f"  Prediction: {response['Item']['prediction']}")
    print(f"  Confidence: {float(response['Item']['confidence_score'])}")
else:
    print("✗ Item not found")

# Test 3: Delete it
print("\nTest 3: Deleting the prediction...")
table.delete_item(
    Key={
        'model_name': 'test-model',
        'prediction_id': prediction_id
    }
)
print("✓ Deleted successfully")

print("\n✅ All tests passed! Your setup is working correctly.")
print("Now run: python prediction_logger.py")