# Web Interface - Launch this to use web UI
from vanna.ollama import Ollama
from vanna.chromadb import ChromaDB_VectorStore
from vanna.flask import VannaFlaskApp
from config import DB_CONFIG, OLLAMA_CONFIG, FLASK_CONFIG, OLLAMA_TIMEOUT
import httpx
from httpx import Timeout
import os

class LocalVanna(ChromaDB_VectorStore, Ollama):
    def __init__(self, config=None):
        ChromaDB_VectorStore.__init__(self, config=config)
        Ollama.__init__(self, config=config)

print("="*70)
print("🏦 BANKING AGENT - WEB INTERFACE")
print("="*70)

# Initialize
print("\n🤖 Loading model...")
vn = LocalVanna(config={
    'model': OLLAMA_CONFIG['model'],
    'ollama_host': OLLAMA_CONFIG['host']
})

# Add timeout fix
timeout_minutes = OLLAMA_TIMEOUT / 60
print(f"⚙️  Setting timeout to {timeout_minutes:.1f} minutes...")
# Preserve the base_url and other settings when updating the client timeout
original_client = vn.ollama_client._client
vn.ollama_client._client = httpx.Client(
    base_url=original_client.base_url,
    timeout=Timeout(OLLAMA_TIMEOUT),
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
print("🌐 WEB UI STARTING...")
print("="*70)
print("\n🎯 OPEN YOUR BROWSER:")
print(f"   👉 http://localhost:{FLASK_CONFIG['port']}")
print("\n💡 You can now ask questions like:")
print("   • Show top 10 customers by balance")
print("   • What are total deposits in December?")
print("   • List dormant accounts with balance > 5 lakhs")
print("\n⚠️  Press Ctrl+C to stop")
print("="*70 + "\n")

# Launch web app with Kadel Labs branding
logo_url = '/static/logo.png'

# Create VannaFlaskApp instance
app = VannaFlaskApp(
    vn,
    logo=logo_url,
    title="Welcome to Kadel Labs",
    subtitle="Your AI-powered copilot for SQL queries. | Serving through technology"
)

# Add route to serve logo after app is created
@app.flask_app.route('/static/logo.png')
def serve_logo():
    from flask import send_from_directory
    return send_from_directory(os.path.join(os.path.dirname(__file__), 'assests'), 'KL_logo.png')

app.run(host=FLASK_CONFIG['host'], port=FLASK_CONFIG['port'], debug=False)
