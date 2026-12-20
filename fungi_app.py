row_dict = (
        filtered_df[filtered_df["الاسم العلمي"] == chosen_species]
        .iloc[0]
        .dropna()
        .to_dict()
    )
    st.json(row_dict)
else:
    st.info("لا توجد سجلات مطابقة للفلاتر الحالية.")

# --- تبويبات إضافية: الشفافية والشراكة المنضبطة ---
st.markdown("---")
tab_quality, tab_suggest = st.tabs([
    "اكتمال البيانات وشفافية الفجوات",
    "اقتراح تسجيل جديد (للمراجعة)",
])

with tab_quality:
    st.caption("يوضّح هذا الجدول للباحث لماذا تبدو بعض الحقول فارغة أو غير متوفرة في السجلات التاريخية.")
    completeness = pd.DataFrame({
        "العمود": df.columns,
        "مكتمل": [int(df[col].notna().sum()) for col in df.columns],
        "ناقص": [int(df[col].isna().sum()) for col in df.columns],
        "النسبة %": [round(df[col].notna().mean() * 100, 1) for col in df.columns],
    })
    st.dataframe(completeness, use_container_width=True)

with tab_suggest:
    st.caption("المقترحات تُحفظ مؤقتاً في الجلسة وتُصدّر كملف CSV للمراجعة؛ لا يُعدَّل الملف المرجعي تلقائياً.")
    if "suggestions" not in st.session_state:
        st.session_state.suggestions = []

    with st.form("suggest_form", clear_on_submit=True):
        sci_name = st.text_input("الاسم العلمي *")
        genus = st.text_input("الجنس")
        phylum = st.text_input("الشعبة")
        location = st.text_input("الموقع")
        substrate = st.text_input("العائل/الركيزة")
        first_year = st.text_input("سنة أول توثيق")
        reference = st.text_input("المرجع / DOI")
        contributor = st.text_input("اسم المختص المقترِح *")
        notes = st.text_area("ملاحظات")
        submitted = st.form_submit_button("إضافة للمسودة")

    if submitted:
        if sci_name.strip() and contributor.strip():
            st.session_state.suggestions.append({
                "الاسم العلمي": sci_name.strip(),
                "الجنس": genus.strip(),
                "الشعبة": phylum.strip(),
                "الموقع": location.strip(),
                "العائل/الركيزة": substrate.strip(),
                "أول توثيق": first_year.strip(),
                "المرجع": reference.strip(),
                "المقترِح": contributor.strip(),
                "ملاحظات": notes.strip(),
                "الحالة": "بانتظار المراجعة والاعتماد",
            })
            st.success("تمت إضافة المقترح إلى مسودة الجلسة.")
        else:
            st.error("يرجى إدخال الاسم العلمي واسم المختص المقترِح.")

    if st.session_state.suggestions:
        sugg_df = pd.DataFrame(st.session_state.suggestions)
        st.dataframe(sugg_df, use_container_width=True)
        st.download_button(
            "تحميل المقترحات (CSV) لإرسالها للمراجعة",
            data=sugg_df.to_csv(index=False).encode("utf-8-sig"),
            file_name="libya_fungi_suggestions.csv",
            mime="text/csv",
        )
