
caseClauseEval001 = """
=== CASE CLAUSE-EVAL-0001 ===
Language: th
Industry: Food
Source Type: record_review
Process Area: Performance Evaluation

Audit Finding:
- ทบทวนรายงาน KPI ของแผนกผลิตไตรมาส 3/2567 พบว่ามีการติดตามแนวโน้มอัตราของเสียและกำหนดแผนปรับปรุง แต่ยังไม่มีการวิเคราะห์สาเหตุหลักและการกำหนดเป้าหมายระยะยาวที่ชัดเจน มีเพียงแผนแก้ไขระยะสั้นเท่านั้น
Audit Evidence:า
- ตรวจสอบรายงาน KPI ไตรมาส 2-3/2567 และรายงานการประชุมทบทวนผลการดำเนินงาน
- ทบทวนแผนปรับปรุงคุณภาพและบันทึกการติดตามผลการดำเนินการ
- สัมภาษณ์ผู้จัดการฝ่ายผลิตเกี่ยวกับกระบวนการวิเคราะห์และปรับปรุง

Instruction: Predict the ISO 9001:2015 clause most relevant to this case.
"""

expectClause = ["9.1.3","10.2"]