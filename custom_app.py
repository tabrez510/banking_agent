# Custom Banking Agent - Using Vanna UI with Custom Branding
from vanna.ollama import Ollama
from vanna.chromadb import ChromaDB_VectorStore
from vanna.flask import VannaFlaskApp
from config import DB_CONFIG, OLLAMA_CONFIG
import httpx
from httpx import Timeout

class LocalVanna(ChromaDB_VectorStore, Ollama):
    def __init__(self, config=None):
        ChromaDB_VectorStore.__init__(self, config=config)
        Ollama.__init__(self, config=config)

print("="*70)
print("🏦 BANKING AGENT - CUSTOM WEB INTERFACE")
print("="*70)

# Initialize
print("\n🤖 Loading model...")
vn = LocalVanna(config={
    'model': OLLAMA_CONFIG['model'],
    'ollama_host': OLLAMA_CONFIG['host']
})

# Add timeout fix
print("⚙️  Setting timeout to 5 minutes...")
# Preserve the base_url and other settings when updating the client timeout
original_client = vn.ollama_client._client
vn.ollama_client._client = httpx.Client(
    base_url=original_client.base_url,
    timeout=Timeout(300.0),
    headers=original_client.headers,
    follow_redirects=original_client.follow_redirects
)

# Connect
print("🔌 Connecting to database...")
# Vanna uses 'dbname' instead of 'database'
mysql_config = DB_CONFIG.copy()
if 'database' in mysql_config:
    mysql_config['dbname'] = mysql_config.pop('database')
vn.connect_to_mysql(**mysql_config)
print("✅ Connected!")

print("\n" + "="*70)
print("🌐 CUSTOM WEB UI STARTING...")
print("="*70)
print("\n🎯 OPEN YOUR BROWSER:")
print("   👉 http://localhost:8085")
print("\n💡 You can now ask questions like:")
print("   • Show top 10 customers by balance")
print("   • What are total deposits in December?")
print("   • List dormant accounts with balance > 5 lakhs")
print("\n⚠️  Press Ctrl+C to stop")
print("="*70 + "\n")

# Launch Vanna Flask App with custom branding
app = VannaFlaskApp(
    vn,
    logo="https://img.vanna.ai/vanna-flask.svg",  # You can replace this with your custom logo URL
    title="Welcome to Banking Agent",
    subtitle="Your AI-powered copilot for SQL queries. | Kadel Labs"
)
app.run(host='0.0.0.0', port=8085, debug=False)
