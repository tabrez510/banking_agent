# Web Interface - Launch this to use web UI (Vanna 2.0)
from vanna import Agent, AgentConfig
from vanna.integrations.ollama import OllamaLlmService
from vanna.integrations.mysql import MySQLRunner
from vanna.integrations.local.agent_memory import DemoAgentMemory
from vanna.core.registry import ToolRegistry
from vanna.core.user import UserResolver, User, RequestContext
from vanna.tools import RunSqlTool
from vanna.tools.agent_memory import (
    SaveQuestionToolArgsTool,
    SearchSavedCorrectToolUsesTool,
    SaveTextMemoryTool,
)
from vanna.servers.flask import VannaFlaskServer
from config import DB_CONFIG, OLLAMA_CONFIG, FLASK_CONFIG, OLLAMA_TIMEOUT
import os
import asyncio


# Simple anonymous user resolver (no authentication required)
class AnonymousUserResolver(UserResolver):
    """Resolves all requests to an anonymous user."""
    
    async def resolve_user(self, request_context: RequestContext) -> User:
        """Return an anonymous user with admin and user group memberships."""
        return User(
            id="anonymous",
            username="anonymous",
            email=None,
            group_memberships=["admin", "user"]  # Give full access for now
        )


print("="*70)
print("🏦 BANKING AGENT - WEB INTERFACE (Kadel Labs)")
print("="*70)

# Initialize Ollama LLM Service with timeout
print("\n🤖 Loading Ollama model...")
timeout_minutes = OLLAMA_TIMEOUT / 60
print(f"⚙️  Setting timeout to {timeout_minutes:.1f} minutes...")

llm_service = OllamaLlmService(
    model=OLLAMA_CONFIG['model'],
    host=OLLAMA_CONFIG['host'],
    timeout=OLLAMA_TIMEOUT
)

# Initialize MySQL Runner
print("🔌 Connecting to database...")
sql_runner = MySQLRunner(
    host=DB_CONFIG['host'],
    database=DB_CONFIG['database'],
    user=DB_CONFIG['user'],
    password=DB_CONFIG['password'],
    port=DB_CONFIG['port']
)
print("✅ Database connected!")

# Set up agent memory for learning from questions and SQL
print("🧠 Initializing agent memory...")
agent_memory = DemoAgentMemory(max_items=1000)

# Create user resolver (needed for training data loading)
user_resolver = AnonymousUserResolver()

# Load training data into agent memory (async function)
async def load_training_data():
    """Load training data into agent memory."""
    try:
        from training_data import (
            CUSTOMERS_DDL, ACCOUNTS_DDL, TRANSACTIONS_DDL,
            BANKING_DOCUMENTATION, EXAMPLE_QA_PAIRS
        )
        from vanna.core.tool import ToolContext
        from vanna.core.user import RequestContext
        
        # Create context for saving training data
        import uuid
        request_context = RequestContext()
        user = await user_resolver.resolve_user(request_context)
        context = ToolContext(
            user=user,
            agent_memory=agent_memory,
            request_context=request_context,
            conversation_id=str(uuid.uuid4()),  # Generate unique conversation ID
            request_id=str(uuid.uuid4())  # Generate unique request ID
        )
        
        # Save DDL statements using execute method with proper params
        from vanna.tools.agent_memory import SaveTextMemoryParams, SaveQuestionToolArgsParams
        
        save_tool = SaveTextMemoryTool()
        await save_tool.execute(context, SaveTextMemoryParams(content=CUSTOMERS_DDL))
        await save_tool.execute(context, SaveTextMemoryParams(content=ACCOUNTS_DDL))
        await save_tool.execute(context, SaveTextMemoryParams(content=TRANSACTIONS_DDL))
        print("   ✅ Loaded DDL statements")
        
        # Save documentation
        await save_tool.execute(context, SaveTextMemoryParams(content=BANKING_DOCUMENTATION))
        print("   ✅ Loaded documentation")
        
        # Save example Q&A pairs using execute method
        save_qa_tool = SaveQuestionToolArgsTool()
        for question, sql in EXAMPLE_QA_PAIRS:
            try:
                await save_qa_tool.execute(
                    context,
                    SaveQuestionToolArgsParams(
                        question=question,
                        tool_name="run_sql",
                        args={"sql": sql.strip()}
                    )
                )
            except:
                pass  # Continue if one fails
        print(f"   ✅ Loaded {len(EXAMPLE_QA_PAIRS)} example Q&A pairs")
        print("✅ Training data loaded!")
        return True
    except Exception as e:
        print(f"⚠️  Could not load training data: {e}")
        print("   Agent will learn from usage instead")
        return False

