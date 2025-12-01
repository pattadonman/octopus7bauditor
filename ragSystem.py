from llama_cpp import Llama
from neo4j import GraphDatabase
import math
import os

# path to bge m3 q8
model_path_rag = r"C:\octopus7BOpenThaiAuditor2\model\openthaigpt\bge-m3-Q8_0.gguf"

# path to llama3.2 typhoon2 3b q4_k_m
model_path_answer = r"C:\octopus7BOpenThaiAuditor2\model\openthaigpt\llama3.2-typhoon2-3b.Q4_K_M.gguf"


# -----------------------
# 1) ตั้งค่า Neo4j
# -----------------------
uri = "neo4j://127.0.0.1:7687"
user = "neo4j"
password = "M@sci10352"  # แนะนำย้ายไป env ในงานจริง
driver = GraphDatabase.driver(uri, auth=(user, password))


class ragSystem:
    def __init__(self, name):
        self.name = name

        # ✅ สร้าง Llama แค่ครั้งเดียวตอน init
        self.llm = Llama(
            model_path=model_path_rag,
            embedding=True,
            n_ctx=2048,
            n_threads=8
        )

        # ✅ answer model (typhoon2 3b)
        self.llm_answer = Llama(
            model_path=model_path_answer,
            embedding=False,
            n_ctx=2048,
            n_threads=8
        )

    def testSystem(self):
        print("testSystem")

    # embedding with bge m3 q8_0
    def embeddingBgeM3Q80(self, sentences):
        # ✅ รองรับทั้ง str และ list[str]
        # และแก้บั๊ก embed(list) ด้วยการทำทีละประโยค
        if isinstance(sentences, str):
            sentences = [sentences]

        embs = [self.llm.embed(s) for s in sentences]  # ทีละตัว ไม่ชน seq_id
        return embs  # list of vectors

    # check connect neo4j
    def check_connection(self):
        try:
            driver.verify_connectivity()
            print("✅ Connectivity OK")
        except Exception as e:
            print("❌ Connectivity FAILED:", e)

    # cosine similarity
    def cosine_sim(self, a, b):
        dot = 0.0
        na = 0.0
        nb = 0.0
        for x, y in zip(a, b):
            dot += x * y
            na += x * x
            nb += y * y
        denom = math.sqrt(na) * math.sqrt(nb) + 1e-8
        return dot / denom

    def findNodeGraphDb(self, sentences):
        # ✅ ได้ embedding ของ query
        query_embs = self.embeddingBgeM3Q80(sentences)
        query_vec = query_embs[0]  # ใช้เวกเตอร์ตัวแรก (เพราะเราค้นทีละชุด)

        cypher = """
        MATCH (n)
        WHERE n.embedding IS NOT NULL
        RETURN
        elementId(n) AS nodeId,
        labels(n)    AS labels,
        n.context    AS context,
        n.text       AS text,
        n.clause     AS clause,
        n.embedding  AS embedding
        """
        #=============test========================
        # top_k = 30
        # ans = ""
        top_k = 5
        scored = []

        with driver.session() as session:
            result = session.run(cypher)
            for record in result:
                emb = record["embedding"]  # ควรเป็น list[float] จาก Neo4j
                score = self.cosine_sim(query_vec, emb)

                scored.append({
                    "nodeId":  record["nodeId"],
                    "labels":  record["labels"],
                    "context": record["context"],
                    "text":    record.get("text"),
                    "clause":  record.get("clause"),
                    "score":   score,
                })

        #✅ sort และเอา top_k
        scored.sort(key=lambda x: x["score"], reverse=True)

        for r in scored[:top_k]:
        # for r in scored[:top_k_test]:
            print("nodeId:", r["nodeId"])
            print("score :", r["score"])
            print("labels:", r["labels"])
            print("context:", (r["context"] or "")[:200], "...")
            
            text = r.get("text")

            if text:
                print("text:", text[:300], "..." if len(text) > 300 else "")

            clause = r.get("clause")
            if clause:
                print("clause:", clause)

            print("-" * 60)

            #test
            # ans = text
        return scored
        # return scored[:top_k]
    
    def get_top_context_str(self, scored):
        """
        รับ scored (list[dict]) จาก findNodeGraphDb
        แล้วคืน context ของตัวที่ score สูงสุดเป็น str
        """
        if not scored:  # กรณี list ว่าง
            return ""

        top_item = max(scored, key=lambda x: x.get("score", float("-inf")))
        top_context = top_item.get("context") or ""  # กัน None

        return str(top_context)


    # def selectRightRefer(self,question,referList):

    def choose_best_reference(self, question, scored, top_k=5):
            """
            ให้ llama answer model เลือก refer ที่ตรงคำถาม auditor มากที่สุด
            return เป็น dict ของ node ที่เลือก
            """
            if not scored:
                return None

            candidates = scored[:top_k]

            # ทำตัวเลือกให้อ่านง่าย
            options_text = []
            for i, c in enumerate(candidates, 1):
                clause = c.get("clause", "")
                text = (c.get("text") or "").strip().replace("\n", " ")
                context = (c.get("context") or "").strip().replace("\n", " ")

                options_text.append(
                    f"[{i}] clause: {clause}\n"
                    f"text: {text}\n"
                    f"context: {context}\n"
                )

            options_block = "\n".join(options_text)

            prompt = f"""
    You are an ISO auditor assistant.
    Task: choose the ONE best reference that answers the auditor question.

    Auditor question:
    {question}

    Candidate references:
    {options_block}

    Instructions:
    - Pick only ONE candidate that most directly addresses the question.
    - Output ONLY the candidate number in this exact format:
    ANSWER: <number>
    - Do not explain anything else.
    """

            out = self.llm_answer(
                prompt,
                max_tokens=20,
                temperature=0.0,   # deterministic
                top_p=1.0,
                stop=["\n\n"]
            )

            answer_text = out["choices"][0]["text"].strip()

            # parse "ANSWER: n"
            picked_idx = None
            if "ANSWER:" in answer_text:
                try:
                    picked_idx = int(answer_text.split("ANSWER:")[1].strip())
                except:
                    picked_idx = None

            # fallback ถ้า parse ไม่ได้ → ใช้ตัวบนสุด
            if picked_idx is None or not (1 <= picked_idx <= len(candidates)):
                picked_idx = 1

            return candidates[picked_idx - 1]
    
    def get_best_refer_for_auditor(self, question, top_k=5):
        scored = self.findNodeGraphDb(question)

        #====================test==========================
        # print("==============scored=================")
        # print(scored)
        # print("===============================")


        best = self.choose_best_reference(question, scored, top_k=top_k)

        if best is None:
            return ""

        # คุณอยากให้ output เป็นอะไร เลือกได้:
        # ตัวอย่าง: คืน clause + text
        clause = best.get("clause", "")
        text = best.get("text", "")
        nodeId = best.get("nodeId", "")

        refer_str = f"clause: {clause}\nnodeId: {nodeId}\ntext: {text}"
        return refer_str