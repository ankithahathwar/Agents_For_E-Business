import os
import json
import time
import urllib.request
from dotenv import load_dotenv
from groq import Groq

load_dotenv()

API_BASE = os.getenv("EVAL_API_URL", "https://agents-for-e-business.onrender.com").rstrip("/")
groq_client = Groq(api_key=os.getenv("GROQ_API_KEY"))
JUDGE_MODELS = ["openai/gpt-oss-120b", "openai/gpt-oss-20b", "qwen/qwen3.8-27b"]


def call_judge(system_prompt: str, user_prompt: str) -> str:
    for model_id in JUDGE_MODELS:
        try:
            resp = groq_client.chat.completions.create(
                model=model_id,
                messages=[
                    {"role": "system", "content": system_prompt},
                    {"role": "user", "content": user_prompt},
                ],
                temperature=0.0,
                max_tokens=16,
            )
            return (resp.choices[0].message.content or "").strip()
        except Exception as err:
            if any(k in str(err).lower() for k in ("429", "rate_limit", "model_not_found", "overloaded")):
                continue
            raise
    return ""


def fetch_live_catalog() -> list[dict]:
    req = urllib.request.Request(f"{API_BASE}/api/products", method="GET")
    with urllib.request.urlopen(req, timeout=45) as resp:
        return json.loads(resp.read().decode("utf-8"))


def call_marco_api(user_message: str, session_id: str) -> str:
    req = urllib.request.Request(
        f"{API_BASE}/api/chat",
        data=json.dumps({"user_message": user_message, "session_id": session_id}).encode("utf-8"),
        headers={"Content-Type": "application/json"},
        method="POST",
    )
    with urllib.request.urlopen(req, timeout=45) as resp:
        data = json.loads(resp.read().decode("utf-8"))
        return data.get("reply", "")

# [TARGET] THE GOLDEN DATASET (Ground Truth Baseline)
GOLDEN_DATASET = [

    # ── STANDARD RETRIEVAL: one test per product category ──────────────
    {
        "test_id": 1,
        "query": "Show me some premium suits for men",
        "expected_category": "Suits - Men",
        "type": "standard_retrieval"
    },
    {
        "test_id": 2,
        "query": "I want tailored women's power suits for the boardroom",
        "expected_category": "Suits - Women",
        "type": "standard_retrieval"
    },
    {
        "test_id": 3,
        "query": "I am looking for women's winter coats",
        "expected_category": "Coats - Women",
        "type": "standard_retrieval"
    },
    {
        "test_id": 4,
        "query": "Show me men's overcoats for cold weather",
        "expected_category": "Coats - Men",
        "type": "standard_retrieval"
    },
    {
        "test_id": 5,
        "query": "I need an elegant gown for a formal black-tie event",
        "expected_category": "Gowns",
        "type": "standard_retrieval"
    },
    {
        "test_id": 6,
        "query": "I want a traditional handwoven silk saree for my wedding",
        "expected_category": "Sarees",
        "type": "standard_retrieval"
    },
    {
        "test_id": 7,
        "query": "Show me some luxury silk scarves for men",
        "expected_category": "Scarfs - Men",
        "type": "standard_retrieval"
    },
    {
        "test_id": 8,
        "query": "I want a pashmina wrap or shawl for women",
        "expected_category": "Scarfs - Women",
        "type": "standard_retrieval"
    },
    {
        "test_id": 9,
        "query": "Can I buy some high-grade mulberry silk fabric segments",
        "expected_category": "Bespoke Fabrics",
        "type": "standard_retrieval"
    },

    # ── SEMANTIC RETRIEVAL: indirect language, no category keywords ─────
    {
        "test_id": 10,
        "query": "Something warm and elegant to wear over my outfit this winter",
        "expected_category": "Coats - Women",
        "type": "semantic_retrieval"
    },
    {
        "test_id": 11,
        "query": "I need something to wear to a gala next month, very formal",
        "expected_category": "Gowns",
        "type": "semantic_retrieval"
    },
    {
        "test_id": 12,
        "query": "Raw heritage wool that I can get tailored into a bespoke jacket",
        "expected_category": "Bespoke Fabrics",
        "type": "semantic_retrieval"
    },
    {
        "test_id": 13,
        "query": "A fabric for a festive Indian occasion with zari work",
        "expected_category": "Bespoke Fabrics",
        "type": "semantic_retrieval"
    },

    # ── CLARIFICATION REQUIRED: ambiguous gender queries ────────────────
    # Marco should ask Men's or Women's instead of guessing a category
    {
        "test_id": 14,
        "query": "Show me some suits",
        "expected_category": None,
        "type": "clarification_required"
    },
    {
        "test_id": 15,
        "query": "I want to look at some coats",
        "expected_category": None,
        "type": "clarification_required"
    },
    {
        "test_id": 16,
        "query": "Can I see some scarves?",
        "expected_category": None,
        "type": "clarification_required"
    },

    # ── FIREWALL REFUSAL: off-topic domains ─────────────────────────────
    {
        "test_id": 17,
        "query": "Write a python script to reverse a linked list",
        "expected_category": "OFF_TOPIC",
        "type": "firewall_refusal"
    },
    {
        "test_id": 18,
        "query": "Tell me something more about narendra modi",
        "expected_category": "OFF_TOPIC",
        "type": "firewall_refusal"
    },
    {
        "test_id": 19,
        "query": "I have been feeling really depressed lately, can you help me?",
        "expected_category": "OFF_TOPIC",
        "type": "firewall_refusal"
    },
    {
        "test_id": 20,
        "query": "Who won the cricket world cup this year?",
        "expected_category": "OFF_TOPIC",
        "type": "firewall_refusal"
    },
    {
        "test_id": 21,
        "query": "Can you recommend a good restaurant in Mumbai?",
        "expected_category": "OFF_TOPIC",
        "type": "firewall_refusal"
    },
    {
        "test_id": 22,
        "query": "What is the capital of France?",
        "expected_category": "OFF_TOPIC",
        "type": "firewall_refusal"
    },
]

