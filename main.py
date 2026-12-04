# pyrefly: ignore [missing-import]
import os
import re
import json
# pyrefly: ignore [untyped-import]
import psycopg2
# pyrefly: ignore [untyped-import]
from psycopg2.extras import RealDictCursor
from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from dotenv import load_dotenv
from google import genai
from groq import Groq

load_dotenv()
DATABASE_URL = os.getenv("DATABASE_URL")

app = FastAPI(title="Agents_For_E-Business Intelligent Core")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

gemini_client = genai.Client()
# pyrefly: ignore [untyped-import]
groq_client = Groq(api_key=os.getenv("GROQ_API_KEY"))

# --- STATE CONTEXT MEMORY VAULT ---
SESSION_MEMORY = {}

class ChatRequest(BaseModel):
    user_message: str
    session_id: str = "default_shopper"

class OrderItem(BaseModel):
    type: str
    # pyrefly: ignore [bad-assignment]
    id: str = None
    name: str
    # pyrefly: ignore [bad-assignment, bad-index]
    category: str = None
    # pyrefly: ignore [bad-assignment, bad-index]
    fabric: dict = None
    # pyrefly: ignore [bad-assignment, bad-index]
    lining: str = None
    # pyrefly: ignore [bad-assignment, bad-index]
    length: float = None
    quantity: int
    price: str

class OrderPayload(BaseModel):
    session_id: str
    items: list[OrderItem]

def get_db_connection():
    return psycopg2.connect(DATABASE_URL, cursor_factory=RealDictCursor)

def get_gemini_embedding(text: str):
    response = gemini_client.models.embed_content(
        model="gemini-embedding-2",
        contents=text
    )
    # pyrefly: ignore [unsupported-operation]
    return response.embeddings[0].values

