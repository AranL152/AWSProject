"""
AI Model Prediction Logger
Complete implementation with all CRUD operations
FIXED VERSION - All errors resolved
"""

import boto3
from boto3.dynamodb.conditions import Key, Attr
from datetime import datetime, UTC
import uuid
import json
from decimal import Decimal


def convert_floats_to_decimal(obj):
    """Recursively convert all floats in a dict/list to Decimal for DynamoDB"""
    if isinstance(obj, list):
        return [convert_floats_to_decimal(item) for item in obj]
    elif isinstance(obj, dict):
        return {k: convert_floats_to_decimal(v) for k, v in obj.items()}
    elif isinstance(obj, float):
        return Decimal(str(obj))
    else:
        return obj


class PredictionLogger:
    """Handles logging and retrieving ML model predictions in DynamoDB"""
    
    def __init__(self, table_name='ModelPredictions', region='us-east-2'):
        """
        Initialize the DynamoDB client and table resource
        
        Args:
            table_name: Name of the DynamoDB table
            region: AWS region
        """
        # Two ways to interact with DynamoDB:
        # 1. Client - Low-level API (more control)
        # 2. Resource - Higher-level, more Pythonic
        
        self.dynamodb = boto3.resource('dynamodb', region_name=region)
        self.table = self.dynamodb.Table(table_name)
        self.table_name = table_name
        
    def log_prediction(self, model_name, input_features, prediction, confidence_score):
        """
        Insert a new prediction record into DynamoDB
        
        Args:
            model_name: Name of the ML model (partition key)
            input_features: Dictionary of input features
            prediction: The model's prediction output
            confidence_score: Confidence score (0.0 to 1.0)
            
        Returns:
            prediction_id: UUID of the created record
        """
        prediction_id = str(uuid.uuid4())
        timestamp = datetime.now(UTC).isoformat()
        
        # Convert ALL floats to Decimal for DynamoDB (including nested ones in input_features)
        confidence_decimal = Decimal(str(confidence_score))
        input_features_clean = convert_floats_to_decimal(input_features)
        
        item = {
            'model_name': model_name,
            'prediction_id': prediction_id,
            'input_features': input_features_clean,
            'prediction': prediction,
            'confidence_score': confidence_decimal,
            'timestamp': timestamp,
            'actual_outcome': None  # Will be updated later
        }
        
        try:
            response = self.table.put_item(Item=item)
            print(f"✓ Prediction logged successfully!")
            print(f"  Model: {model_name}")
            print(f"  Prediction ID: {prediction_id}")
            print(f"  Timestamp: {timestamp}")
            return prediction_id
        except Exception as e:
            print(f"✗ Error logging prediction: {str(e)}")
            return None
    
    def get_prediction(self, model_name, prediction_id):
        """
        Retrieve a specific prediction by model_name and prediction_id
        
        Args:
            model_name: Model name (partition key)
            prediction_id: Prediction UUID (sort key)
            
        Returns:
            Dictionary with prediction details or None
        """
        try:
            response = self.table.get_item(
                Key={
                    'model_name': model_name,
                    'prediction_id': prediction_id
                }
            )
            
            if 'Item' in response:
                return response['Item']
            else:
                print(f"No prediction found for {model_name}/{prediction_id}")
                return None
                
        except Exception as e:
            print(f"✗ Error retrieving prediction: {str(e)}")
            return None
    
    def query_by_model(self, model_name, limit=10):
        """
        Query all predictions for a specific model
        
        Args:
            model_name: Model name to query
            limit: Maximum number of results
            
        Returns:
            List of prediction items
        """
        try:
            response = self.table.query(
                KeyConditionExpression=Key('model_name').eq(model_name),
                Limit=limit,
                ScanIndexForward=False  # Sort by sort key descending (newest first)
            )
            
            items = response['Items']
            print(f"✓ Found {len(items)} predictions for model '{model_name}'")
            return items
            
        except Exception as e:
            print(f"✗ Error querying predictions: {str(e)}")
            return []
    
    def update_actual_outcome(self, model_name, prediction_id, actual_outcome):
        """
        Update a prediction with the actual outcome (for model monitoring)
        
        Args:
            model_name: Model name
            prediction_id: Prediction UUID
            actual_outcome: The actual result
            
        Returns:
            Boolean indicating success
        """
        try:
            response = self.table.update_item(
                Key={
                    'model_name': model_name,
                    'prediction_id': prediction_id
                },
                UpdateExpression='SET actual_outcome = :outcome, updated_at = :updated',
                ExpressionAttributeValues={
                    ':outcome': actual_outcome,
                    ':updated': datetime.now(UTC).isoformat()
                },
                ReturnValues='ALL_NEW'
            )
            
            print(f"✓ Updated actual outcome for prediction {prediction_id}")
            return True
            
        except Exception as e:
            print(f"✗ Error updating prediction: {str(e)}")
            return False
    
    def scan_low_confidence(self, threshold=0.7):
        """
        Scan for all predictions with confidence below threshold
        
        Args:
            threshold: Confidence threshold (0.0 to 1.0)
            
        Returns:
            List of low-confidence predictions
        """
        try:
            # Note: Scan is expensive for large tables, use sparingly
            response = self.table.scan(
                FilterExpression=Attr('confidence_score').lt(Decimal(str(threshold)))
            )
            
            items = response['Items']
            print(f"✓ Found {len(items)} predictions with confidence < {threshold}")
            return items
            
        except Exception as e:
            print(f"✗ Error scanning predictions: {str(e)}")
            return []
    
    def delete_prediction(self, model_name, prediction_id):
        """
        Delete a specific prediction
        
        Args:
            model_name: Model name
            prediction_id: Prediction UUID
            
        Returns:
            Boolean indicating success
        """
        try:
            response = self.table.delete_item(
                Key={
                    'model_name': model_name,
                    'prediction_id': prediction_id
                }
            )
            
            print(f"✓ Deleted prediction {prediction_id}")
            return True
            
        except Exception as e:
            print(f"✗ Error deleting prediction: {str(e)}")
            return False
    
    def batch_log_predictions(self, predictions_list):
        """
        Insert multiple predictions efficiently using batch write
        
        Args:
            predictions_list: List of dictionaries with prediction data
            
        Returns:
            Number of successfully written items
        """
        try:
            with self.table.batch_writer() as batch:
                for pred in predictions_list:
                    prediction_id = str(uuid.uuid4())
                    timestamp = datetime.now(UTC).isoformat()
                    
                    # Convert floats in input_features
                    input_features_clean = convert_floats_to_decimal(pred['input_features'])
                    
                    item = {
                        'model_name': pred['model_name'],
                        'prediction_id': prediction_id,
                        'input_features': input_features_clean,
                        'prediction': pred['prediction'],
                        'confidence_score': Decimal(str(pred['confidence_score'])),
                        'timestamp': timestamp,
                        'actual_outcome': None
                    }
                    batch.put_item(Item=item)
            
            print(f"✓ Batch logged {len(predictions_list)} predictions")
            return len(predictions_list)
            
        except Exception as e:
            print(f"✗ Error in batch logging: {str(e)}")
            return 0


