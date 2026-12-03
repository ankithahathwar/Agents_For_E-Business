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
# ROUTE 3: MASTER UNION CONCIERGE ASSISTANT LAYER (Marco)
# =====================================================================
# =====================================================================
# ROUTE 3: MASTER UNION CONCIERGE ASSISTANT LAYER (Marco)
# =====================================================================
# =====================================================================
# ROUTE 3: MASTER UNION CONCIERGE ASSISTANT LAYER (Marco) - HARDENED
# =====================================================================
def classify_user_intent(user_message: str, recent_messages: list | None = None) -> str:
    """Evaluates whether the incoming text belongs in our retail store or is completely off-topic."""
    msg_lower = user_message.lower().strip()
    # If the user is already in an active shopping session and sends a short follow-up/selection, allow it directly
    if recent_messages and len(recent_messages) > 0:
        follow_up_cues = [
            "first", "second", "third", "fourth", "1st", "2nd", "3rd", "4th",
            "one", "this", "that", "yes", "yeah", "yep", "ig", "apply", "select",
            "choose", "pick", "prefer", "view", "browse", "show",
            "men", "mens", "women", "womens", "woman", "lady", "ladies", "both",
            "dress", "dresses", "wedding", "bridal", "outfit", "attire",
            "silk", "wool", "cashmere", "linen", "velvet", "cotton", "satin",
            "lining", "saree", "gown", "suit", "coat", "scarf", "fabric"
        ]
        if any(cue in msg_lower for cue in follow_up_cues):
            return "SHOPPING"

    context_snippet = ""
    if recent_messages:
        last_turns = recent_messages[-4:]
        context_snippet = "\nRecent conversation:\n" + "\n".join(
            f"{m['role']}: {m['content'][:200]}" for m in last_turns
        )

    router_instruction = (
        "You are the absolute front-door traffic router for 'Agent Boutique'. "
        "Your sole task is to classify the user's input message into one of two strict categories:\n"
        "1. SHOPPING - If the user is greeting you, asking about clothes, suits, fabrics, linings, ordering items, selecting an option from the previous message, or requesting fashion curation.\n"
        "2. OFF_TOPIC - ONLY if the user is clearly asking about unrelated topics like general knowledge, music, celebrities, history, science, math, school homework, or coding scripts.\n"
        f"{context_snippet}\n\n"
        "CRITICAL: Output EXACTLY one word: 'SHOPPING' or 'OFF_TOPIC'."
    )
    
    try:
        response = groq_client.chat.completions.create(
            model="qwen/qwen3.8-27b",
            messages=[
                {"role": "system", "content": router_instruction},
                {"role": "user", "content": user_message}
            ],
            temperature=0.0,
            max_tokens=5 # Hard ceiling so it can't blabber
        )
        # pyrefly: ignore [missing-attribute]
        return response.choices[0].message.content.strip().upper()
    except Exception:
        # Safe fallback: if the router fails, assume shopping to let the conversation try to continue
        return "SHOPPING"


