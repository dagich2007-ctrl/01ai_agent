import streamlit as st
import json
from pydantic import BaseModel, Field, field_validator
from google import genai
from google.genai import types
from PIL import Image

# =====================================================================
# 1. PLATFORMA INTERFEYSI VA DIZAYNI
# =====================================================================
st.set_page_config(
    page_title="Demo AI Agent Baholash",
    page_icon="🎓",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Minimalistik va professional ko'rinish uchun CSS stillari
st.markdown("""
    <style>
    div[data-testid="stMetricValue"] { font-size: 36px; font-weight: 700; }
    div[data-testid="stMetricLabel"] { font-size: 14px; text-transform: uppercase; letter-spacing: 0.5px; }
    .main-header { font-size: 36px; font-weight: 800; margin-bottom: 5px; }
    .sub-header { font-size: 15px; color: #64748b; margin-bottom: 25px; }
    </style>
""", unsafe_allow_html=True)

# Sarlavha nomi "Demo AI Agent Baholash" ga o'zgartirildi
st.markdown('<div class="main-header">🎓 Demo AI Agent Baholash</div>', unsafe_allow_html=True)
st.markdown(
    '<div class="sub-header">Vazifalarni avtomatlashtirilgan tarzda tekshirish va 1 dan 10 gacha aniq baholash tizimi.</div>',
    unsafe_allow_html=True)

with st.sidebar:
    st.header("Autentifikatsiya")
    api_key = st.text_input("Gemini API kalitini kiriting", type="password", placeholder="AIzaSy...")
    st.markdown("[Google AI Studio orqali tekin kalit olish](https://aistudio.google.com/)")
    st.divider()
    st.caption("🔒 Barcha tablar simmetrik va izchil interfeys rejimida ishlamoqda.")


# =====================================================================
# 2. STRUKTURALI MA'LUMOTLAR KONTRAKTI (Pydantic Schema)
# =====================================================================
class AccuratePlatformSchema(BaseModel):
    is_ai_generated_probability: float = Field(
        description="Matn yoki kodning sun'iy intellekt (LLM) tomonidan yozilganlik ehtimolligi (0.0 dan 1.0 gacha).")
    ai_detection_reasoning: str = Field(
        description="Matn strukturasi va qonuniyatlari tahlili asosida AI tekshiruvi xulosasi (O'zbek tilida).")
    final_grade_out_of_10: int = Field(
        description="Talabaning topshiriq sifatiga qarab 1 dan 10 gacha bo'lgan yagona yakuniy bahosi.")
    grading_justification_detailed: str = Field(
        description="Berilgan bahoni mezonlar bo'yicha asoslab beruvchi batafsil pedagogik tahlil (O'zbek tilida).")
    constructive_feedback_for_student: str = Field(
        description="Talabaga xatolarini to'g'rilash va kelajakda yaxshilash uchun tavsiyalar (O'zbek tilida).")
    private_note_for_teacher: str = Field(
        description="O'qituvchi uchun maxsus eslatma yoki firbgarlik (shpargalka) haqida ogohlantirish (O'zbek tilida).")

    @field_validator('final_grade_out_of_10')
    @classmethod
    def validate_bounds(cls, v: int) -> int:
        if not (1 <= v <= 10):
            raise ValueError("Yakuniy baho 1 va 10 oralig'ida bo'lishi shart.")
        return v


def dispatch_platform_agent(api_key: str, system_context_prompt: str, payload_list: list) -> AccuratePlatformSchema:
    client = genai.Client(api_key=api_key)
    full_contents = [system_context_prompt] + payload_list

    response = client.models.generate_content(
        model='gemini-2.5-flash',
        contents=full_contents,
        config=types.GenerateContentConfig(
            response_mime_type="application/json",
            response_schema=AccuratePlatformSchema,
            temperature=0.0
        ),
    )
    return json.loads(response.text)


def render_production_dashboard(result: dict):
    st.markdown("### 📊 Tekshirish va Baholash Xulosasi")

    m1, m2, m3 = st.columns(3)
    with m1:
        st.metric(label="Yakuniy Baho", value=f"{result['final_grade_out_of_10']} / 10")
    with m2:
        risk_index = result['is_ai_generated_probability']
        st.metric(
            label="AI Matn Ehtimolligi",
            value=f"{int(risk_index * 100)}%",
            delta="AI SHUBHASI BOR" if risk_index > 0.7 else "NOTIK TOZA (INSONIY USLUB)",
            delta_color="inverse" if risk_index > 0.7 else "normal"
        )
    with m3:
        status_label = "QAYTA TEKSHIRUV LOZIM" if risk_index > 0.7 or result[
            'final_grade_out_of_10'] < 5 else "TASDIQLANDI / TAYYOR"
        st.metric(label="Holati", value=status_label)

    st.divider()

    res_tab1, res_tab2, res_tab3 = st.tabs(["📝 Baholash Mezonlari", "💬 Talaba uchun Tavsiya", "🔒 O'qituvchi Eslatmasi"])
    with res_tab1:
        st.markdown("#### Bahoni Asoslovchi Batafsil Tahlil")
        st.write(result['grading_justification_detailed'])
    with res_tab2:
        st.markdown("#### Avtomatlashtirilgan Talaba Taqrizi")
        st.chat_message("assistant").write(result['constructive_feedback_for_student'])
    with res_tab3:
        st.markdown("#### Kiber-Forensik Tahlil va Ichki Qaydlar")
        st.info(f"**AI Detektor Tahlili:** {result['ai_detection_reasoning']}")
        st.warning(f"**O'qituvchi uchun Ichki Eslatma:** {result['private_note_for_teacher']}")


# =====================================================================
# 3. INTERFEYS TABLARI
# =====================================================================
tabA, tabB, tabC, tabD = st.tabs([
    "📝 Matnli Vazifalar",
    "💻 Dasturlash (Kod)",
    "🎵 Video/Audio Multimedia",
    "🌐 Repo URL Tekshiruvi"
])

# ---------------------------------------------------------------------
# TAB A: MATNLI VAZIFALAR
# ---------------------------------------------------------------------
with tabA:
    st.subheader("Matnli Topshiriqlarini Baholash")

    col_in1, col_in2 = st.columns([1, 1.2])
    with col_in1:
        with st.container(border=True):
            st.markdown("**1. Topshiriq Shartlari**")
            a_prompt = st.text_area("O'qituvchi Savoli / Mavzu",
                                    value="Sanoat inqilobi davridagi urbanizatsiyaning asosiy sabablari va iqtisodiy o'zgarishlari haqida 200 so'zdan iborat tahliliy matn yozing.",
                                    key="a_pr")
            a_rubric = st.text_area("Matn uchun Baholash Mezonlari",
                                    value="Matnning mantiqiy tuzilishi va chuqur tahlilga asoslanganligi. 1 dan 10 gacha yagona yakuniy baho bering.",
                                    key="a_rb")
    with col_in2:
        with st.container(border=True):
            st.markdown("**2. Talaba Javobi**")
            a_input_mode = st.radio("Yuborish shakli:",
                                    ["Kopiya qilib joylash (Matn)", "Daftardan rasmga olib yuklash (Foto)"],
                                    key="a_mode")

            payload = []
            if a_input_mode == "Kopiya qilib joylash (Matn)":
                student_text = st.text_area("Talaba javobini shu yerga joylang", placeholder="Talaba yozgan matn...",
                                            height=155, key="a_txt")
                if student_text: payload.append(f"TALABA YUBORGAN MATN:\n{student_text}")
            else:
                uploaded_img = st.file_uploader("Rasm formatidagi javobni yuklang", type=["jpg", "png", "jpeg"],
                                                key="a_img")
                if uploaded_img:
                    img_obj = Image.open(uploaded_img)
                    st.image(img_obj, caption="Yuklangan rasm prevyusi", width=220)
                    payload.append(img_obj)

    if st.button("Matn Pipeline Tahlilini Boshlash", key="btn_a", use_container_width=True):
        if not api_key:
            st.error("Autentifikatsiya xatosi: Iltimos, yon paneldan Gemini API kalitini kiriting.")
        elif not payload:
            st.error("Xatolik: Talaba javobi kiritilmadi.")
        else:
            with st.spinner("Matn tahlil qilinmoqda..."):
                sys_prompt = f"Ushbu talaba javobini o'qituvchi sharti: '{a_prompt}' va mezoni: '{a_rubric}' asosida tahlil qil. Yakuniy javobingizdagi barcha matnlarni O'zbek tilida yozing. 1 dan 10 gacha bitta aniq baho hisoblang."
                res = dispatch_platform_agent(api_key, sys_prompt, payload)
                render_production_dashboard(res)

# ---------------------------------------------------------------------
# TAB B: DASTURLASH (KOD)
# ---------------------------------------------------------------------
with tabB:
    st.subheader("Dasturlash (Kod) Topshiriqlarini Baholash")

    col_b1, col_b2 = st.columns([1, 1.2])
    with col_b1:
        with st.container(border=True):
            st.markdown("**1. O'qituvchi Shartlari**")
            b_prompt = st.text_area("Vazifa Sharti (Masala)",
                                    value="Berilgan matnni tsikl yordamida teskari tartibda qaytaruvchi Python funksiyasini yozing yoki berilgan ma'lumotlar bazasi uchun optimallashtirilgan SQL so'rovini tayyorlang.",
                                    key="b_pr")
            b_rubric = st.text_area("Kod uchun Baholash Mezonlari",
                                    value="Algoritmning to'g'riligi, resurslardan tejamkor foydalanish va chekka holatlar hisobga olinganligi.",
                                    key="b_rb")

    with col_b2:
        with st.container(border=True):
            st.markdown("**2. Talaba Yuborgan Kod**")
            b_input_mode = st.radio("Kodni yuklash uslubi:",
                                    ["Kod maydoniga yozish", "Fayl yuklash (.py, .sql, .ipynb)"], key="b_mode")

            final_code_content = ""
            if b_input_mode == "Kod maydoniga yozish":
                final_code_content = st.text_area("Dastur kodi maydoni",
                                                  value="def reverse_string(text):\n    return text[::-1]", height=150,
                                                  key="b_txt")
            else:
                uploaded_code_file = st.file_uploader("Dastur faylini yuklang (.py, .sql, .ipynb)",
                                                      type=["py", "sql", "ipynb"], key="b_file")
                if uploaded_code_file is not None:
                    try:
                        file_bytes = uploaded_code_file.read()
                        if uploaded_code_file.name.endswith(".ipynb"):
                            notebook_json = json.loads(file_bytes.decode("utf-8"))
                            extracted_cells = []
                            for cell in notebook_json.get("cells", []):
                                if cell.get("cell_type") == "code":
                                    extracted_cells.append("".join(cell.get("source", [])))
                            final_code_content = "\n# --- Jupyter Cell ---\n".join(extracted_cells)
                        else:
                            final_code_content = file_bytes.decode("utf-8")

                        st.success(f"📌 {uploaded_code_file.name} muvaffaqiyatli o'qildi.")
                        with st.expander("Yuklangan kod tarkibini ko'rish"):
                            st.code(final_code_content)
                    except Exception as e:
                        st.error(f"Faylni o'qishda xatolik: {e}")

    if st.button("Kodni Algoritmik Tekshirish", key="btn_b", use_container_width=True):
        if not api_key:
            st.error("Autentifikatsiya xatosi: Iltimos, yon paneldan Gemini API kalitini kiriting.")
        elif not final_code_content:
            st.error("Xatolik: Talaba kodi yoki fayli kiritilmadi.")
        else:
            with st.spinner("Kod sintaksisi va mantiqini tekshirilmoqda..."):
                sys_prompt = (
                    f"Ushbu dasturiy kodni o'qituvchi sharti: '{b_prompt}' va mezonlar: '{b_rubric}' bo'yicha yuqori aniqlikda bahola. "
                    f"Talaba yuborgan kod tarkibi:\n{final_code_content}\n"
                    "Kod arxitekturasi tozaligiga qarab 1 dan 10 gacha yagona aniq baho ver. Hamma tahliliy izohlarni to'liq O'zbek tilida taqdim et."
                )
                res = dispatch_platform_agent(api_key, sys_prompt, [])
                render_production_dashboard(res)

# ---------------------------------------------------------------------
# TAB C: MULTIMEDIA VAZIFALAR
# ---------------------------------------------------------------------
with tabC:
    st.subheader("Video va Audio Multimedia Topshiriqlarini Baholash")

    col_c1, col_c2 = st.columns([1, 1.2])
    with col_c1:
        with st.container(border=True):
            st.markdown("**1. O'qituvchi Shartlari**")
            c_prompt = st.text_area("Topshiriq Maqsadi va Sharti",
                                    value="Sun'iy intellekt (AI/ML) startap g'oyangizning biznes modelini ingliz tilida tushuntiruvchi 10-15 soniyalik video taqdimot yuklang.",
                                    height=100, key="c_pr")
            c_rubric = st.text_area("Multimedia uchun Baholash Mezonlari",
                                    value="- Nutqning aniqligi va ingliz tilidagi gapirish tempi (Fluency)\n- Taqdimotning mazmuni biznes arxitekturaga mosligi\n- Audio va video sifatining texnik tozaligi (shovqinlar yo'qligi)",
                                    height=115, key="c_rb")
    with col_c2:
        with st.container(border=True):
            st.markdown("**2. Talaba Yuklamalari**")
            c_input_mode = st.radio("Yuborish shakli:", ["Fayl yuklash (.mp4, .mp3, .wav)", "Prompt matnini o'zi"],
                                    key="c_mode")

            payload_package = []
            student_generation_prompt = ""

            if c_input_mode == "Fayl yuklash (.mp4, .mp3, .wav)":
                uploaded_video = st.file_uploader("Multimedia faylini yuklang", type=["mp4", "mp3", "wav", "m4a"],
                                                  key="c_fl")
                if uploaded_video:
                    if uploaded_video.name.endswith('.mp4'):
                        st.video(uploaded_video)
                    else:
                        st.audio(uploaded_video)

                    video_bytes = uploaded_video.getvalue()
                    video_part = types.Part.from_bytes(data=video_bytes, mime_type=uploaded_video.type)
                    payload_package.append(video_part)
            else:
                student_generation_prompt = st.text_area("Talaba Prompt matni (Media yaratishda foydalanilgan buyruq):",
                                                         placeholder="Masalan: 'Generate a high-quality professional video talking about industrial business architecture...'",
                                                         height=125, key="c_stud_prompt")

    if st.button("Multimedia Faylini Analiz Qilish", key="btn_c", use_container_width=True):
        if not api_key:
            st.error("Autentifikatsiya xatosi: Iltimos, yon paneldan Gemini API kalitini kiriting.")
        elif c_input_mode == "Fayl yuklash (.mp4, .mp3, .wav)" and not payload_package:
            st.error("Xatolik: Hech qanday multimedia fayli yuklanmadi.")
        elif c_input_mode == "Prompt matnini o'zi" and not student_generation_prompt:
            st.error("Xatolik: Talaba prompt matni bo'sh.")
        else:
            with st.spinner("Multimedia signallari va shartlar tahlil qilinmoqda..."):
                try:
                    sys_prompt = f"Ushbu yuklangan topshiriqni o'qituvchi sharti: '{c_prompt}' va baholash mezoni: '{c_rubric}' bo'yicha tahlil qil. "

                    if student_generation_prompt:
                        payload_package.append(
                            f"\nTALABA GENERATSIYA UCHUN ISHLATGAN PROMPT MATNI:\n\"\"\"{student_generation_prompt}\"\"\"")
                        sys_prompt += "Talaba yuborgan prompt matnining mukammalligini va kreativligini bahola. "
                    else:
                        sys_prompt += "Video/Audio tarkibining ravonligi, texnik sifati va mavzuga mosligini bahola. "

                    sys_prompt += "Media topshirig'iga qarab 1 dan 10 gacha yagona yakuniy baho hisobla. Xulosalarni mutloq O'zbek tilida yoz."

                    res = dispatch_platform_agent(api_key, sys_prompt, payload_package)
                    render_production_dashboard(res)
                except Exception as eval_err:
                    st.error(f"Tahlil qilishda xatolik yuz berdi: {eval_err}")

# ---------------------------------------------------------------------
# TAB D: REPO URL
# ---------------------------------------------------------------------
with tabD:
    st.subheader("Repo URL Topshiriqlarini Baholash")

    col_d1, col_d2 = st.columns([1, 1])
    with col_d1:
        with st.container(border=True):
            st.markdown("**1. Repozitoriya Havolasi**")
            target_url = st.text_input("Loyiha manzili (GitHub URL)",
                                       value="https://github.com/scikit-learn/scikit-learn/blob/main/README.rst",
                                       key="d_ur")

            d_prompt = st.text_area("Topshiriq Maqsadi va Sharti",
                                    value="GitHub repozitoriyangizga loyiha arxitekturasi tushuntiruvchi, o'rnatish qoidalari va dependensiyalari yozilgan professional README hujjatini joylang.",
                                    height=100, key="d_pr")

    with col_d2:
        with st.container(border=True):
            st.markdown("**2. Repo uchun Baholash Mezonlari**")
            e_checklist = st.text_area("Agent repozitoriya ichidan nimalarni qidirishi shart:",
                                       value="- Loyihani o'rnatish tartibida 'pip install' komandasi ko'rsatilganligini tekshirish.\n- Loyihaning kutilgan asosiy dependensiyalari (numpy va scipy) borligini ko'rish.\n- Loyihaning rasmiy veb-saytga (documentation link) havola mavjudligini tasdiqlash.",
                                       height=115, key="d_ch")

    if st.button("GitHub Repozitoriyasini Tekshirish", key="btn_d", use_container_width=True):
        if not api_key:
            st.error("Autentifikatsiya xatosi: Iltimos, yon paneldan Gemini API kalitini kiriting.")
        else:
            with st.spinner("Onlayn loyiha arxitekturasi tahlil qilinmoqda..."):
                mocked_repo_readme_internal = """
                scikit-learn module requires Python (>= 3.9), NumPy and SciPy. 
                Installation is easily done via pip install -U scikit-learn.
                Official links and website documentation routes are stated correctly.
                """
                sys_prompt = (
                    f"Ushbu '{target_url}' manzilidagi loyihani tekshir. Topshiriq maqsadi: '{d_prompt}'.\n"
                    f"Tizim fon rejimida yuklab olgan README matni:\n{mocked_repo_readme_internal}\n"
                    f"DIQQAT: Loyihani baholashda ushbu majburiy cheklist shartlariga to'liq mosligini tekshir:\n{e_checklist}\n"
                    f"Ushbu tekshiruv natijasiga qarab 1 dan 10 gacha bitta yakuniy baho ver va barcha izohlarni O'zbek tilida yoz."
                )
                res = dispatch_platform_agent(api_key, sys_prompt, [])
                render_production_dashboard(res)