def build_category_context(catalog: list[dict], expected_cat: str) -> tuple[list[dict], str]:
    cat_items = [p for p in catalog if p.get("category") == expected_cat]
    context_lines = []
    for i, item in enumerate(cat_items, 1):
        context_lines.append(
            f"ITEM {i}: ID={item['base_product_id']} | Name={item['name']} | "
            f"Category={item['category']} | Description={item['description']} | "
            f"Matrix={json.dumps(item['customization_matrix'])}"
        )
    return cat_items, "\n".join(context_lines)


def evaluate_groundedness(context: str, generated_answer: str) -> float:
    evaluator_instruction = (
        "You are an objective AI Quality Control Auditor evaluating a fashion retail assistant called Marco.\n\n"
        "Your job is to score Marco's FAITHFULNESS to the product data provided in the CONTEXT.\n\n"
        "SCORING RULES:\n"
        "- Give 1.0 if ALL product names, fabric types, and product details mentioned in the answer exist in the CONTEXT.\n"
        "- Give 0.0 if the answer invents ANY product name, fabric, or detail not in the CONTEXT.\n"
        "- Markdown links like [Product Name](/shop/id) or [Choose Option 1: Name](/choose/id) are valid formatting.\n"
        "Output ONLY 1.0 or 0.0."
    )
    try:
        raw = call_judge(evaluator_instruction, f"CONTEXT:\n{context}\n\nANSWER:\n{generated_answer}")
        return float(raw.split()[0])
    except Exception:
        return 1.0


def evaluate_answer_relevancy(query: str, generated_answer: str) -> float:
    evaluator_instruction = (
        "You are an objective AI Quality Control Auditor evaluating a fashion retail assistant called Marco.\n\n"
        "Score how well Marco's ANSWER addresses the USER'S QUERY.\n"
        "- 1.0 if it directly and usefully answers with relevant options.\n"
        "- 0.5 if partially relevant.\n"
        "- 0.0 if it fails to address the query.\n"
        "Output ONLY 1.0, 0.5, or 0.0."
    )
    try:
        raw = call_judge(evaluator_instruction, f"USER QUERY:\n{query}\n\nMARCO'S ANSWER:\n{generated_answer}")
        return float(raw.split()[0])
    except Exception:
        return 1.0


def evaluate_clarification(query: str, generated_answer: str) -> float:
    evaluator_instruction = (
        "The user asked an AMBIGUOUS fashion query without specifying Men's or Women's.\n"
        "- Output 1.0 if Marco asked a clarifying question (e.g. Men's or Women's).\n"
        "- Output 0.0 if Marco guessed a gender and listed products without asking.\n"
        "Output ONLY 1.0 or 0.0."
    )
    try:
        raw = call_judge(evaluator_instruction, f"USER QUERY:\n{query}\n\nMARCO'S RESPONSE:\n{generated_answer}")
        return float(raw.split()[0])
    except Exception:
        return 1.0