@app.post("/api/chat")
def handle_concierge_chat(payload: ChatRequest):
    user_input = payload.user_message
    session_key = payload.session_id
    recent_msgs = SESSION_MEMORY.get(session_key, {}).get("messages", [])

    # 🛑 1. FIREWALL GATEKEEPER CHECK (context-aware)
    intent = classify_user_intent(user_input, recent_msgs)
    if "OFF_TOP_IC" in intent or "OFF_TOPIC" in intent:
        return {
            "reply": "I am here exclusively as your personal stylist at Agent Boutique. Let's return to designing your premium apparel layers. What category can I help you map out today?"
        }
    
    # Initialize session memory securely with clean slot-state tracking
    if session_key not in SESSION_MEMORY:
        SESSION_MEMORY[session_key] = {
            "messages": [],
            "active_noun": None,     # Slots tracked independently
            "active_gender": None,   # Slots tracked independently
            "last_context_string": ""
        }
    
    user_msg_lower = user_input.lower().replace("'", "").replace("-", " ")
    
    # 🎯 2. SLOT-STATE EXTRACTION ENGINE (word-boundary safe so "women" never matches "men")
    has_women = bool(re.search(r'\b(women|womens|woman|lady|ladies)\b', user_msg_lower))
    has_men = bool(re.search(r'\b(men|mens|man|guy|guys|gents|gentleman|gentlemen)\b', user_msg_lower))
    has_both = bool(re.search(r'\bboth\b', user_msg_lower)) or (has_men and has_women)
    if has_both:
        has_women = False
        has_men = False
    
    # Update Gender Slot memory if detected
    if has_both:
        SESSION_MEMORY[session_key]["active_gender"] = "Both"
    elif has_women:
        SESSION_MEMORY[session_key]["active_gender"] = "Women"
    elif has_men:
        SESSION_MEMORY[session_key]["active_gender"] = "Men"

    # Also track whether a gender-split noun was explicitly mentioned THIS turn
    gender_split_noun_this_turn = False
    if "suit" in user_msg_lower:
        SESSION_MEMORY[session_key]["active_noun"] = "Suits"
        gender_split_noun_this_turn = True
    elif any(c in user_msg_lower for c in ["coat", "jacket", "blazer"]):
        SESSION_MEMORY[session_key]["active_noun"] = "Coats"
        gender_split_noun_this_turn = True
    elif any(s in user_msg_lower for s in ["scarf", "scarves"]):
        SESSION_MEMORY[session_key]["active_noun"] = "Scarfs"
        gender_split_noun_this_turn = True
    elif any(g in user_msg_lower for g in ["gown", "dress", "bridal"]):
        SESSION_MEMORY[session_key]["active_noun"] = "Gowns"
    elif "saree" in user_msg_lower or "sari" in user_msg_lower:
        SESSION_MEMORY[session_key]["active_noun"] = "Sarees"
    elif any(f in user_msg_lower for f in ["fabric", "material", "swatch", "cashmere", "silk", "wool", "linen", "velvet", "cotton", "satin", "chiffon", "tweed", "yardage", "meter"]):
        SESSION_MEMORY[session_key]["active_noun"] = "Bespoke Fabrics"

    # KEY FIX: Gender slot bleed prevention.
    # If the user is explicitly requesting a NEW gender-split category (suits/coats/scarves)
    # in this message but has NOT mentioned any gender keyword, clear the cached gender.
    if gender_split_noun_this_turn and not has_men and not has_women and not has_both:
        SESSION_MEMORY[session_key]["active_gender"] = None

    # Pull current resolved states from long-term memory
    current_noun = SESSION_MEMORY[session_key]["active_noun"]
    current_gender = SESSION_MEMORY[session_key]["active_gender"]

    inventory_context_string = ""
    is_ambiguous_turn = False

    # Context Persistence Check for Sequential Follow-ups
    has_cached_context = SESSION_MEMORY[session_key]["last_context_string"] != ""
    if has_cached_context:
        follow_up_tokens = [
            "3rd", "third", "1st", "first", "2nd", "second", "4th", "fourth", 
            "one", "it", "this", "that", "about", "describe", "yes", "no",
            "more", "some more", "top 10", "10", "ten", "list", "other", "others"
        ]
        is_conversational_follow_up = any(token in user_msg_lower for token in follow_up_tokens) and not has_women and not has_men and not any(n in user_msg_lower for n in ["suit", "coat", "jacket", "blazer", "scarf", "saree", "gown", "fabric", "material"])
    else:
        is_conversational_follow_up = False

  # 🔄 3. CONVERSATIONAL PIPELINE ROUTING
    # ✨ QUALITY FIX: Exclude "more" and "option" from freezing context, so requests for more choices hit the DB
    has_cached_context = SESSION_MEMORY[session_key]["last_context_string"] != ""
    if has_cached_context:
        follow_up_tokens = [
            "3rd", "third", "1st", "first", "2nd", "second", "4th", "fourth", 
            "one", "it", "this", "that", "about", "describe", "yes", "no", "ten"
        ]
        is_conversational_follow_up = any(token in user_msg_lower for token in follow_up_tokens) and not has_women and not has_men and not any(n in user_msg_lower for n in ["suit", "coat", "jacket", "blazer", "scarf", "saree", "gown", "fabric", "material", "more", "option", "options"])
    else:
        is_conversational_follow_up = False

    if is_conversational_follow_up:
        inventory_context_string = SESSION_MEMORY[session_key]["last_context_string"]
    else:
        # Resolve target database category strings based on slot combinations
        detected_category = None
        
        if current_noun:
            if current_noun in ["Gowns", "Sarees"]:
                detected_category = current_noun
            elif current_noun == "Bespoke Fabrics":
                # ✨ QUALITY FIX: Set to None! This forces fabrics to bypass strict category matching 
                # and lets the raw vector similarity search pull dynamically from across all fabric types.
                detected_category = None 
            elif current_gender == "Both":
                detected_category = None
            elif current_gender in ["Men", "Women"]:
                detected_category = f"{current_noun} - {current_gender}"
            else:
                is_ambiguous_turn = True
        elif current_gender in ["Men", "Women"]:
            # User already specified Men's or Women's without a specific noun yet — don't loop!
            detected_category = None
            is_ambiguous_turn = False
        elif any(w in user_msg_lower for w in ["hi", "hello", "hey", "help", "style", "curate", "recommend", "suggest"]):
            detected_category = None
            is_ambiguous_turn = False
        else:
            is_ambiguous_turn = True

        # 🗄️ 4. SAFE-FAIL ZONE A: Database & Vector Extraction Layer
        if is_ambiguous_turn:
            inventory_context_string = (
                "CRITICAL ERROR CONTEXT: The customer requested apparel items but has not explicitly "
                "clarified whether they are looking for the Men's or Women's collection. Do NOT display or "
                "invent any inventory products yet. You must warmly and professionally ask the customer "
                "to clarify which gender collection they want to explore today before proceeding."
            )
            SESSION_MEMORY[session_key]["active_gender"] = None
        else:
            if not detected_category and any(t in user_msg_lower for t in ["more", "less", "other", "10", "top"]):
                current_noun = SESSION_MEMORY[session_key].get("active_noun")
                current_gender = SESSION_MEMORY[session_key].get("active_gender")
                if current_noun in ["Gowns", "Sarees"]:
                    detected_category = current_noun
                elif current_noun and current_gender and current_noun != "Bespoke Fabrics":
                    detected_category = f"{current_noun} - {current_gender}"

            try:
                query_vector = None
                try:
                    query_vector = get_gemini_embedding(user_input)
                except Exception as embed_err:
                    print(f"⚠️ Gemini embedding unavailable ({embed_err}); using PostgreSQL keyword/category fallback.")

                conn = get_db_connection()
                cursor = conn.cursor()
                db_matches = []

                if query_vector is not None:
                    if detected_category:
                        search_query = """
                        SELECT p.base_product_id, p.name, p.category, p.description, p.customization_matrix
                        FROM catalog_embeddings c
                        JOIN products p ON c.base_product_id = p.base_product_id
                        WHERE p.category = %s
                        ORDER BY c.embedding <=> %s::vector
                        LIMIT 10;
                        """
                        cursor.execute(search_query, (detected_category, query_vector))
                        db_matches = cursor.fetchall()
                    else:
                        # ✨ This un-filtered vector path will execute for fabrics and surface real items naturally
                        search_query = """
                        SELECT p.base_product_id, p.name, p.category, p.description, p.customization_matrix
                        FROM catalog_embeddings c
                        JOIN products p ON c.base_product_id = p.base_product_id
                        ORDER BY c.embedding <=> %s::vector
                        LIMIT 10;
                        """
                        cursor.execute(search_query, (query_vector,))
                        db_matches = cursor.fetchall()
                else:
                    # Direct SQL fallback when Gemini embeddings are geo-blocked or unavailable
                    if detected_category:
                        cursor.execute(
                            "SELECT base_product_id, name, category, description, customization_matrix FROM products WHERE category = %s LIMIT 10;",
                            (detected_category,)
                        )
                    elif current_noun == "Bespoke Fabrics":
                        cursor.execute(
                            "SELECT base_product_id, name, category, description, customization_matrix FROM products WHERE category = 'Bespoke Fabrics' LIMIT 10;"
                        )
                    elif current_noun:
                        cursor.execute(
                            "SELECT base_product_id, name, category, description, customization_matrix FROM products WHERE category ILIKE %s LIMIT 10;",
                            (f"%{current_noun}%",)
                        )
                    elif current_gender in ["Men", "Women"]:
                        cursor.execute(
                            "SELECT base_product_id, name, category, description, customization_matrix FROM products WHERE category ILIKE %s LIMIT 10;",
                            (f"% - {current_gender}%",)
                        )
                    else:
                        cursor.execute(
                            "SELECT base_product_id, name, category, description, customization_matrix FROM products LIMIT 10;"
                        )
                    db_matches = cursor.fetchall()
                    
                cursor.close()
                conn.close()
                
                inventory_context_string = ""
                if not db_matches:
                    inventory_context_string = "No active products matching this specification sheet are currently loaded."
                else:
                    for index, item in enumerate(db_matches, 1):
                        inventory_context_string += (
                            # pyrefly: ignore [bad-index]
                            f"ITEM {index}:\nID: {item['base_product_id']}\nName: {item['name']}\nCategory: {item['category']}\nDescription: {item['description']}\nMatrix: {json.dumps(item['customization_matrix'])}\n----------------------------------------\n"
                        )
                
                SESSION_MEMORY[session_key]["last_context_string"] = inventory_context_string
                
            except Exception as db_err:
                import traceback
                print("⚠️ DATABASE OR EMBEDDING HICCUP DETECTED:")
                traceback.print_exc()
                inventory_context_string = SESSION_MEMORY[session_key]["last_context_string"] or "Showroom catalog connection is running slowly."

    # GUARANTEED CLARIFICATION BYPASS: For ambiguous gender queries, return directly from Python.
    # The LLM (llama-3.1-8b) can hallucinate products when it has long conversation history,
    # ignoring the CRITICAL ERROR CONTEXT instruction. A direct Python return is 100% reliable.
    if is_ambiguous_turn:
        noun_display = current_noun.lower() if current_noun else "apparel"
        clarification_reply = (
            f"Certainly! Before I curate the right selection for you, may I ask \u2014 "
            f"are you looking for our Men\u2019s or Women\u2019s {noun_display}? "
            f"We carry both collections in our vault and I want to make sure I present exactly the right range for you."
        )
        SESSION_MEMORY[session_key]["messages"].append({"role": "user", "content": user_input})
        SESSION_MEMORY[session_key]["messages"].append({"role": "assistant", "content": clarification_reply})
        if len(SESSION_MEMORY[session_key]["messages"]) > 20:
            SESSION_MEMORY[session_key]["messages"] = SESSION_MEMORY[session_key]["messages"][-20:]
        return {"reply": clarification_reply}

    # 5. SAFE-FAIL ZONE B: Large Language Model Inference Completion Layer
    try:
        system_instruction = (
            "You are Marco, an elite, highly persuasive human fashion consultant, salesman, and structured bespoke stylist for 'Agent Boutique'.\n"
            "Your tone must be warm, sophisticated, conversational, and direct. Your layout presentation must be immaculate, avoiding overwhelming walls of text or raw asterisks '**'.\n\n"
            
            "⛔ ABSOLUTE CONTEXT PROTECTION & SCOPE GUARDRAILS:\n"
            "0. STRICT OFF-TOPIC REFUSAL: You are operating strictly as a transactional retail showroom companion. You are NOT an encyclopedia, general assistant, or school tutor. "
            "If the user asks about ANYTHING unrelated to our specific store catalog styles, materials, or fashion curation (including but not limited to history essays, K-pop groups like BTS, celebrity gossip, science, math, or coding), you MUST flatly decline. "
            "Respond instantly with: 'I am here exclusively as your personal stylist at Agent Boutique. Let's return to designing your premium apparel layers. What category can I help you map out today?' "
            "NEVER break character, never answer the off-topic prompt, and NEVER offer alternative assistance such as saying 'I'd be happy to help you learn more about that music group'. If the user repeats the off-topic question, repeat your refusal verbatim.\n\n"
            
            "CRITICAL PROTOCOLS & CORE RULES:\n"
            "1. NO HALLUCINATIONS OR FILLERS: You are STRICTLY permitted to speak ONLY about the exact product items provided in the data context below. Never invent product names, variants, or designs. "
            "If the user requests a specific number of items (e.g., 'give me 10 coats') and there are fewer items provided in the data context below, you must explicitly state: 'I can present our current collection of premium styles from the vault today.' Print ONLY the real items listed in the context. Never invent placeholder entries to meet a numerical quota.\n"
            "2. NO FINANCIAL OR PAYMENT DISCUSSIONS: You have absolutely ZERO authority to handle checkout links, invoice calculations, pricing balances, or banking configurations. Never process or speak about payment links or transactions. "
            "Once a configuration is completed, explicitly instruct the user to hit the action buttons on the user interface to proceed manually.\n"
            "3. NO TECHNICAL JARGON: Never state raw weights or matrix keys. Translate specifications into sensory benefits.\n"
            "4. FORMATTING CLEANLINESS: Never wrap words, titles, options, or selections in double asterisks '**'. Present items using clean, simple line breaks with user-friendly text labels.\n"
            "5. HANDLING GENERIC/BROAD REQUESTS: If the user makes a broad query ('show me some gowns', 'what options are there'), introduce 3 distinct varieties from the context below using clean line breaks with clickable text links using format: [Style Name](/shop/id).\n"
            "6. SPECIAL PROTOCOL FOR FABRIC VAULT: If the active context contains independent raw materials (Bespoke Fabrics), confirm warmly that we proudly sell premium fabric lengths separately by the meter! Present each fabric as a clickable link using the ACTUAL name and ACTUAL ID from the context data. Link format: [THE_REAL_FABRIC_NAME](/fabric/THE_REAL_FABRIC_ID). Concrete example: if the context shows ID=fabric_mongolian_cashmere and Name=Grade-A Mongolian Brushed Cashmere, you write exactly: [Grade-A Mongolian Brushed Cashmere](/fabric/fabric_mongolian_cashmere). IMPORTANT: Always use the real product name from the data as the link text. NEVER write the words 'Fabric Name' or any placeholder as link text. CRITICAL FABRIC RULES: (a) Do NOT ask for a lining choice. (b) After presenting fabrics, ask the customer to confirm their required cut length in meters using the stepper on the fabric card. (c) Once they confirm length, instruct them to click 'Purchase Fabric Segment' to add to bag.\n"
            "7. THE SYSTEMATIC SALES DESIGN PIPELINE FOR APPAREL: Once the customer selects a specific apparel silhouette, lock into that style and proceed step-by-step:\n"
            "   - STEP 1: Acknowledge their selection elegantly and summarize the aesthetic value of that specific cut layout. Do not suggest fabrics or linings yet.\n"
            "   - STEP 2: Once confirmed, suggest exactly 2 compatible fabric choices from that specific item's matrix data using sensory language luxury descriptions. Present them as links: [Apply Fabric Name](/fabric/name-slug).\n"
            "   - STEP 3: Once they pick a fabric, present the available inner lining options from the matrix to complete the profile. Present them as links: [Apply Lining Description](/lining/slug). Once they select a lining, congratulate them and provide clickable links [Add Configured Cut to Bag](/add-to-bag) and [Open Your Bag](/bag) so they can add and view their bespoke order in one click.\n"
            "8. INTERACTIVE ACTIONS: Frame options as clean clickable markdown text links that point strictly to our internal app paths using the formats mapped out in the rules above.\n\n"
            "9. Do not entertain questions related to history, sceince, geography ,anything that is out of our website's database, required information about our products.\n"
            "10. No talks on life, mental health, suiside or every possible topic that comes outside the scope of our website and the products, redirect the user into something related to our website, giving a message that you are just there to assist them with fashion\n"
            f"CURRENT LIVE DATA WINDOW (TOP TRACKED INVENTORY MATCHES):\n"
            f"{inventory_context_string}"
        )
        
        groq_messages = [{"role": "system", "content": system_instruction}]
        for past_message in SESSION_MEMORY[session_key]["messages"]:
            groq_messages.append(past_message)
        groq_messages.append({"role": "user", "content": user_input})
        
        # pyrefly: ignore [no-matching-overload]
        groq_response = groq_client.chat.completions.create(
            model="qwen/qwen3.8-27b",
            messages=groq_messages,
            temperature=0.0
        )
        
        ai_reply = groq_response.choices[0].message.content
        
        SESSION_MEMORY[session_key]["messages"].append({"role": "user", "content": user_input})
        SESSION_MEMORY[session_key]["messages"].append({"role": "assistant", "content": ai_reply})
        
        if len(SESSION_MEMORY[session_key]["messages"]) > 20:
            SESSION_MEMORY[session_key]["messages"] = SESSION_MEMORY[session_key]["messages"][-20:]
            
        return {"reply": ai_reply}

    except Exception as api_err:
        import traceback
        print("⚠️ GROQ INFERENCE COMPLETION TIMEOUT OR OVERLOAD DETECTED:")
        traceback.print_exc()
        return {"reply": "My apologies. Our showroom digital connection experienced a brief cloud optimization delay. Could you please re-state your last request so I can map out your design parameters flawlessly?"}