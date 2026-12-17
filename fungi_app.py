import pandas as pd
import streamlit as st

st.set_page_config(page_title="Libyan Fungi Checklist Explorer", layout="wide")

EXCEL_FILE = "Libya_Fungi_UNIFIED_FINAL_716_2026_TAXONOMY_UPDATED.xlsx"
MAIN_SHEET = "📋 القائمة الكاملة (716 نوع)"
TREND_SHEET = "📈 الاتجاه السنوي"


@st.cache_data
def load_data():
    df_main = pd.read_excel(EXCEL_FILE, sheet_name=MAIN_SHEET)
    df_trend = pd.read_excel(EXCEL_FILE, sheet_name=TREND_SHEET)
    return df_main, df_trend


try:
    df, df_trend = load_data()
except Exception as e:
    st.error(f"تعذر قراءة ملف الإكسل: {e}")
    st.stop()

st.header("استكشاف قاعدة بيانات الفطريات في ليبيا (716 نوع)")
st.write("فلترة تفاعلية للبيانات وعرض المخططات وتفاصيل السجلات بنفس أسلوب المحاضرة.")

# --- أدوات الفلترة في القائمة الجانبية (Sidebar) ---
with st.sidebar:
    st.header("Filter Data")

    phylum_options = sorted(df["الشعبة"].dropna().unique().tolist())
    selected_phyla = st.multiselect(
        "الشعبة (Phylum)",
        options=phylum_options,
        default=phylum_options,
    )

    era_options = sorted(df["الحقبة"].dropna().unique().tolist())
    selected_eras = st.multiselect(
        "الحقبة (Era)",
        options=era_options,
        default=era_options,
    )

    quality_options = sorted(df["جودة البيانات"].dropna().unique().tolist())
    selected_quality = st.multiselect(
        "جودة البيانات",
        options=quality_options,
        default=quality_options,
    )

    valid_years = df["أول توثيق"].dropna()
    min_yr = int(valid_years.min())
    max_yr = int(valid_years.max())
    year_range = st.slider(
        "نطاق سنة أول توثيق",
        min_value=min_yr,
        max_value=max_yr,
        value=(min_yr, max_yr),
    )

    include_unknown_year = st.checkbox(
        "تضمين السجلات التي لا تحتوي على سنة أول توثيق",
        value=True,
    )

# --- تطبيق الفلاتر خطوة بخطوة ---
filtered_df = df.copy()

if selected_phyla:
    filtered_df = filtered_df[filtered_df["الشعبة"].isin(selected_phyla)]
else:
    filtered_df = filtered_df.iloc[0:0]

if selected_eras:
    filtered_df = filtered_df[filtered_df["الحقبة"].isin(selected_eras)]
else:
    filtered_df = filtered_df.iloc[0:0]

if selected_quality:
    filtered_df = filtered_df[filtered_df["جودة البيانات"].isin(selected_quality)]
else:
    filtered_df = filtered_df.iloc[0:0]

year_condition = (filtered_df["أول توثيق"] >= year_range[0]) & (
    filtered_df["أول توثيق"] <= year_range[1]
)
if include_unknown_year:
    year_condition = year_condition | filtered_df["أول توثيق"].isna()

filtered_df = filtered_df[year_condition]

# --- عرض النتيجة والجدول ---
st.markdown("---")
st.write(f"Showing **{len(filtered_df)}** of **{len(df)}** records:")
st.dataframe(filtered_df, use_container_width=True)

# --- مخططات سريعة ---
st.markdown("---")
st.subheader("مقارنة حسب الشعبة والاتجاه السنوي")

col1, col2 = st.columns(2)
with col1:
    st.caption("عدد السجلات حسب الشعبة (في النتائج المفلترة)")
    if not filtered_df.empty:
        phylum_counts = filtered_df["الشعبة"].value_counts()
        st.bar_chart(phylum_counts)

with col2:
    st.caption("الاتجاه السنوي التراكمي للمقالات (1970–2026)")
    if not df_trend.empty and {"السنة", "التراكمي"}.issubset(df_trend.columns):
        trend_indexed = df_trend.set_index("السنة")[["التراكمي"]]
        st.line_chart(trend_indexed)

# --- عرض تفاصيل سجل واحد بصيغة JSON ---
st.markdown("---")
st.subheader("عرض تفاصيل سجل محدد (JSON)")
if not filtered_df.empty:
    species_choices = filtered_df["الاسم العلمي"].dropna().tolist()
    chosen_species = st.selectbox("اختر نوعاً لعرض تفاصيله:", options=species_choices)
    row_dict = (
        filtered_df[filtered_df["الاسم العلمي"] == chosen_species]
        .iloc[0]
        .dropna()
        .to_dict()
    )
    st.json(row_dict)
