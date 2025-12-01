
#===========================================================================================================================================

import ragSystem
import threading
import tkinter as tk
from tkinter import scrolledtext, messagebox
from llama_cpp import Llama
import re
import json

# ======== ปรับ path router 3B model check appropriate using RAG =========
MODEL_PATH_RAG_CHECK = r"C:\octopus7BOpenThaiAuditor2\model\openthaigpt\llama3.2-typhoon2-3b.Q4_K_M.gguf"
llm_rag = Llama(
    model_path=MODEL_PATH_RAG_CHECK,
    n_ctx=4096,
    n_threads=8,      # ถ้ามี 8 คอร์จริง
    n_batch=512,
    f16_kv=True,
    use_mmap=True,
    use_mlock=False,
    verbose=False,
)


# ====== ปรับ path โมเดลตรงนี้ ======
MODEL_PATH = r"C:\octopus7BOpenThaiAuditor2\model\openthaigpt\openthaigpt1.5-7b-instruct.Q4_K_M.gguf"

llm = Llama(
    model_path=MODEL_PATH,
    n_ctx=4096,
    n_threads=8,
    verbose=False,
)

messages = [
    {"role": "system", "content": "คุณคือผู้ช่วยภาษาไทยที่สุภาพและเป็นประโยชน์"}
]

root = tk.Tk()
# root.title("OpenThaiGPT 1.5 7B - Local Chat (llama.cpp)")
root.title("octopus 7B auditor")
root.geometry("900x650")

chat_box = scrolledtext.ScrolledText(root, wrap=tk.WORD, font=("Consolas", 12))
chat_box.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)
chat_box.insert(tk.END, "🦑 octopus พร้อมแล้ว พิมพ์ข้อความได้เลย\n\n")
# chat_box.insert(tk.END, "🤖  auditor เอ มีอะไรว่ามา รีบๆทำงานสิ \n\n")
chat_box.config(state=tk.DISABLED)

input_frame = tk.Frame(root)
input_frame.pack(fill=tk.X, padx=10, pady=8)

user_input = tk.Text(input_frame, height=3, font=("Consolas", 12))
user_input.pack(side=tk.LEFT, fill=tk.X, expand=True)

send_btn = tk.Button(input_frame, text="Send", width=10, font=("Consolas", 12))
send_btn.pack(side=tk.LEFT, padx=(8, 0))

clear_btn = tk.Button(input_frame, text="Clear", width=10, font=("Consolas", 12))
clear_btn.pack(side=tk.LEFT, padx=(8, 0))

status_var = tk.StringVar(value="Ready")
status_bar = tk.Label(root, textvariable=status_var, anchor="w")
status_bar.pack(fill=tk.X, padx=10, pady=(0, 8))

# cache with esay dict
_router_cache = {}



# ---------- helper UI ----------
def append_chat(text: str):
    chat_box.config(state=tk.NORMAL)
    chat_box.insert(tk.END, text)
    chat_box.see(tk.END)
    chat_box.config(state=tk.DISABLED)

def set_status(text: str):
    status_var.set(text)
    root.update_idletasks()