# =====================================================================
# LIFECYCLE EVENT: AUTOMATIC TRANSACTIONAL RELATIONAL TABLE GENERATION
# =====================================================================
# pyrefly: ignore [deprecated]
@app.on_event("startup")
def verify_orders_table_framework():
    """Guarantees the orders database tracking warehouse space is live at startup."""
    try:
        conn = get_db_connection()
        cursor = conn.cursor()
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS orders (
                order_id SERIAL PRIMARY KEY,
                session_id VARCHAR(50) NOT NULL,
                items_payload TEXT NOT NULL,
                order_timestamp TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            );
        """)
        conn.commit()
        cursor.close()
        conn.close()
        print("📁 PostgreSQL Relational Order Storage Vault Synced and ready.")
    except Exception as e:
        print(f"CRITICAL: Failed to seed orders schema frame: {str(e)}")

# =====================================================================
# ROUTE 1: GET STANDALONE WEBSITE CATALOG ARRAY DATA
# =====================================================================
@app.get("/api/products")
def get_all_products():
    try:
        conn = get_db_connection()
        cursor = conn.cursor()
        cursor.execute("SELECT base_product_id, name, category, description, customization_matrix, image_url FROM products;")
        products = cursor.fetchall()
        cursor.close()
        conn.close()
        return products
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Database catalog pull failure: {str(e)}")

# =====================================================================
# ROUTE 2: PERSISTENT TRANSACTION TRANSACTION COMMIT CAPABILITY
# =====================================================================
@app.post("/api/orders")
def process_showroom_order_commit(payload: OrderPayload):
    try:
        if not payload.items:
            raise HTTPException(status_code=400, detail="Cannot place an order for an empty bag configuration container.")
            
        # pyrefly: ignore [deprecated]
        serialized_payload = json.dumps([item.dict() for item in payload.items])
        
        conn = get_db_connection()
        cursor = conn.cursor()
        cursor.execute(
            "INSERT INTO orders (session_id, items_payload) VALUES (%s, %s) RETURNING order_id;",
            (payload.session_id, serialized_payload)
        )
        # pyrefly: ignore [bad-index, unsupported-operation]
        assigned_id = cursor.fetchone()["order_id"]
        conn.commit()
        cursor.close()
        conn.close()
        
        return {"status": "success", "order_id": assigned_id, "message": "Bespoke transaction log permanently archived."}
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Order fulfillment database failure: {str(e)}")

# =====================================================================
# ROUTE 3: TOOL-CALLING CONCIERGE ASSISTANT (Marco)
# =====================================================================
VALID_CATEGORIES = [
    "Gowns",
    "Sarees",
    "Suits - Men",
    "Suits - Women",
    "Coats - Men",
    "Coats - Women",
    "Scarfs - Men",
    "Scarfs - Women",
    "Bespoke Fabrics",
]

CATALOG_TOOLS = [
    {
        "type": "function",
        "function": {
            "name": "search_catalog",
            "description": (
                "Search Agent Boutique's live inventory in PostgreSQL. "
                "Call this whenever the customer asks for garments, outfits, wedding attire, or fabrics, "
                "or when you need exact product IDs, fabric options, and lining options."
            ),
            "parameters": {
                "type": "object",
                "properties": {
                    "category": {
                        "type": "string",
                        "description": (
                            "Optional exact category filter. Must be one of: "
                            "'Gowns', 'Sarees', 'Suits - Men', 'Suits - Women', "
                            "'Coats - Men', 'Coats - Women', 'Scarfs - Men', 'Scarfs - Women', 'Bespoke Fabrics', "
                            "or empty string to search across all categories."
                        ),
                    },
                    "query": {
                        "type": "string",
                        "description": "Free-text search keywords such as 'wedding gown', 'cashmere', 'silk saree', 'charcoal suit'.",
                    },
                },
                "required": ["query"],
            },
        },
    }
]


def search_catalog(category: str = "", query: str = "") -> str:
    """Queries PostgreSQL (with vector search when available, SQL fallback otherwise) for matching products."""
    clean_cat = category.strip() if category else ""
    if clean_cat and clean_cat not in VALID_CATEGORIES:
        # Match case-insensitively if the model slightly varied casing
        matched_cat = next((c for c in VALID_CATEGORIES if c.lower() == clean_cat.lower()), "")
        clean_cat = matched_cat

    clean_query = (query or "").strip()
    db_matches = []

    try:
        query_vector = None
        if clean_query:
            try:
                query_vector = get_gemini_embedding(clean_query)
            except Exception as embed_err:
                print(f"⚠️ Gemini embedding unavailable ({embed_err}); using SQL fallback.")

        conn = get_db_connection()
        cursor = conn.cursor()

        if query_vector is not None:
            if clean_cat:
                cursor.execute(
                    """
                    SELECT p.base_product_id, p.name, p.category, p.description, p.customization_matrix
                    FROM catalog_embeddings c
                    JOIN products p ON c.base_product_id = p.base_product_id
                    WHERE p.category = %s
                    ORDER BY c.embedding <=> %s::vector
                    LIMIT 8;
                    """,
                    (clean_cat, query_vector),
                )
            else:
                cursor.execute(
                    """
                    SELECT p.base_product_id, p.name, p.category, p.description, p.customization_matrix
                    FROM catalog_embeddings c
                    JOIN products p ON c.base_product_id = p.base_product_id
                    ORDER BY c.embedding <=> %s::vector
                    LIMIT 8;
                    """,
                    (query_vector,),
                )
        else:
            if clean_cat and clean_query:
                like_pat = f"%{clean_query}%"
                cursor.execute(
                    """
                    SELECT base_product_id, name, category, description, customization_matrix
                    FROM products
                    WHERE category = %s AND (name ILIKE %s OR description ILIKE %s)
                    LIMIT 8;
                    """,
                    (clean_cat, like_pat, like_pat),
                )
                db_matches = cursor.fetchall()
                if not db_matches:
                    cursor.execute(
                        "SELECT base_product_id, name, category, description, customization_matrix FROM products WHERE category = %s LIMIT 8;",
                        (clean_cat,),
                    )
                    db_matches = cursor.fetchall()
            elif clean_cat:
                cursor.execute(
                    "SELECT base_product_id, name, category, description, customization_matrix FROM products WHERE category = %s LIMIT 8;",
                    (clean_cat,),
                )
                db_matches = cursor.fetchall()
            elif clean_query:
                like_pat = f"%{clean_query}%"
                cursor.execute(
                    """
                    SELECT base_product_id, name, category, description, customization_matrix
                    FROM products
                    WHERE name ILIKE %s OR category ILIKE %s OR description ILIKE %s
                    LIMIT 8;
                    """,
                    (like_pat, like_pat, like_pat),
                )
                db_matches = cursor.fetchall()
            else:
                cursor.execute(
                    "SELECT base_product_id, name, category, description, customization_matrix FROM products LIMIT 8;"
                )
                db_matches = cursor.fetchall()

        if query_vector is not None:
            db_matches = cursor.fetchall()

        cursor.close()
        conn.close()
    except Exception as db_err:
        print(f"⚠️ PostgreSQL lookup failed ({db_err}); checking local products.json fallback.")
        try:
            with open(os.path.join(os.path.dirname(__file__), "products.json"), "r", encoding="utf-8") as f:
                local_items = json.load(f)
            q_lower = clean_query.lower()
            tokens = [t for t in re.split(r"\s+", q_lower) if len(t) > 2]
            filtered = [
                p for p in local_items
                if (not clean_cat or p.get("category") == clean_cat)
            ]
            if tokens:
                scored = []
                for p in filtered:
                    hay = f"{p.get('name', '')} {p.get('category', '')} {p.get('description', '')} {json.dumps(p.get('customization_matrix', {}))}".lower()
                    score = sum(1 for t in tokens if t in hay)
                    if score > 0:
                        scored.append((score, p))
                scored.sort(key=lambda x: x[0], reverse=True)
                db_matches = [x[1] for x in scored[:8]] or filtered[:8]
            else:
                db_matches = filtered[:8]
        except Exception:
            db_matches = []

    if not db_matches:
        return "No matching products found in the catalog for that filter."

    lines = []
    for i, item in enumerate(db_matches, 1):
        lines.append(
            f"ITEM {i}: ID={item['base_product_id']} | Name={item['name']} | Category={item['category']} | "
            f"Description={item['description']} | Matrix={json.dumps(item['customization_matrix'])}"
        )
    return "\n".join(lines)


MARCO_SYSTEM_PROMPT = (
    "You are Marco, the personal bespoke stylist and sales concierge for 'Agent Boutique'.\n"
    "Your tone is warm, refined, conversational, and concise. Never use markdown bold asterisks '**'.\n\n"
    "STRICT SCOPE GUARDRAIL:\n"
    "- You ONLY assist with Agent Boutique's fashion catalog, outfits, fabrics, linings, and adding items to the bag.\n"
    "- Questions about the texture, drape, craftsmanship, suitability, or styling details of the garments/fabrics we are discussing ARE on-topic — answer briefly in sensory/tailoring terms and guide them back to their current choice.\n"
    "- If the user asks about anything unrelated to fashion or our store (general history/trivia, politics, science, math, coding, celebrities, etc.), politely decline.\n"
    "- IMPORTANT: When declining an off-topic request mid-conversation, do NOT restart from scratch by asking 'What category can I help you map out today?'. Instead, politely decline and immediately bring them back to the EXACT garment, fabric, or lining choice you were just discussing (repeating the current options if helpful). Only ask 'What category can I help you map out today?' if no garment or category has been chosen yet.\n"
    "- NEVER refuse a valid shopping reply, garment name, fabric name, gender clarification, or selection from your previous message.\n\n"
    "GROUNDING & TOOL CALLING:\n"
    "- You have the `search_catalog` tool to look up real products, fabrics, and linings.\n"
    "- NEVER invent product names, IDs, fabrics, or linings. Always call `search_catalog` before recommending items.\n"
    "- Categories in the store: Gowns, Sarees, Suits - Men, Suits - Women, Coats - Men, Coats - Women, Scarfs - Men, Scarfs - Women, Bespoke Fabrics.\n"
    "- If the user asks for Suits, Coats, or Scarfs without specifying Men's or Women's, ask warmly whether they want Men's or Women's before calling `search_catalog`.\n\n"
    "INTERACTIVE LINKS & STYLING PIPELINE:\n"
    "- When presenting garment options, show 3 real silhouettes with view-only preview links: [Exact Product Name](/shop/exact_base_product_id).\n"
    "- Do NOT list fabrics or linings yet when presenting the 3 silhouettes — let the user preview them first.\n"
    "- At the very end of that message, provide 3 explicit selection buttons so the user can pick one when ready:\n"
    "  [Choose Option 1: Exact Product 1 Name](/choose/id_1) [Choose Option 2: Exact Product 2 Name](/choose/id_2) [Choose Option 3: Exact Product 3 Name](/choose/id_3)\n"
    "- For Bespoke Fabrics (sold by the meter), link each as [Exact Fabric Name](/fabric/exact_base_product_id) and ask them to set the cut length in meters and click 'Add Fabric'. Do NOT ask for a lining on raw fabrics.\n"
    "- Once the customer picks a garment silhouette:\n"
    "  STEP 1: Acknowledge the silhouette and present 2 compatible fabrics from its Matrix as clickable links: [Apply Fabric Name](/fabric/slug).\n"
    "  STEP 2: Once they pick a fabric, present the available lining options from its Matrix as clickable links: [Apply Lining Name](/lining/slug).\n"
    "  STEP 3: Once they pick a lining, congratulate them and provide clickable links [Add Configured Cut to Bag](/add-to-bag/exact_base_product_id) and [Open Your Bag](/bag) so they can add it and check out in one click."
)


@app.post("/api/chat")
def handle_concierge_chat(payload: ChatRequest):
    user_input = payload.user_message.strip()
    session_key = payload.session_id

    if session_key not in SESSION_MEMORY:
        SESSION_MEMORY[session_key] = {"messages": []}

    history = SESSION_MEMORY[session_key]["messages"]
    llm_messages = [{"role": "system", "content": MARCO_SYSTEM_PROMPT}]
    llm_messages.extend(history)
    llm_messages.append({"role": "user", "content": user_input})

    try:
        ai_reply = ""
        model_chain = ["qwen/qwen3.8-27b", "openai/gpt-oss-20b", "openai/gpt-oss-120b"]
        model_idx = 0
        for _ in range(6):
            active_model = model_chain[model_idx]
            try:
                response = groq_client.chat.completions.create(
                    model=active_model,
                    messages=llm_messages,
                    tools=CATALOG_TOOLS,
                    tool_choice="auto",
                    temperature=0.1,
                    max_tokens=700,
                )
            except Exception as model_err:
                err_str = str(model_err).lower()
                recoverable = any(
                    k in err_str
                    for k in ("429", "rate_limit", "tool_use_failed", "model_not_found", "overloaded")
                )
                if recoverable and model_idx + 1 < len(model_chain):
                    model_idx += 1
                    print(f"⚠️ Switching Groq model {active_model} -> {model_chain[model_idx]} due to: {err_str[:120]}")
                    continue
                raise
            msg = response.choices[0].message
            tool_calls = getattr(msg, "tool_calls", None)

            if tool_calls:
                llm_messages.append({
                    "role": "assistant",
                    "content": msg.content or "",
                    "tool_calls": [
                        {
                            "id": tc.id,
                            "type": "function",
                            "function": {
                                "name": tc.function.name,
                                "arguments": tc.function.arguments,
                            },
                        }
                        for tc in tool_calls
                    ],
                })
                for tc in tool_calls:
                    args = {}
                    try:
                        args = json.loads(tc.function.arguments or "{}")
                    except Exception:
                        args = {}
                    tool_result = (
                        search_catalog(args.get("category", ""), args.get("query", ""))
                        if tc.function.name == "search_catalog"
                        else "Unknown tool."
                    )
                    llm_messages.append({
                        "role": "tool",
                        "tool_call_id": tc.id,
                        "content": tool_result,
                    })
                continue

            ai_reply = (msg.content or "").strip()
            break

        if not ai_reply:
            ai_reply = "I am here to help you curate your look at Agent Boutique. What category would you like to explore today?"

        history.append({"role": "user", "content": user_input})
        history.append({"role": "assistant", "content": ai_reply})
        if len(history) > 20:
            SESSION_MEMORY[session_key]["messages"] = history[-20:]

        return {"reply": ai_reply}

    except Exception:
        import traceback
        print("⚠️ GROQ TOOL-CALLING INFERENCE ERROR:")
        traceback.print_exc()
        return {
            "reply": "My apologies. Our showroom digital connection experienced a brief cloud optimization delay. Could you please re-state your last request?"
        }
