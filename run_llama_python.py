"""
run_llama_python.py

Desktop chat UI for the ISO auditor assistant.

Fixes in this version:
- Chat area expands with window (no fixed height that hides input bar)
- Input bar always stays at the bottom
- Added default window size + minsize for safety
- ✅ Added working status bar (Ready / Working / Done / Error)
"""

import ragSystem
import threading
import tkinter as tk
from tkinter import scrolledtext, messagebox
from llama_cpp import Llama


MODEL_P = r"C:\\octopus7BOpenThaiAuditor2\\model\\openthaigpt\\openthaigpt1.5-7b-instruct.Q4_K_M.gguf"

llm = Llama(
    model_path=MODEL_P,
    embedding=False,
    n_ctx=4096,
    n_threads=8
)


class ChatApp:
    """Tkinter chat application for the auditor assistant."""

    def __init__(self, root):
        self.root = root
        self.root.title("octopus 7B auditor")

        # ✅ กำหนดขนาดเริ่มต้น + กันหน้าต่างเล็กเกินไป
        self.root.geometry("1100x750")
        self.root.minsize(900, 600)

        # === MAIN CONTAINER ===
        main_frame = tk.Frame(root)
        main_frame.pack(fill=tk.BOTH, expand=True)

        # === CHAT AREA ===
        self.chat_area = scrolledtext.ScrolledText(
            main_frame,
            wrap=tk.WORD,
            font=("Consolas", 11)
        )
        self.chat_area.pack(
            padx=10, pady=10,
            fill=tk.BOTH, expand=True
        )
        self.chat_area.configure(state='disabled')

        # === INPUT BAR (ติดล่าง) ===
        input_frame = tk.Frame(main_frame)
        input_frame.pack(
            padx=10, pady=(0, 6),
            fill=tk.X, side=tk.BOTTOM
        )

        self.entry = tk.Entry(input_frame, font=("Consolas", 11))
        self.entry.pack(
            side=tk.LEFT, padx=(0, 10),
            fill=tk.X, expand=True
        )
        self.entry.bind("<Return>", self.send_message)

        self.send_button = tk.Button(input_frame, text="Send", command=self.send_message)
        self.send_button.pack(side=tk.LEFT)

        self.clear_button = tk.Button(input_frame, text="Clear", command=self.clear_chat)
        self.clear_button.pack(side=tk.LEFT, padx=(6, 0))

        self.use_rag_var = tk.BooleanVar(value=True)
        self.rag_checkbox = tk.Checkbutton(
            input_frame, text="Use RAG", variable=self.use_rag_var
        )
        self.rag_checkbox.pack(side=tk.LEFT, padx=(12, 0))

        # === STATUS BAR (แสดงสถานะทำงาน) ===
        status_frame = tk.Frame(main_frame)
        status_frame.pack(fill=tk.X, side=tk.BOTTOM, padx=10, pady=(0, 8))

        self.status_var = tk.StringVar(value="Status: Ready")
        self.status_label = tk.Label(
            status_frame,
            textvariable=self.status_var,
            anchor="w",
            font=("Consolas", 10)
        )
        self.status_label.pack(fill=tk.X)

        self.append_chat("octopus พร้อมแล้ว พิมพ์ข้อความได้เลย\n")

    def set_status(self, text):
        """Update status bar safely from any thread."""
        def _update():
            self.status_var.set(text)
        self.root.after(0, _update)

    def append_chat(self, text):
        """Append text to the chat area safely."""
        self.chat_area.configure(state='normal')
        self.chat_area.insert(tk.END, text + "\n")
        self.chat_area.see(tk.END)
        self.chat_area.configure(state='disabled')

    def clear_chat(self):
        """Clear all chat history."""
        self.chat_area.configure(state='normal')
        self.chat_area.delete(1.0, tk.END)
        self.chat_area.configure(state='disabled')
        self.set_status("Status: Ready")

    def send_message(self, event=None):
        """Handle user input and start inference in a background thread."""
        user_text = self.entry.get().strip()
        if not user_text:
            return

        self.entry.delete(0, tk.END)
        self.append_chat(f"👤 You: {user_text}")

        # ✅ เปลี่ยนสถานะเป็นกำลังทำงานทันที
        self.set_status("Status: Working...")

        t = threading.Thread(target=self.generate_reply, args=(user_text,))
        t.daemon = True
        t.start()

    def generate_reply(self, user_text):
        """Generate assistant reply with/without RAG router."""
        try:
            self.generate_reply_with_router(user_text)
            self.set_status("Status: Done")
        except Exception as e:
            self.set_status("Status: Error")
            messagebox.showerror("Error", str(e))

    def generate_reply_with_router(self, user_text):
        """Main router: decide to use RAG or do normal LLM chat."""
        use_rag = self.use_rag_var.get()

        if use_rag:
            ragSystem1 = ragSystem.ragSystem("RAG")
            context_text = ragSystem1.get_top_refers_for_auditor(user_text, 5)



            final_user_content = f"""
            คุณคือ ISO auditor assistant.
            ตอบเป็นฟอร์ม auditor เท่านั้น และต้องตอบให้ครบทุกหัวข้อ
            ห้ามใช้คำ placeholder เช่น "TH แปลสั้นๆ", "Clause ...", "• ..."
            ถ้า RAG ให้ clause มา ต้องใช้ clause นั้นเท่านั้น ห้ามเดาข้อกำหนดเพิ่มเอง
            ทุกหัวข้อให้ตอบ EN ก่อน แล้ว TH ต่อทันที (bilingual pairing)

            ข้อมูลเคส (audit finding):
            {user_text}

            เอกสารอ้างอิง/ข้อกำหนดที่เกี่ยวข้อง (จาก RAG):
            {context_text}

            === RESPONSE TEMPLATE (ต้องตอบให้ครบ และไม่ให้มี placeholder) ===
            1) Audit finding
            EN:
            TH:

            2) Related Requirement
            - Clause <เลขข้อจาก RAG> – <EN requirement สั้นๆ ที่อิงจากข้อความ RAG>
            • TH: <แปล requirement ข้างบนแบบสั้นและตรง>
            - Clause <เลขข้อจาก RAG> – <EN requirement สั้นๆ ที่อิงจากข้อความ RAG>
            • TH: <แปล requirement ข้างบนแบบสั้นและตรง>

            3) Objective Evidence
            EN:
            • <หลักฐานที่ "ไม่พบ/ขาดหาย" ตาม finding>
            • <หลักฐานอื่นที่เกี่ยวข้อง>
            TH:
            • <แปล bullet EN ให้ครบ>
            • <แปล bullet EN ให้ครบ>

            4) Statement of Nonconformity
            EN:
            <เขียนเป็นประโยคเดียว: what + where + when + requirement not met (อ้าง clause จากข้อ 2)>
            TH:
            <แปล EN ให้ตรง>

            5) Classification
            EN:
            <Major / Minor / OFI พร้อมเหตุผลสั้นๆ 2–3 bullet>
            TH:
            <แปล EN ให้ตรง>

            6) Corrective Action Plan
            6.1 Immediate Correction
            EN:
            • <สิ่งที่ต้องแก้ทันที ภายในระยะสั้น>
            TH:
            • <แปล bullet EN>

            6.2 Root Cause Analysis
            EN:
            • <สาเหตุรากเหง้าแบบระบบ เช่น responsibility / method / schedule / competence>
            TH:
            • <แปล bullet EN>

            6.3 Corrective Actions
            EN:
            • <การแก้ไขถาวร + ป้องกันเกิดซ้ำ>
            TH:
            • <แปล bullet EN>

            6.4 Effectiveness Check
            EN:
            • <เกณฑ์วัดผลว่าการแก้ไขได้ผล เช่น review 3 รอบ, trend report มีจริง>
            TH:
            • <แปล bullet EN>
            === END TEMPLATE ===
            """



            messages = [
                {"role": "system", "content": "คุณคือ ISO auditor assistant ตอบตาม template เท่านั้น"},
                {"role": "user", "content": final_user_content},
            ]
        else:
            messages = [
                {"role": "system", "content": "You are a helpful assistant."},
                {"role": "user", "content": user_text},
            ]

        stream = llm.create_chat_completion(
            messages=messages,
            temperature=0.1,
            top_p=0.9,
            max_tokens=1200,
            stream=True
        )

        assistant_text = ""
        for chunk in stream:
            delta = chunk["choices"][0]["delta"]
            if "content" in delta:
                assistant_text += delta["content"]

        self.append_chat(f"🦑 Assistant: {assistant_text.strip()}")


if __name__ == "__main__":
    root = tk.Tk()
    app = ChatApp(root)
    root.mainloop()
