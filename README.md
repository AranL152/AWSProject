# AI Model Prediction Logger - AWS DynamoDB Project

**Time to Complete:** 2 hours  
**Difficulty:** Beginner-Friendly  
**Purpose:** Learn AWS DynamoDB, Boto3, and Python for AI Developer interviews

---

## 📋 What You'll Learn

✅ DynamoDB table design (partition keys, sort keys)  
✅ Boto3 Python SDK (resource vs client)  
✅ All CRUD operations (Create, Read, Update, Delete)  
✅ Query vs Scan operations  
✅ Batch writes for efficiency  
✅ Error handling and best practices  
✅ Real-world AI/ML use cases

---

## 🎯 Project Overview

Build a **prediction logging system** that stores and retrieves ML model predictions in DynamoDB. This simulates real-world scenarios at companies like Intact Insurance where you need to:
- Log model predictions for monitoring
- Query predictions by model version
- Update with actual outcomes for accuracy tracking
- Identify low-confidence predictions for review

---

## 📁 Project Files

```
ai-prediction-logger/
├── SETUP_GUIDE.md          # Step-by-step installation (START HERE)
├── prediction_logger.py    # Main code with all CRUD operations
├── quick_test.py           # Simple test script
├── USAGE_GUIDE.md          # How to run + interview talking points
├── TROUBLESHOOTING.md      # Common errors and fixes
└── README.md               # This file
```

---

## 🚀 Quick Start (2 Hours)

### Hour 1: Setup (30 min) + Quick Test (30 min)

1. **Read SETUP_GUIDE.md** - Follow every step
   - Install Python, AWS CLI, boto3
   - Create AWS account (free tier)
   - Configure credentials
   - Create DynamoDB table

2. **Run quick test:**
   ```bash
   python quick_test.py
   ```
   If you see "✅ All tests passed!" you're ready!

### Hour 2: Main Demo (30 min) + Interview Prep (30 min)

3. **Run full demonstration:**
   ```bash
   python prediction_logger.py
   ```
   Watch it perform all CRUD operations

4. **Study USAGE_GUIDE.md**
   - Understand the code
   - Memorize interview talking points
   - Practice explaining design decisions

---

## 💡 What This Demonstrates

### Technical Skills
- **AWS Services:** DynamoDB, IAM
- **Python Libraries:** boto3, uuid, datetime, json
- **Database Design:** NoSQL schema design, composite keys
- **Best Practices:** Error handling, batch operations, Decimal types

### Interview Talking Points
1. **Why DynamoDB?** Serverless, scalable, perfect for time-series data
2. **Table Design:** Composite key (model_name + prediction_id) for efficient queries
3. **Use Case:** Model monitoring and prediction tracking for insurance AI
4. **Production Ready:** Includes error handling, batch writes, update patterns

---

## 📊 Table Schema

```
Table: ModelPredictions
├── Partition Key: model_name (String)
├── Sort Key: prediction_id (String)
└── Attributes:
    ├── input_features (Map)
    ├── prediction (String/Number)
    ├── confidence_score (Number)
    ├── timestamp (String - ISO format)
    └── actual_outcome (String - optional)
```

**Why this design?**
- Enables query: "Get all predictions for fraud-detector-v2"
- Scalable: DynamoDB distributes by model_name
- Flexible: Add new attributes without schema migration

---

## 🎓 Interview Questions You Can Answer

**Q: Tell me about a project where you used AWS.**  
✅ "I built a prediction logging system using DynamoDB and Boto3..."

**Q: How would you design a database for ML model monitoring?**  
✅ "I'd use DynamoDB with a composite key of model_name and prediction_id..."

**Q: What's the difference between Query and Scan in DynamoDB?**  
✅ "Query uses the partition key for efficient lookups, Scan reads the entire table..."

**Q: How do you handle errors when working with AWS?**  
✅ "I use try/except blocks with boto3's ClientError exceptions..."

See **USAGE_GUIDE.md** for complete Q&A section.

---

## 🔧 Technologies Used

| Technology | Purpose | Why This Choice |
|------------|---------|-----------------|
| **DynamoDB** | NoSQL database | Serverless, scales automatically, pay-per-use |
| **Boto3** | AWS SDK for Python | Official Python library for AWS services |
| **Python 3.9+** | Programming language | Standard for AI/ML, great boto3 support |
| **AWS CLI** | Command-line tools | Quick table creation and verification |
| **IAM** | Access management | Secure credential handling |

---

## 💰 Cost

**FREE** - Everything runs in AWS Free Tier:
- **DynamoDB:** 25 GB storage + 200M requests/month
- **Practice usage:** ~1 MB storage, <1000 requests
- **Monthly cost:** $0.00

---

## ✅ Completion Checklist

After finishing this project, you should be able to:

- [ ] Explain DynamoDB partition and sort keys
- [ ] Write Python code using boto3 to interact with DynamoDB
- [ ] Perform all CRUD operations (put_item, get_item, update_item, delete_item)
- [ ] Understand when to use Query vs Scan
- [ ] Convert Python floats to Decimal for DynamoDB
- [ ] Handle boto3 exceptions properly
- [ ] Describe a real-world use case for this system
- [ ] Discuss DynamoDB pricing and scaling

---

## 🎯 Next Steps

After mastering this project:

1. **Add S3 integration** - Store large input files
2. **Create Lambda function** - Serverless prediction logging
3. **Build API Gateway** - REST API for predictions
4. **Deploy SageMaker model** - Real ML model integration
5. **Add CloudWatch monitoring** - Alerts and dashboards

---

## 📚 Additional Resources

- [AWS DynamoDB Docs](https://docs.aws.amazon.com/dynamodb/)
- [Boto3 Documentation](https://boto3.amazonaws.com/v1/documentation/api/latest/index.html)
- [DynamoDB Best Practices](https://docs.aws.amazon.com/amazondynamodb/latest/developerguide/best-practices.html)

---

## 🆘 Getting Help

1. Check **TROUBLESHOOTING.md** for common errors
2. Run `python check_setup.py` for diagnostic
3. Verify AWS credentials: `aws sts get-caller-identity`
4. Check table status: `aws dynamodb describe-table --table-name ModelPredictions`

---

## 🧹 Cleanup

**Important:** Delete resources after practice to avoid charges:

```bash
# Delete DynamoDB table
aws dynamodb delete-table --table-name ModelPredictions

# Verify deletion
aws dynamodb list-tables
```

---

## 📝 File Descriptions

| File | Purpose | Time |
|------|---------|------|
| `SETUP_GUIDE.md` | Installation and AWS setup | 30 min |
| `quick_test.py` | Verify setup is working | 5 min |
| `prediction_logger.py` | Main demonstration code | 10 min |
| `USAGE_GUIDE.md` | Interview prep and talking points | 30 min |
| `TROUBLESHOOTING.md` | Error solutions | Reference |

---

## 🎖️ Skills Gained

After completing this project, add to your resume:

**Technical Skills:**
- AWS DynamoDB (NoSQL database design)
- Python (boto3, data structures, error handling)
- Cloud Computing (AWS services, IAM)
- Data Engineering (ETL patterns, batch processing)

**Projects:**
- AI Model Prediction Logging System using AWS DynamoDB and Python

---

## 🏢 Relevant to Intact Insurance

This project directly applies to:
- **Claims AI:** Log claim assessment predictions
- **Fraud Detection:** Track fraud model predictions vs outcomes
- **Risk Scoring:** Monitor risk model performance
- **Model Governance:** Audit trail of all predictions
- **A/B Testing:** Compare model versions

---

**Ready to start?** → Open **SETUP_GUIDE.md** and begin! 🚀
