import os
import streamlit as st
from google import genai
from google.genai import types

st.set_page_config(page_title="المساعد الذكي للمياه", page_icon="💧", layout="centered")

st.markdown("""
<style>
    .main, .stApp { direction: rtl; text-align: right; }
    h1, h2, h3, p, label, .stMarkdown { text-align: right !important; }
</style>
""", unsafe_allow_html=True)

st.title("💧 المساعد الذكي لمراقبة عمليات وعدّادات المياه")
st.write("أداة ذكية لقراءة تقارير عدادات المياه، حساب الاستهلاك، واكتشاف الملاحظات الميدانية بدقة.")

api_key = os.environ.get("GEMINI_API_KEY")
if not api_key:
    st.error("⚠️ يرجى إضافة مفتاح GEMINI_API_KEY في إعدادات الاستضافة (Secrets).")
    st.stop()

client = genai.Client(api_key=api_key)

pdf_file = st.file_uploader("📄 ارفع تقرير عدادات المياه (PDF)", type=["pdf"])

task_type = st.radio(
    "⚙️ اختر نوع التحليل المطلوب",
    [
        "استخراج القراءات وحساب الاستهلاك",
        "اكتشاف القراءات الشاذة والتسربات",
        "تجهيز ملخص التقرير اليومي للإدارة",
        "سؤال مخصص (اكتبه بالأسفل)"
    ]
)

custom_question = st.text_input("✍️ سؤال مخصص (اختياري)", placeholder="مثال: كم بلغ استهلاك عداد رقم 101؟")

if st.button("تحليل التقرير 📊", type="primary"):
    if pdf_file is None:
        st.warning("⚠️ يرجى رفع ملف PDF الخاص بقراءات العدادات أولاً.")
    else:
        with st.spinner("جاري قراءة التقرير وتحليله هندسياً..."):
            pdf_bytes = pdf_file.read()
            
            if task_type == "استخراج القراءات وحساب الاستهلاك":
                instruction = "استخرج أرقام العدادات، القراءة السابقة، القراءة الحالية، واحسب صافي الاستهلاك لكل عداد في جدول منظم ودقيق."
            elif task_type == "اكتشاف القراءات الشاذة والتسربات":
                instruction = "افحص القراءات بدقة وحدد أي عداد يظهر استهلاكاً مرتفعاً بشكل غير طبيعي، أو قراءة متوقفة (صفر)، أو خطأ في تسلسل الأرقام."
            elif task_type == "تجهيز ملخص التقرير اليومي للإدارة":
                instruction = "اكتب ملخصاً احترافياً جاهزاً للإرسال للإدارة يوضح إجمالي كميات المياه، حالة العدادات، وأبرز الملاحظات الميدانية."
            else:
                instruction = custom_question

            prompt = f"""
            أنت مساعد هندسي ذكي متخصص في مراقبة عمليات المياه وتحليل قراءات العدادات.
            اقرأ ملف الـ PDF المرفق بدقة متناهية (انتبه لقراءة الأرقام العربية والإنجليزية من اليسار لليمين بشكلها الصحيح).
            
            المطلوب تنفيذه:
            {instruction}
            """
            
            try:
                response = client.models.generate_content(
                    model="gemini-3.5-flash-lite",
                    contents=[
                        types.Part.from_bytes(data=pdf_bytes, mime_type="application/pdf"),
                        prompt
                    ],
                )
                st.subheader("📊 نتيجة التحليل الهندسي")
                st.markdown(response.text)
            except Exception as e:
                st.error(f"حدث خطأ أثناء التحليل: {e}")
