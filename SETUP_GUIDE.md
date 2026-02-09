# AI Model Prediction Logger - Complete Setup Guide
**Time: 2 hours total**

---

## Part 1: Installation & Setup (30 minutes)

### Step 1: Install Python (if not already installed)
1. Go to https://www.python.org/downloads/
2. Download Python 3.9 or higher
3. During installation, **CHECK** "Add Python to PATH"
4. Verify installation:
   ```bash
   python --version
   ```

### Step 2: Install AWS CLI
1. **Windows:**
   - Go to https://aws.amazon.com/cli/
   - Download and run the AWS CLI MSI installer
   - Verify: `aws --version`

2. **Mac:**
   ```bash
   brew install awscli
   ```
   Or download from https://aws.amazon.com/cli/

3. **Linux:**
   ```bash
   curl "https://awscli.amazonaws.com/awscli-exe-linux-x86_64.zip" -o "awscliv2.zip"
   unzip awscliv2.zip
   sudo ./aws/install
   ```

### Step 3: Create AWS Account (Free Tier)
1. Go to https://aws.amazon.com/
2. Click "Create an AWS Account"
3. Follow the registration (requires credit card, but we'll stay in free tier)
4. Free tier includes: 25 GB DynamoDB storage, 200M requests/month

### Step 4: Set Up AWS Credentials
1. Log into AWS Console: https://console.aws.amazon.com/
2. Click your name (top right) → "Security credentials"
3. Scroll to "Access keys" → "Create access key"
4. Select "Command Line Interface (CLI)" → Check the box → "Next"
5. Add description: "AI Project" → "Create access key"
6. **IMPORTANT:** Download the .csv file (contains Access Key ID & Secret Key)

### Step 5: Configure AWS CLI
Open terminal/command prompt and run:
```bash
aws configure
```
Enter the following when prompted:
- **AWS Access Key ID:** (from the CSV file)
- **AWS Secret Access Key:** (from the CSV file)
- **Default region name:** us-east-1
- **Default output format:** json

Verify it works:
```bash
aws sts get-caller-identity
```
You should see your account info.

### Step 6: Install Boto3
```bash
pip install boto3
```

Verify:
```bash
python -c "import boto3; print(boto3.__version__)"
```

### Step 7: Create Project Directory
```bash
mkdir ai-prediction-logger
cd ai-prediction-logger
```

---

## Part 2: Create DynamoDB Table (10 minutes)

### Option A: Using AWS Console (Visual)
1. Go to https://console.aws.amazon.com/dynamodb/
2. Click "Create table"
3. **Settings:**
   - Table name: `ModelPredictions`
   - Partition key: `model_name` (String)
   - Sort key: `prediction_id` (String)
4. **Table settings:** 
   - Use "Default settings" (DynamoDB Standard)
5. Click "Create table" (takes ~30 seconds)

### Option B: Using AWS CLI (Faster for interviews)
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

Verify table exists:
```bash
aws dynamodb list-tables
```

---

## Part 3: Understanding the Table Design

**Table: ModelPredictions**

**Primary Key:**
- **Partition Key (HASH):** `model_name` - Groups predictions by model
- **Sort Key (RANGE):** `prediction_id` - Unique ID for each prediction (we'll use UUID)

**Why this design?**
- Efficient queries: "Get all predictions for fraud-detector-v2"
- Scalable: DynamoDB distributes data across partitions by model_name
- Interview point: Demonstrates understanding of partition key selection for even distribution

**Attributes we'll store:**
- `model_name` (String) - e.g., "fraud-detector-v2"
- `prediction_id` (String) - UUID
- `input_features` (Map) - The input data
- `prediction` (String/Number) - Model output
- `confidence_score` (Number) - 0.0 to 1.0
- `timestamp` (String) - ISO format
- `actual_outcome` (String) - For monitoring (added later)

---

## Next Steps
Once setup is complete, proceed to the CODE_IMPLEMENTATION.md file for the actual Python code.

**Checklist before coding:**
- [ ] Python installed and in PATH
- [ ] AWS CLI installed
- [ ] AWS account created
- [ ] AWS credentials configured (`aws configure`)
- [ ] boto3 installed
- [ ] DynamoDB table "ModelPredictions" created
- [ ] Project directory created

**Time check:** You should be ~30-40 minutes in at this point.