def pretty_print_item(item):
    """Helper function to display items nicely"""
    print("\n" + "="*60)
    for key, value in item.items():
        # Convert Decimal to float for display
        if isinstance(value, Decimal):
            value = float(value)
        print(f"{key:20s}: {value}")
    print("="*60)


# ==============================================================================
# DEMONSTRATION / TESTING CODE
# ==============================================================================

def main():
    """
    Demonstrate all CRUD operations
    Run this to test your setup
    """
    print("\n" + "="*60)
    print("AI MODEL PREDICTION LOGGER - DEMONSTRATION")
    print("="*60 + "\n")
    
    # Initialize the logger
    logger = PredictionLogger(table_name='ModelPredictions', region='us-east-2')
    
    # 1. CREATE - Log a fraud detection prediction
    print("\n1️⃣  LOGGING A PREDICTION (CREATE)")
    print("-" * 60)
    pred_id_1 = logger.log_prediction(
        model_name='fraud-detector-v2',
        input_features={
            'transaction_amount': 1250.00,
            'merchant_category': 'electronics',
            'user_age': 34,
            'transaction_hour': 14
        },
        prediction='fraud',
        confidence_score=0.89
    )
    
    # 2. Log another prediction for the same model
    print("\n2️⃣  LOGGING ANOTHER PREDICTION")
    print("-" * 60)
    pred_id_2 = logger.log_prediction(
        model_name='fraud-detector-v2',
        input_features={
            'transaction_amount': 45.00,
            'merchant_category': 'grocery',
            'user_age': 28,
            'transaction_hour': 10
        },
        prediction='legitimate',
        confidence_score=0.95
    )
    
    # 3. Log a prediction from a different model
    print("\n3️⃣  LOGGING PREDICTION FROM DIFFERENT MODEL")
    print("-" * 60)
    pred_id_3 = logger.log_prediction(
        model_name='claim-classifier-v1',
        input_features={
            'claim_type': 'auto',
            'claim_amount': 5000,
            'customer_tenure_months': 24
        },
        prediction='approve',
        confidence_score=0.62
    )
    
    # 4. READ - Retrieve a specific prediction
    print("\n4️⃣  RETRIEVING A SPECIFIC PREDICTION (READ)")
    print("-" * 60)
    if pred_id_1:  # Only try to retrieve if logging succeeded
        item = logger.get_prediction('fraud-detector-v2', pred_id_1)
        if item:
            pretty_print_item(item)
    
    # 5. QUERY - Get all predictions for a model
    print("\n5️⃣  QUERYING ALL PREDICTIONS FOR A MODEL")
    print("-" * 60)
    fraud_predictions = logger.query_by_model('fraud-detector-v2', limit=10)
    for i, pred in enumerate(fraud_predictions, 1):
        print(f"\nPrediction {i}:")
        print(f"  ID: {pred['prediction_id'][:8]}...")
        print(f"  Result: {pred['prediction']}")
        print(f"  Confidence: {float(pred['confidence_score']):.2%}")
    
    # 6. UPDATE - Add actual outcome
    print("\n6️⃣  UPDATING WITH ACTUAL OUTCOME (UPDATE)")
    print("-" * 60)
    if pred_id_1:  # Only update if we have a valid ID
        logger.update_actual_outcome(
            model_name='fraud-detector-v2',
            prediction_id=pred_id_1,
            actual_outcome='fraud_confirmed'
        )
        
        # Verify the update
        updated_item = logger.get_prediction('fraud-detector-v2', pred_id_1)
        if updated_item:
            print(f"  Actual outcome: {updated_item.get('actual_outcome')}")
    
    # 7. SCAN - Find low confidence predictions
    print("\n7️⃣  SCANNING FOR LOW CONFIDENCE PREDICTIONS")
    print("-" * 60)
    low_conf = logger.scan_low_confidence(threshold=0.7)
    for pred in low_conf:
        print(f"  Model: {pred['model_name']}")
        print(f"  Confidence: {float(pred['confidence_score']):.2%}")
        print(f"  Prediction: {pred['prediction']}")
        print()
    
    # 8. BATCH WRITE - Log multiple predictions at once
    print("\n8️⃣  BATCH LOGGING PREDICTIONS")
    print("-" * 60)
    batch_data = [
        {
            'model_name': 'fraud-detector-v2',
            'input_features': {'amount': 100, 'merchant': 'online'},
            'prediction': 'legitimate',
            'confidence_score': 0.88
        },
        {
            'model_name': 'fraud-detector-v2',
            'input_features': {'amount': 5000, 'merchant': 'unknown'},
            'prediction': 'fraud',
            'confidence_score': 0.72
        }
    ]
    logger.batch_log_predictions(batch_data)
    
    # 9. DELETE - Remove a prediction
    print("\n9️⃣  DELETING A PREDICTION (DELETE)")
    print("-" * 60)
    if pred_id_3:  # Only delete if we have a valid ID
        logger.delete_prediction('claim-classifier-v1', pred_id_3)
        
        # Verify deletion
        deleted = logger.get_prediction('claim-classifier-v1', pred_id_3)
        if deleted is None:
            print("  ✓ Prediction successfully deleted and not found")
    
    print("\n" + "="*60)
    print("DEMONSTRATION COMPLETE!")
    print("="*60 + "\n")
    
    # Summary for interviews
    print("✅ What you just demonstrated:")
    print("   • CREATE: put_item() and batch_writer()")
    print("   • READ: get_item() with composite primary key")
    print("   • UPDATE: update_item() with UpdateExpression")
    print("   • DELETE: delete_item()")
    print("   • QUERY: query() with KeyConditionExpression")
    print("   • SCAN: scan() with FilterExpression")
    print("   • Error handling with try/except")
    print("   • Decimal conversion for DynamoDB numbers")
    print("\n")


if __name__ == "__main__":
    main()