# ---------- right-click context menus ----------
def make_context_menu_for_text(widget: tk.Text, *, readonly=False):
    """
    readonly=True สำหรับ chat_box (ห้ามแก้ แต่ copy/select/clear ได้)
    readonly=False สำหรับ user_input (มี paste/cut)
    """
    menu = tk.Menu(root, tearoff=0)

    def do_copy():
        try:
            sel = widget.get(tk.SEL_FIRST, tk.SEL_LAST)
            root.clipboard_clear()
            root.clipboard_append(sel)
        except tk.TclError:
            pass  # ไม่มี selection

    def do_cut():
        if readonly:
            return
        try:
            sel = widget.get(tk.SEL_FIRST, tk.SEL_LAST)
            root.clipboard_clear()
            root.clipboard_append(sel)
            widget.delete(tk.SEL_FIRST, tk.SEL_LAST)
        except tk.TclError:
            pass

    def do_paste():
        if readonly:
            return
        try:
            widget.insert(tk.INSERT, root.clipboard_get())
        except tk.TclError:
            pass

    def do_select_all():
        widget.tag_add(tk.SEL, "1.0", tk.END)
        widget.mark_set(tk.INSERT, "1.0")
        widget.see(tk.INSERT)

    def do_clear():
        if readonly:
            # chat_box เป็น readonly ต้องเปิดชั่วคราว
            widget.config(state=tk.NORMAL)
            widget.delete("1.0", tk.END)
            widget.config(state=tk.DISABLED)
        else:
            widget.delete("1.0", tk.END)

    # ใส่เมนู
    menu.add_command(label="Copy", command=do_copy)
    if not readonly:
        menu.add_command(label="Cut", command=do_cut)
        menu.add_command(label="Paste", command=do_paste)
    menu.add_separator()
    menu.add_command(label="Select All", command=do_select_all)
    menu.add_command(label="Clear", command=do_clear)

    def show_menu(event):
        # เปิด/ปิดรายการตามสภาวะ selection / readonly
        try:
            widget.get(tk.SEL_FIRST, tk.SEL_LAST)
            has_sel = True
        except tk.TclError:
            has_sel = False

        menu.entryconfig("Copy", state=("normal" if has_sel else "disabled"))
        if not readonly:
            menu.entryconfig("Cut", state=("normal" if has_sel else "disabled"))
            # Paste เปิดเสมอถ้ามี clipboard
            try:
                root.clipboard_get()
                menu.entryconfig("Paste", state="normal")
            except tk.TclError:
                menu.entryconfig("Paste", state="disabled")

        menu.tk_popup(event.x_root, event.y_root)

    widget.bind("<Button-3>", show_menu)  # right click (Windows/Linux)
    widget.bind("<Control-Button-1>", show_menu)  # เผื่อ mac trackpad



# ---------- actions ----------
def on_clear():
    global messages
    messages = [{"role": "system", "content": "คุณคือผู้ช่วยภาษาไทยที่สุภาพและเป็นประโยชน์"}]
    chat_box.config(state=tk.NORMAL)
    chat_box.delete("1.0", tk.END)
    chat_box.insert(tk.END, "🧹 ล้างประวัติแล้ว เริ่มคุยใหม่ได้เลย\n\n")
    chat_box.config(state=tk.DISABLED)

# def generate_reply():
#     try:
#         set_status("Generating...")

#         stream = llm.create_chat_completion(
#             messages=messages,
#             temperature=0.7,
#             top_p=0.9,
#             max_tokens=512,
#             stream=True
#         )

#         assistant_text = ""
#         for chunk in stream:
#             delta = chunk["choices"][0]["delta"]
#             if "content" in delta:
#                 token = delta["content"]
#                 assistant_text += token
#                 root.after(0, append_chat, token)

#         messages.append({"role": "assistant", "content": assistant_text})
#         root.after(0, append_chat, "\n\n")
#         set_status("Ready")

#     except Exception as e:
#         set_status("Error")
#         root.after(0, messagebox.showerror, "Error", str(e))