# Load training data synchronously
print("📚 Loading training data...")
asyncio.run(load_training_data())

# Register memory tools (they access agent_memory via ToolContext)
tools = ToolRegistry()

# Register SQL tool (accessible to all)
tools.register_local_tool(RunSqlTool(sql_runner=sql_runner), access_groups=[])

# Register agent memory tools with access groups
tools.register_local_tool(
    SaveQuestionToolArgsTool(),
    access_groups=['admin']
)
tools.register_local_tool(
    SearchSavedCorrectToolUsesTool(),
    access_groups=['admin', 'user']
)
tools.register_local_tool(
    SaveTextMemoryTool(),
    access_groups=['admin', 'user']
)

# User resolver already created above

# Create Agent
print("🤖 Creating agent...")
agent = Agent(
    llm_service=llm_service,
    tool_registry=tools,
    user_resolver=user_resolver,
    agent_memory=agent_memory,
    config=AgentConfig(
        stream_responses=True,
        include_thinking_indicators=True,
    )
)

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

# Create Flask server
server = VannaFlaskServer(
    agent=agent,
    config={
        "dev_mode": False,
        "cors": {"enabled": True},
    }
)

# Get Flask app and add custom routes
app = server.create_app()

# Define custom index function
def custom_index():
    """Serve the main chat interface with Kadel Labs branding."""
    from vanna.servers.base.templates import get_index_html
    config = server.config or {}
    dev_mode = config.get("dev_mode", False)
    cdn_url = config.get("cdn_url", "https://img.vanna.ai/vanna-components.js")
    api_base_url = config.get("api_base_url", "")
    
    # Get the base HTML
    html = get_index_html(
        dev_mode=dev_mode, 
        cdn_url=cdn_url, 
        api_base_url=api_base_url
    )
    
    # Comprehensive branding replacement - replace all Vanna references with Kadel Labs
    import re
    
    # Case-insensitive replacements for all variations
    replacements = [
        # Titles and headings (case-insensitive)
        (r'Vanna\s+Agents\s+Chat', 'Kadel Labs Banking Agent', re.IGNORECASE),
        (r'Vanna\s+Agents', 'Kadel Labs', re.IGNORECASE),
        (r'\bVanna\b', 'Kadel Labs', re.IGNORECASE),
        (r'\bvanna\b', 'Kadel Labs', re.IGNORECASE),
        
        # Taglines and descriptions
        (r'DATA-FIRST\s+AGENTS', 'Serving through technology', re.IGNORECASE),
        (r'Data-First\s+Agents', 'Serving through technology', re.IGNORECASE),
        (r'Interactive\s+AI\s+Assistant\s+powered\s+by\s+Vanna\s+Agents\s+Framework', 
         'Your AI-powered copilot for SQL queries. | Serving through technology', re.IGNORECASE),
        (r'Powered\s+by\s+Vanna', 'Powered by Kadel Labs', re.IGNORECASE),
        (r'powered\s+by\s+vanna', 'powered by Kadel Labs', re.IGNORECASE),
        
        # Meta descriptions
        (r'Vanna\s+Agents\s+Framework', 'Kadel Labs Banking Agent', re.IGNORECASE),
        (r'Vanna\s+AI', 'Kadel Labs', re.IGNORECASE),
    ]
    
    # Apply regex replacements
    for pattern, replacement, flags in replacements:
        html = re.sub(pattern, replacement, html, flags=flags)
    
    # Simple string replacements for exact matches
    simple_replacements = {
        # Logo URLs - replace with local logo
        'https://img.vanna.ai/vanna-flask.svg': '/static/logo.png',
        'https://img.vanna.ai/vanna-logo.svg': '/static/logo.png',
        'vanna-flask.svg': '/static/logo.png',
        'vanna-logo.svg': '/static/logo.png',
        'vanna-logo.png': '/static/logo.png',
        'img.vanna.ai': 'kadellabs.com',
    }
    
    for old_text, new_text in simple_replacements.items():
        html = html.replace(old_text, new_text)
    
    # Inject custom CSS and JavaScript for comprehensive branding
    custom_branding = """
    <style>
        /* Kadel Labs Logo Styling */
        img[src*="logo"], img[alt*="logo"], img[alt*="Logo"], 
        img[src*="vanna"], .logo, [class*="logo"], [id*="logo"] {
            max-height: 60px;
            max-width: 200px;
            object-fit: contain;
        }
        /* Custom branding colors */
        :root {
            --primary-color: #0066cc;
            --secondary-color: #004499;
        }
        /* Hide any Vanna branding */
        [class*="vanna"][class*="brand"],
        [id*="vanna"][id*="brand"],
        [class*="Vanna"][class*="brand"],
        [id*="Vanna"][id*="brand"] {
            display: none !important;
        }
    </style>
    <script>
        // Comprehensive dynamic branding replacement on page load and continuously
        function applyBranding() {
            // Replace all text content in the document
            function replaceText(node) {
                if (node.nodeType === 3) { // Text node
                    let text = node.textContent;
                    text = text.replace(/Vanna\s+Agents\s+Chat/gi, 'Kadel Labs Banking Agent');
                    text = text.replace(/Vanna\s+Agents/gi, 'Kadel Labs');
                    text = text.replace(/\bVanna\b/gi, 'Kadel Labs');
                    text = text.replace(/DATA-FIRST\s+AGENTS/gi, 'Serving through technology');
                    text = text.replace(/Interactive\s+AI\s+Assistant\s+powered\s+by\s+Vanna/gi, 
                                       'Your AI-powered copilot for SQL queries. | Serving through technology');
                    if (text !== node.textContent) {
                        node.textContent = text;
                    }
                } else if (node.nodeType === 1) { // Element node
                    // Replace in attributes
                    ['title', 'alt', 'aria-label', 'placeholder'].forEach(attr => {
                        if (node.hasAttribute(attr)) {
                            let value = node.getAttribute(attr);
                            value = value.replace(/Vanna\s+Agents/gi, 'Kadel Labs');
                            value = value.replace(/\bVanna\b/gi, 'Kadel Labs');
                            node.setAttribute(attr, value);
                        }
                    });
                    // Recursively process children
                    node.childNodes.forEach(replaceText);
                }
            }
            
            // Apply to entire document
            replaceText(document.documentElement);
            
            // Replace logo images
            document.querySelectorAll('img').forEach(img => {
                if (img.src && (img.src.includes('vanna') || img.src.includes('Vanna'))) {
                    if (!img.src.includes('KL_logo') && !img.src.includes('static/logo')) {
                        img.src = '/static/logo.png';
                        img.alt = 'Kadel Labs Logo';
                    }
                }
            });
            
            // Update page title
            if (document.title) {
                document.title = document.title.replace(/Vanna/gi, 'Kadel Labs');
            }
            
            // Replace in meta tags
            document.querySelectorAll('meta[name="description"], meta[property="og:title"], meta[property="og:description"]').forEach(meta => {
                if (meta.content) {
                    meta.content = meta.content.replace(/Vanna/gi, 'Kadel Labs');
                }
            });
        }
        
        // Apply on DOMContentLoaded
        document.addEventListener('DOMContentLoaded', applyBranding);
        
        // Also apply after a short delay to catch dynamically loaded content
        setTimeout(applyBranding, 100);
        setTimeout(applyBranding, 500);
        setTimeout(applyBranding, 1000);
        
        // Watch for new elements added to the DOM
        const observer = new MutationObserver(function(mutations) {
            applyBranding();
        });
        
        observer.observe(document.body, {
            childList: true,
            subtree: true,
            characterData: true
        });
    </script>
    """
    
    # Inject before closing head tag
    if '</head>' in html:
        html = html.replace('</head>', custom_branding + '</head>')
    elif '<body' in html:
        # If no head tag, inject before body
        html = html.replace('<body', custom_branding + '<body')
    
    # Replace any remaining Vanna references in JavaScript/config/JSON
    # Replace in JavaScript strings and config objects
    html = re.sub(r'["\']Vanna[^"\']*["\']', '"Kadel Labs"', html, flags=re.IGNORECASE)
    html = re.sub(r'vanna\.ai', 'kadellabs.com', html, flags=re.IGNORECASE)
    html = re.sub(r'["\']title["\']\s*:\s*["\']Vanna[^"\']*["\']', '"title": "Kadel Labs Banking Agent"', html, flags=re.IGNORECASE)
    html = re.sub(r'["\']name["\']\s*:\s*["\']Vanna[^"\']*["\']', '"name": "Kadel Labs"', html, flags=re.IGNORECASE)
    
    return html