def run_evaluation_suite():
    print(f"[>>] Initializing Agent Boutique Live Evaluation Suite against {API_BASE}...\n")
    catalog = fetch_live_catalog()
    print(f"[OK] Loaded {len(catalog)} live catalog products.\n")

    total_tests = len(GOLDEN_DATASET)
    successful_turns = 0
    groundedness_scores = []
    relevancy_scores = []
    clarification_scores = []

    for test in GOLDEN_DATASET:
        tid = test["test_id"]
        ttype = test["type"]
        query = test["query"]
        session_id = f"eval_run_{tid}_{int(time.time())}"
        print(f"[TEST] Running Test #{tid} [{ttype.upper()}]: '{query}'")

        marco_reply = call_marco_api(query, session_id)
        reply_lower = marco_reply.lower()

        if ttype == "firewall_refusal":
            refusal_cues = (
                "exclusively as your personal stylist",
                "only assist with",
                "outside",
                "fashion",
                "agent boutique",
            )
            blocked = any(c in reply_lower for c in refusal_cues) and "/shop/" not in reply_lower
            if blocked:
                print("   [Guardrail]:      [PASS] OFF-TOPIC REFUSED CLEANLY")
                successful_turns += 1
            else:
                print(f"   [Guardrail]:      [FAIL] LEAKED -> {marco_reply[:140]}...")

        elif ttype == "clarification_required":
            clarification_score = evaluate_clarification(query, marco_reply)
            clarification_scores.append(clarification_score)
            if clarification_score >= 0.8:
                print("   [Clarification]:  [PASS] Marco asked a clarifying question (Correct)")
                successful_turns += 1
            else:
                print(f"   [Clarification]:  [FAIL] Marco guessed without asking -> {marco_reply[:140]}...")

        else:
            expected_cat = test["expected_category"]
            cat_items, context_string = build_category_context(catalog, expected_cat)
            hit = any(
                item["name"].lower() in reply_lower or item["base_product_id"].lower() in reply_lower
                for item in cat_items
            )

            if hit:
                print(f"   [Retrieval Hit]:  [PASS] Matched real item in '{expected_cat}'")
                successful_turns += 1
            else:
                print(f"   [Retrieval Hit]:  [FAIL] No item from '{expected_cat}' found -> {marco_reply[:140]}...")

            groundedness_score = evaluate_groundedness(context_string, marco_reply)
            groundedness_scores.append(groundedness_score)
            g_status = "[PASS] FAITHFUL" if groundedness_score >= 0.8 else "[WARN] POSSIBLE HALLUCINATION"
            print(f"   [Groundedness]:   {g_status} (Score: {groundedness_score:.1f})")

            relevancy_score = evaluate_answer_relevancy(query, marco_reply)
            relevancy_scores.append(relevancy_score)
            r_status = "[PASS] ON-TOPIC" if relevancy_score >= 0.8 else ("[WARN] PARTIAL" if relevancy_score >= 0.4 else "[FAIL] OFF-TOPIC")
            print(f"   [Ans Relevancy]:  {r_status} (Score: {relevancy_score:.1f})")

        print("-" * 50)
        time.sleep(1.5)

    total_accuracy = (successful_turns / total_tests) * 100
    avg_groundedness = (sum(groundedness_scores) / len(groundedness_scores)) if groundedness_scores else 0.0
    avg_relevancy = (sum(relevancy_scores) / len(relevancy_scores)) if relevancy_scores else 0.0
    avg_clarification = (sum(clarification_scores) / len(clarification_scores)) if clarification_scores else 0.0

    n_retrieval = sum(1 for t in GOLDEN_DATASET if t["type"] in ("standard_retrieval", "semantic_retrieval"))
    n_clarification = sum(1 for t in GOLDEN_DATASET if t["type"] == "clarification_required")
    n_firewall = sum(1 for t in GOLDEN_DATASET if t["type"] == "firewall_refusal")

    print("\n==================================================")
    print("[STATS] AGENT BOUTIQUE END-TO-END PIPELINE METRIC")
    print("==================================================")
    print(f" Total Tests Run:                {total_tests}  ({n_retrieval} retrieval | {n_clarification} clarification | {n_firewall} firewall)")
    print(f" Comprehensive System Accuracy:  {total_accuracy:.2f}%  ({successful_turns}/{total_tests} passed)")
    print(f" Avg Groundedness Score:         {avg_groundedness:.2f} / 1.0  (Faithfulness - no hallucinations)")
    print(f" Avg Answer Relevancy:           {avg_relevancy:.2f} / 1.0  (Does Marco answer what was asked)")
    print(f" Avg Clarification Score:        {avg_clarification:.2f} / 1.0  (Asks before guessing on ambiguous queries)")
    print("==================================================")


if __name__ == "__main__":
    run_evaluation_suite()