def generate_reply_with_router(user_text: str):
    try:
        set_status("Routing/Generating...")

        # ====== ตัดสินใจเรียก RAG ไหม (ทำใน thread นี้) ======
        use_rag = need_rag_hybrid(user_text)

        # เตรียมข้อความ user ที่จะส่งให้โมเดล
        final_user_content = user_text

        if use_rag:
            # TODO: เรียก retriever จริงของคุณตรงนี้
            # contexts = retriever.search(user_text, top_k=5)
            # context_text = "\n\n".join([c.text for c in contexts])
            print("-----------------")
            print("use_rag")
            print("-----------------")


            # add new
            ragSystem1 = ragSystem.ragSystem("RAG")

            # ===test===
            # context_text = ragSystem1.findNodeGraphDb(user_text)
            # context_text = "The organization shall use suitable means to identify outputs when it is necessary to ensure theconformity of products and services."
            # context_text = ragSystem1.get_best_refer_for_auditor("The organization shall use suitable means to identify outputs when it is necessary to ensure the conformity of products and services.")

            context_text = ragSystem1.get_best_refer_for_auditor(user_text)

            print("--------context_text----------")
            print(context_text)
            print("------------------------------")

            # context_text = "(ตัวอย่าง) [RAG CONTEXT ที่ดึงมาได้...]"


            # final_user_content = (
            #     f"คำถาม: {user_text}\n\n"
            #     f"เอกสารอ้างอิง:\n{context_text}\n\n"
            #     f"โปรดตอบแบบ auditor เป็นข้อๆ"
            # )


            final_user_content = (
                f"คำถาม: {user_text}\n\n"
                f"เอกสารอ้างอิง:\n{context_text}\n\n"
                f"โปรดตอบแบบ auditor"
            )



            # แก้ messages[-1] ไม่ทันแล้ว เพราะเราจะ append ใหม่ใน thread นี้
            # (ปลอดภัยกว่า เพราะ main thread append ไปแล้วเฉพาะ user_text)
        
        # ====== append assistant header ทีหลัง ======
        root.after(0, append_chat, "🦑 Assistant: ")

        # เพิ่มข้อความ user (แบบที่อาจถูกยัด context แล้ว) เข้า history
        # แทนที่ข้อความ user เดิมใน history ตัวล่าสุด
        messages[-1] = {"role": "user", "content": final_user_content}

        # ====== เริ่ม generate จริง ======
        stream = llm.create_chat_completion(
            messages=messages,
            # temperature=0.7,
            temperature=0.1,
            top_p=0.9,
            max_tokens=512,
            stream=True
        )

        assistant_text = ""
        for chunk in stream:
            delta = chunk["choices"][0]["delta"]
            if "content" in delta:
                token = delta["content"]
                assistant_text += token
                root.after(0, append_chat, token)

        messages.append({"role": "assistant", "content": assistant_text})
        root.after(0, append_chat, "\n\n")
        set_status("Ready")

    except Exception as e:
        set_status("Error")
        root.after(0, messagebox.showerror, "Error", str(e))


# def on_send(event=None):
#     text = user_input.get("1.0", tk.END).strip()
#     if not text:
#         return

#     user_input.delete("1.0", tk.END)

#     # append_chat(f"👤 You: {text}\n🤖 Assistant: ")
#     append_chat(f"👤 You: {text}\n🦑 Assistant: ")
#     messages.append({"role": "user", "content": text})

#     t = threading.Thread(target=generate_reply, daemon=True)
#     t.start()

# def on_send(event=None):
#     text = user_input.get("1.0", tk.END).strip()
#     if not text:
#         return

#     user_input.delete("1.0", tk.END)
#     append_chat(f"👤 You: {text}\n🦑 Assistant: ")
#     messages.append({"role": "user", "content": text})

#     # ====== ตัดสินใจเรียก RAG ไหม ======
#     use_rag = need_rag_hybrid(text)

#     if use_rag:
#         # TODO: ตรงนี้คือจุดที่คุณจะเรียก retriever ของคุณ
#         # contexts = retriever.search(text, top_k=5)
#         # context_text = "\n\n".join([c.text for c in contexts])

#         context_text = "(ตัวอย่าง) [RAG CONTEXT ที่ดึงมาได้...]"

#         # ยัด context เข้าไปในข้อความ user แบบไม่ทำลายประวัติเดิม
#         messages[-1] = {
#             "role": "user",
#             "content": f"คำถาม: {text}\n\nเอกสารอ้างอิง:\n{context_text}\n\nโปรดตอบแบบ auditor เป็นข้อๆ"
#         }

#     t = threading.Thread(target=generate_reply, daemon=True)
#     t.start()

def on_send(event=None):
    text = user_input.get("1.0", tk.END).strip()
    if not text:
        return

    user_input.delete("1.0", tk.END)

    # ====== โชว์ข้อความ user ทันที ======
    append_chat(f"👤 You: {text}\n")
    root.update_idletasks()  # บังคับให้ UI วาดทันที

    # เก็บ history แบบ raw ก่อน
    messages.append({"role": "user", "content": text})

    # ====== งานหนักไปทำใน thread ======
    t = threading.Thread(target=generate_reply_with_router, args=(text,), daemon=True)
    t.start()