# Remove existing index route and replace it
if 'index' in app.view_functions:
    app.view_functions.pop('index', None)

# Remove URL rule for index
rules_to_remove = [rule for rule in app.url_map.iter_rules() if rule.rule == '/' and rule.endpoint == 'index']
for rule in rules_to_remove:
    app.url_map._rules.remove(rule)

# Add our custom index route
app.add_url_rule('/', 'index', custom_index, methods=['GET'])

# Add route to serve Kadel Labs logo
@app.route('/static/logo.png')
def serve_logo():
    """Serve the Kadel Labs logo."""
    from flask import send_from_directory
    logo_path = os.path.join(os.path.dirname(__file__), 'assests', 'KL_logo.png')
    if os.path.exists(logo_path):
        return send_from_directory(os.path.join(os.path.dirname(__file__), 'assests'), 'KL_logo.png')
    else:
        from flask import abort
        abort(404)  # Logo not found

# Helper function to run async code in Flask routes
def run_async(coro):
    """Run async function in Flask route."""
    try:
        loop = asyncio.get_event_loop()
    except RuntimeError:
        loop = asyncio.new_event_loop()
        asyncio.set_event_loop(loop)
    return loop.run_until_complete(coro)

# Add custom training routes (like Vanna 0.5 UI)
@app.route('/api/training/ddl', methods=['POST'])
def add_ddl():
    """Add DDL statement to agent memory."""
    from flask import request, jsonify
    from vanna.core.tool import ToolContext
    from vanna.core.user import RequestContext
    from vanna.tools.agent_memory import SaveTextMemoryParams
    import uuid
    
    async def _add_ddl():
        try:
            data = request.get_json()
            ddl_content = data.get('ddl', '').strip()
            
            if not ddl_content:
                return jsonify({'error': 'DDL content is required'}), 400
            
            # Create context
            request_context = RequestContext()
            user = await user_resolver.resolve_user(request_context)
            context = ToolContext(
                user=user,
                agent_memory=agent_memory,
                request_context=request_context,
                conversation_id=str(uuid.uuid4()),
                request_id=str(uuid.uuid4())
            )
            
            # Save DDL
            save_tool = SaveTextMemoryTool()
            await save_tool.execute(context, SaveTextMemoryParams(content=ddl_content))
            
            return jsonify({'success': True, 'message': 'DDL added successfully'}), 200
        except Exception as e:
            return jsonify({'error': str(e)}), 500
    
    return run_async(_add_ddl())

