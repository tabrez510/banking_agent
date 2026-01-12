# Test Script - Run after training
from vanna.ollama import Ollama
from vanna.chromadb import ChromaDB_VectorStore
from config import DB_CONFIG, OLLAMA_CONFIG
import time

class LocalVanna(ChromaDB_VectorStore, Ollama):
    def __init__(self, config=None):
        ChromaDB_VectorStore.__init__(self, config=config)
        Ollama.__init__(self, config=config)

print("="*70)
print("🏦 BANKING AGENT - TESTING")
print("="*70)

# Initialize
print("\n🤖 Loading trained model...")
vn = LocalVanna(config={
    'model': OLLAMA_CONFIG['model'],
    'ollama_host': OLLAMA_CONFIG['host']
})

# Connect
print("🔌 Connecting to database...")
# Vanna uses 'dbname' instead of 'database'
mysql_config = DB_CONFIG.copy()
if 'database' in mysql_config:
    mysql_config['dbname'] = mysql_config.pop('database')
vn.connect_to_mysql(**mysql_config)
print("✅ Connected!\n")

# Test questions
questions = [
    "Show me top 5 customers by balance",
    "What are total UPI transactions?",
    "List all savings accounts",
]

print("="*70)
print("🧪 RUNNING TESTS")
print("="*70)

for i, question in enumerate(questions, 1):
    print(f"\n{'─'*70}")
    print(f"Question {i}: {question}")
    print('─'*70)
    
    try:
        # Generate SQL
        print("🤖 Generating SQL (10-15 seconds)...")
        start = time.time()
        sql = vn.generate_sql(question)
        print(f"✅ Generated in {time.time()-start:.1f}s\n")
        print(f"SQL:\n{sql}\n")
        
        # Execute
        print("🔍 Executing...")
        df = vn.run_sql(sql)
        print(f"📊 Results ({len(df)} rows):\n")
        print(df.head())
        
    except Exception as e:
        print(f"❌ Error: {e}")

print("\n" + "="*70)
print("✅ Testing complete!")
print("💡 Next step: python app.py")
print("="*70 + "\n")