def on_enter_key(event):
    if event.state & 0x0001:  # Shift+Enter ขึ้นบรรทัดใหม่
        return
    on_send()
    return "break"


# rule based check Is ISO question
def need_rag_rule(text: str) -> bool:
    

    ISO_KEYWORDS_TH_EN = [
        # ===== Core audit terms =====
        "iso", "clause", "requirement", "audit", "internal audit", "external audit",
        "nc", "car", "ofi", "nonconformity", "corrective action",
        "evidence", "record", "documented information", "compliance", "gap",

        "ข้อกำหนด", "ข้อกำหนดมาตรฐาน", "มาตรฐาน", "การตรวจ", "ตรวจติดตาม",
        "ตรวจภายใน", "ตรวจภายนอก", "ผู้ตรวจ", "ออดิท",
        "ไม่สอดคล้อง", "ประเด็นไม่สอดคล้อง", "การแก้ไข", "การป้องกัน",
        "หลักฐาน", "บันทึก", "ความสอดคล้อง", "ช่องว่าง", "ความเสี่ยง",

        # ===== Document/system terms =====
        "เอกสารควบคุม", "การควบคุมเอกสาร", "สารสนเทศที่เป็นเอกสาร",
        "เอกสารระบบ", "คู่มือ", "manual", "procedure", "ระเบียบปฏิบัติ",
        "วิธีปฏิบัติงาน", "work instruction", "wi", "form", "แบบฟอร์ม",
        "revision", "rev", "effective date", "แจกจ่ายเอกสาร", "ทบทวนเอกสาร",

        "นโยบาย", "policy", "วัตถุประสงค์", "objective", "kpi", "ตัวชี้วัด",
        "บริบทองค์กร", "ผู้มีส่วนได้เสีย", "ความเสี่ยงและโอกาส",
        "competence", "การฝึกอบรม", "training", "การสื่อสาร",

        # ===== ISO 9001 =====
        "qms", "คุณภาพ", "ความพึงพอใจลูกค้า", "ข้อร้องเรียน",
        "qa", "qc", "การออกแบบและพัฒนา", "verification", "validation",
        "supplier evaluation", "ผู้ขาย", "ncr", "nonconforming output",
        "continual improvement", "ปรับปรุงอย่างต่อเนื่อง",

        # ===== ISO 14001 =====
        "ems", "สิ่งแวดล้อม", "aspect", "impact", "ประเด็นสิ่งแวดล้อม",
        "กฎหมายสิ่งแวดล้อม", "compliance obligation", "ของเสีย", "waste",
        "น้ำเสีย", "อากาศเสีย", "มลพิษ", "สารเคมี", "ภาวะฉุกเฉินสิ่งแวดล้อม",
        "life cycle",

        # ===== ISO 45001 =====
        "oh&s", "ohsms", "ความปลอดภัย", "อาชีวอนามัย",
        "hazard", "อันตราย", "risk assessment", "jha", "jsa",
        "incident", "accident", "near miss", "ppe",
        "ผู้รับเหมา", "contractor", "ภาวะฉุกเฉิน",

        # ===== ISO 27001 =====
        "isms", "ความมั่นคงปลอดภัยสารสนเทศ",
        "asset", "access control", "encryption", "backup",
        "incident", "breach", "classification", "soa",
        "business continuity", "supplier security", "cloud security"
    ]


    CLAUSE_PATTERN = re.compile(r"\b\d{1,2}\.\d{1,2}(\.\d{1,2})?\b")  # 7.5 / 7.5.3

    # ช่วยจับคำไทยที่ชอบเขียนติดกัน/เว้นวรรคไม่แน่นอน
    THISO_PATTERN = re.compile(
        r"(iso\s*\d+|ข้อกำหนด\s*iso|มาตรฐาน\s*iso|เอกสาร\s*ควบคุม|การควบคุม\s*เอกสาร)",
        re.IGNORECASE
    )

    DOC_CODE_PATTERN = re.compile(
    r"\b([A-Z]{1,4}-[A-Z]{1,4}-\d{1,3}|[A-Z]{1,4}\d{1,3})\b"
    )

    t = text.lower()

    if any(k in t for k in ISO_KEYWORDS_TH_EN):
        return True
    if CLAUSE_PATTERN.search(t):
        return True
    if THISO_PATTERN.search(t):
        return True
    if DOC_CODE_PATTERN.search(text):
        return True
    return False