@app.route('/api/training/documentation', methods=['POST'])
def add_documentation():
    """Add documentation to agent memory."""
    from flask import request, jsonify
    from vanna.core.tool import ToolContext
    from vanna.core.user import RequestContext
    from vanna.tools.agent_memory import SaveTextMemoryParams
    import uuid
    
    async def _add_documentation():
        try:
            data = request.get_json()
            doc_content = data.get('documentation', '').strip()
            
            if not doc_content:
                return jsonify({'error': 'Documentation content is required'}), 400
            
            # Create context
            request_context = RequestContext()
            user = await user_resolver.resolve_user(request_context)
            context = ToolContext(
                user=user,
                agent_memory=agent_memory,
                request_context=request_context,
                conversation_id=str(uuid.uuid4()),
                request_id=str(uuid.uuid4())
            )
            
            # Save documentation
            save_tool = SaveTextMemoryTool()
            await save_tool.execute(context, SaveTextMemoryParams(content=doc_content))
            
            return jsonify({'success': True, 'message': 'Documentation added successfully'}), 200
        except Exception as e:
            return jsonify({'error': str(e)}), 500
    
    return run_async(_add_documentation())

@app.route('/api/training/qa', methods=['POST'])
def add_qa():
    """Add Q&A pair to agent memory."""
    from flask import request, jsonify
    from vanna.core.tool import ToolContext
    from vanna.core.user import RequestContext
    from vanna.tools.agent_memory import SaveQuestionToolArgsParams
    import uuid
    
    async def _add_qa():
        try:
            data = request.get_json()
            question = data.get('question', '').strip()
            sql = data.get('sql', '').strip()
            
            if not question or not sql:
                return jsonify({'error': 'Both question and SQL are required'}), 400
            
            # Create context
            request_context = RequestContext()
            user = await user_resolver.resolve_user(request_context)
            context = ToolContext(
                user=user,
                agent_memory=agent_memory,
                request_context=request_context,
                conversation_id=str(uuid.uuid4()),
                request_id=str(uuid.uuid4())
            )
            
            # Save Q&A pair
            save_qa_tool = SaveQuestionToolArgsTool()
            await save_qa_tool.execute(
                context,
                SaveQuestionToolArgsParams(
                    question=question,
                    tool_name="run_sql",
                    args={"sql": sql}
                )
            )
            
            return jsonify({'success': True, 'message': 'Q&A pair added successfully'}), 200
        except Exception as e:
            return jsonify({'error': str(e)}), 500
    
    return run_async(_add_qa())

# Run the server
server.run(host=FLASK_CONFIG['host'], port=FLASK_CONFIG['port'], debug=False)
