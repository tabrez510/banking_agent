# 🏦 Banking Agent - Training & Usage Guide

## 📋 Quick Start

### 1. **Login Screen (Demo Mode)**
When you open the web interface, you'll see a login screen. This is **demo mode** - you can:
- Enter **any email address** (e.g., `user@example.com`)
- Click **Continue**
- No password required - it's just for session tracking

### 2. **Train the Agent**
Before asking questions, you need to train the agent with your database schema:

```bash
python train_v2.py
```

This script will:
- ✅ Connect to your database (`banking_db_v1`)
- ✅ Extract table schemas (Advance, Deposit)
- ✅ Save DDL statements to agent memory
- ✅ Add documentation about your tables
- ✅ Add example Q&A pairs

### 3. **Start the Web Interface**
After training, start the web UI:

```bash
python app.py
```

Then open: `http://localhost:8084`

### 4. **Ask Questions**
Once logged in, you can ask natural language questions like:
- "What is the total amount of all advances?"
- "Show me the top 10 deposits by amount"
- "What are the total deposits?"
- "List all advances greater than 1 lakh"

## 🔧 How It Works

### Database Connection
- **Database**: `banking_db_v1` (configured in `.env`)
- **Tables**: `Advance`, `Deposit` (from your Excel file)
- Connection is automatic when you start `app.py`

### Agent Memory
- Uses **DemoAgentMemory** (in-memory storage)
- Learns from successful questions
- Stores DDL, documentation, and Q&A pairs
- **Note**: Memory is lost when you restart the app (in-memory only)

### Training Data
The training script adds:
1. **DDL Statements**: Table creation statements with all columns
2. **Documentation**: Descriptions of tables and common queries
3. **Example Q&A**: Sample questions and their SQL queries

## 📝 Example Questions

### Basic Queries
- "What is the total of all advances?"
- "Show me total deposits"
- "How many records are in the Advance table?"

### Advanced Queries
- "Show top 10 advances by amount"
- "List deposits greater than 50000"
- "What is the average advance amount?"

### Date-based Queries
- "Show advances from last month"
- "What are deposits in December?"

## 🛠️ Troubleshooting

### Issue: Agent doesn't understand my question
**Solution**: 
1. Make sure you ran `train_v2.py` first
2. Try rephrasing your question
3. Be specific about table names (Advance, Deposit)

### Issue: SQL errors
**Solution**:
1. Check that your database is running
2. Verify table names match (Advance, Deposit)
3. Check column names in your tables

### Issue: Login screen won't accept email
**Solution**:
- This is demo mode - any email works
- Try: `test@example.com` or `user@test.com`
- Make sure you click "Continue" button

## 📊 Database Tables

### Advance Table
- Contains loan/advance information
- Columns: Check your actual table structure

### Deposit Table
- Contains deposit account information
- Columns: Check your actual table structure

To see your actual table structure:
```sql
DESCRIBE Advance;
DESCRIBE Deposit;
```

## 🔄 Re-training

If you add new tables or change schema:
1. Update your database
2. Run `python train_v2.py` again
3. Restart `python app.py`

## 💡 Tips

1. **Be Specific**: Mention table names (Advance, Deposit) in questions
2. **Use Natural Language**: "Show me..." instead of "SELECT..."
3. **Start Simple**: Begin with basic questions, then try complex ones
4. **Check Results**: Review the generated SQL before executing
5. **Learn from Examples**: The agent learns from successful queries

## 🚀 Next Steps

1. ✅ Run `python train_v2.py` to train the agent
2. ✅ Start `python app.py` to launch the web UI
3. ✅ Login with any email
4. ✅ Start asking questions!

---

**Need Help?** Check the console output for error messages and debugging information.