#========================================================================
    # # rule based check Is ISO question (upgraded)
    # ISO_KEYWORDS_TH_EN = [
    #     # EN
    #     "iso", "clause", "requirement", "audit", "nc", "car", "ofi",
    #     "documented information", "procedure", "work instruction", "manual",
    #     # TH (คำที่ auditor/ผู้ทำระบบชอบใช้)
    #     "ข้อกำหนด", "ข้อกำหนดมาตรฐาน", "มาตรฐาน", "การตรวจ", "ตรวจติดตาม",
    #     "ผู้ตรวจ", "ออดิท", "เอ็นซี", "คาร์", "โอเอฟไอ",
    #     "เอกสารควบคุม", "การควบคุมเอกสาร", "เอกสารระบบ", "สารสนเทศที่เป็นเอกสาร",
    #     "ระเบียบปฏิบัติ", "วิธีปฏิบัติงาน", "คู่มือ", "บันทึก", "ฟอร์ม"
    # ]

    # CLAUSE_PATTERN = re.compile(r"\b\d{1,2}\.\d{1,2}(\.\d{1,2})?\b")  # 7.5 / 7.5.3

    # # ช่วยจับคำไทยที่ชอบเขียนติดกัน/เว้นวรรคไม่แน่นอน
    # THISO_PATTERN = re.compile(
    #     r"(iso\s*\d+|ข้อกำหนด\s*iso|มาตรฐาน\s*iso|เอกสาร\s*ควบคุม|การควบคุม\s*เอกสาร)",
    #     re.IGNORECASE
    # )

    # t = text.lower()

    # if any(k in t for k in ISO_KEYWORDS_TH_EN):
    #     return True
    # if CLAUSE_PATTERN.search(t):
    #     return True
    # if THISO_PATTERN.search(t):
    #     return True
    # return False





def need_rag_llm(question: str) -> bool:

    #==============cache=================
    # qkey = question.strip().lower()
    # if qkey in _router_cache:
    #     return _router_cache[qkey]
    #===============================

    # ROUTER_PROMPT = """
    # คุณคือ intent router สำหรับแชทช่วยตรวจ ISO
    # หน้าที่: ตัดสินใจว่า "จำเป็นต้องค้นเอกสารด้วย RAG ไหม"

    # ให้ตอบเป็น JSON เท่านั้น ตาม schema นี้:
    # {"use_rag": true/false, "reason": "สั้นๆ"}

    # เกณฑ์:
    # - ถ้าคำถามเกี่ยวกับ ISO, ข้อกำหนด, clause, audit, NC/CAR/OFI,
    # การเทียบเอกสาร/หลักฐาน/ระเบียบปฏิบัติขององค์กร -> use_rag=true
    # - ถ้าเป็นคำถามความรู้ทั่วไป/คุยเล่น/ไม่ต้องอ้างเอกสาร -> use_rag=false

    # ห้ามใส่อะไรนอกจาก JSON
    # """

    # ROUTER_PROMPT = """
    # You are a strict intent router for an ISO audit assistant.

    # Decide whether the assistant must retrieve supporting documents (RAG) to answer safely.

    # Output ONLY valid JSON:
    # {"use_rag": true/false, "reason": "short reason"}

    # Choose true ONLY when at least one is clearly required:
    # 1) The user asks about a specific ISO clause/requirement or mentions clause numbers (e.g., 7.5.3, 9.2).
    # 2) The user asks for evidence, compliance checking, gap analysis, or audit findings.
    # 3) The user refers to organizational documents/procedures/records and wants confirmation or comparison.

    # Otherwise choose false.

    # No other output besides JSON.
    # If unsure, return false.

    # User question:
    # """


    ROUTER_PROMPT = r"""
    You are an intent router for an ISO audit assistant chat.
    คุณคือ intent router สำหรับแชทผู้ช่วยตรวจ ISO

    Your job: decide whether the user's question MUST use RAG
    (retrieval from ISO standards / organizational documents) before answering.
    หน้าที่ของคุณคือ ตัดสินใจว่า "จำเป็นต้องค้นเอกสารด้วย RAG ไหม"
    ก่อนที่ระบบจะให้คำตอบ

    Return ONLY a JSON object with this exact schema:
    ให้ตอบเป็น JSON เท่านั้น ตามรูปแบบนี้เป๊ะๆ:
    {"use_rag": true/false, "reason": "short reason / เหตุผลสั้นๆ"}

    Set "use_rag": true if the question clearly requires document evidence, e.g.:
    ให้ตั้ง "use_rag": true เมื่อคำถาม "ต้องอาศัยการอ้างอิงเอกสาร" ชัดเจน เช่น:
    - Mentions ISO standards (ISO 9001/14001/45001/27001/etc.)
    พูดถึงมาตรฐาน ISO (เช่น ISO 9001/14001/45001/27001 ฯลฯ)
    - Asks about clauses / requirements / documented information
    ถามเรื่องข้อกำหนด / clause / requirement / documented information
    - Mentions clause numbers like 4.1, 7.5, 7.5.3, 9.2, etc.
    มีเลขข้อกำหนด เช่น 4.1, 7.5, 7.5.3, 9.2 ฯลฯ
    - Involves auditing terms: audit, NC, CAR, OFI, evidence, compliance, gap
    มีคำสายตรวจ: audit, NC, CAR, OFI, หลักฐาน, compliance, gap
    - Asks to verify or compare against organizational documents
    ถามให้ตรวจ/เทียบกับเอกสารองค์กร (manual, procedure, WI, form, record)
    - Thai ISO terms that require RAG: "เอกสารควบคุม", "การควบคุมเอกสาร", 
    "สารสนเทศที่เป็นเอกสาร", "บันทึกคุณภาพ", "การตรวจติดตาม", "ความสอดคล้อง"


    Set "use_rag": false if the question does NOT need documents, e.g.:
    ให้ตั้ง "use_rag": false ถ้าคำถามไม่ต้องใช้อ้างเอกสาร เช่น:
    - General knowledge / casual chat / small talk
    ความรู้ทั่วไป / คุยเล่น / สนทนาไม่เกี่ยว ISO
    - Can be answered without citing ISO clauses or org documents
    ตอบได้เลยโดยไม่ต้องอ้างข้อกำหนดหรือเอกสารบริษัท

    Constraints:
    ข้อห้าม/เงื่อนไข:
    - Output JSON only. No extra text, no markdown, no code fences.
    ห้ามตอบนอกเหนือจาก JSON ห้ามมีข้อความอื่น ห้ามมี markdown
    - If uncertain, choose false (safer to avoid unnecessary retrieval).
    ถ้าไม่แน่ใจ ให้เลือก false (กันเรียก RAG มั่ว)

    User question / คำถามผู้ใช้:
    """


    try:
        # เรา "ไม่" ใช้ messages รวมทั้งแชท เพื่อไม่ให้บริบทพาเพี้ยน
        router_messages = [
            {"role": "system", "content": ROUTER_PROMPT},
            {"role": "user", "content": question}
        ]

        resp = llm_rag.create_chat_completion(
            messages=router_messages,
            temperature=0.0,   # สำคัญ: ให้มันนิ่ง ๆ
            top_p=1.0,
            max_tokens=40,
            stop=["\n\n"]  # กันมันลากยาว
        )

        content = resp["choices"][0]["message"]["content"].strip()

        # กันกรณีมี text เกินมา: พยายามตัดเฉพาะ JSON ก้อนแรก
        # เช่น บางทีโมเดลใส่ ```json ... ```
        content = content.replace("```json", "").replace("```", "").strip()

        # หา {...} ก้อนแรก
        m = re.search(r"\{.*\}", content, re.DOTALL)
        if not m:
            return False  # parse ไม่ได้ -> ถือว่าไม่เรียก
        j = json.loads(m.group(0))

        return bool(j.get("use_rag", False))

    except Exception:
        # ถ้า LLM/router พัง ให้ fallback เป็นไม่เรียก (ปลอดภัยกว่า)
        return False
    
    #======cache=======================
    # result = bool(j.get("use_rag", False))
    # _router_cache[qkey] = result
    # return result


# def need_rag_hybrid(question: str) -> bool:
#     """
#     Hybrid router:
#     - ถ้า rule-based เจอชัด ๆ -> เรียก RAG
#     - ไม่เจอ -> ให้ LLM ตัดสินต่อ
#     """
#     if need_rag_rule(question):
#         return True
#     return need_rag_llm(question)

def need_rag_hybrid(question: str) -> bool:
    # 1) rule ก่อน (เร็วมาก)
    if need_rag_rule(question):
        return True

    # 2) ถ้าสั้นมาก/ดูเป็นคุยเล่น ไม่ต้องเสียเวลาเรียก router
    q = question.strip()
    if len(q) < 12:   # ปรับได้
        return False

    # 3) ค่อยถาม LLM
    return need_rag_llm(question)

def main():
    print("This is the main function.")
    # ผูกเมนูให้ทั้ง 2 กล่อง
    make_context_menu_for_text(chat_box, readonly=True)
    make_context_menu_for_text(user_input, readonly=False)

    send_btn.config(command=on_send)
    clear_btn.config(command=on_clear)
    user_input.bind("<Return>", on_enter_key)
    root.mainloop()
    # ===========test==============
    # print(need_rag_rule("Iso"))
    # print(need_rag_llm("ISO มีเนื่อหาอะไรบ้าง"))

    # tests = [
    #     "Iso",
    #     "ช่วยอธิบายข้อกำหนด 7.5.3 หน่อย",
    #     "เอกสารควบคุมต้องมีอะไรบ้าง",
    #     "วันนี้อากาศเป็นไง",
    #     "เล่าเรื่องตลกให้ฟังหน่อย",
    #     "iso บทนี้สอนอะไร"
    # ]
    # for q in tests:
    #     print(q, "->", need_rag_hybrid(q))
    
if __name__ == "__main__":
    main()
    #=======================================
    # ragSystem1 = ragSystem.ragSystem("RAG")
    # ragSystem1.testSystem()
    # ragSystem1.embeddingBgeM3Q80("hello")
    # ragSystem1.check_connection()
    # ragSystem1.findNodeGraphDb("The organization shall use suitable means to identify outputs when it is necessary to ensure the conformity of products and services.")
    # print("=========================================")
    # print(ragSystem1.findNodeGraphDb("The organization shall use suitable means to identify outputs when it is necessary to ensure the conformity of products and services."))
    
    # ragSystem1.findNodeGraphDb("8.5.2 คือ อะไร")
    
    # print(ragSystem1.get_top_context_str(ragSystem1.findNodeGraphDb("The organization shall use suitable means to identify outputs when it is necessary to ensure the conformity of products and services.")))

    #print(ragSystem1.get_best_refer_for_auditor("The organization shall use suitable means to identify outputs when it is necessary to ensure the conformity of products and services."))
    
    # ragSystem1.findNodeGraphDb("""No records were found of root cause analysis, corrective actions, and preventive measures for finished products returned by customers for rework, in accordance with the procedure for controlling nonconforming products (QP-QC-03, effective 04/01/2009) and the procedure for corrective and preventive actions (QP-MG-03, effective 04/01/2010). For example, product return records No. 730318800 dated 07/05/2019, No. 72948220 dated 09/05/2019, and No. 736307500 dated 23/07/2019, etc.""")

    print("=========================================")
