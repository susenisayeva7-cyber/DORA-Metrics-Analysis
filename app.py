import streamlit as st
import pandas as pd
import sqlite3
import plotly.express as px

import io
import os

from reportlab.lib import colors
from reportlab.lib.enums import TA_CENTER
from reportlab.lib.pagesizes import A4, landscape
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import mm
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.platypus import (
    SimpleDocTemplate,
    Paragraph,
    Spacer,
    Table,
    TableStyle
)

st.set_page_config(
    page_title="DORA Metrics Dashboard",
    page_icon="📊",
    layout="wide"
)

DB_PATH = "database/dora.db"


@st.cache_data
def load_team_data():
    conn = sqlite3.connect(DB_PATH)
    df = pd.read_sql_query("SELECT * FROM team_metrics", conn)
    conn.close()
    return df


df = load_team_data()

@st.cache_data
def load_weekly_data():
    conn = sqlite3.connect(DB_PATH)
    df = pd.read_sql_query(
        "SELECT * FROM dora_raw_data",
        conn
    )
    conn.close()
    return df


weekly_df = load_weekly_data()

st.write("Həftəlik məlumatların sayı:", len(weekly_df))

st.title("📊 DORA Metrikləri Dashboard")
st.write("Proqram təminatı komandalarının performansının təhlili")

st.markdown("""
### DORA Metrics Analysis

Bu sistem proqram təminatının hazırlanması və çatdırılması prosesini
4 DORA metrikası əsasında təhlil edir:

- Deployment Frequency
- Lead Time for Changes
- Change Fail Rate
- Failed Deployment Recovery Time

Sistem komandaların nəticələrini müqayisə edir,
həftəlik dəyişiklikləri izləyir və inkişaf üçün tövsiyələr təqdim edir.
""")

st.divider()

# Ümumi göstəricilər
st.subheader("Ümumi məlumatlar")

col1, col2, col3, col4 = st.columns(4)

with col1:
    st.metric("Komandaların sayı", len(df))

with col2:
    st.metric("Orta performans balı", f"{df['Total_Score'].mean():.2f}")

with col3:
    st.metric("Ən yüksək bal", f"{df['Total_Score'].max():.2f}")

with col4:
    st.metric("Ən aşağı bal", f"{df['Total_Score'].min():.2f}")

st.divider()

# Komanda nəticələri
st.subheader("Komandaların performans nəticələri")

st.dataframe(df, width="stretch")

st.divider()

# Performans ballarının qrafiki
st.subheader("Komandaların ümumi performans müqayisəsi")

fig1 = px.bar(
    df.sort_values("Total_Score", ascending=False),
    x="Team",
    y="Total_Score",
    color="Performance_Level",
    text="Total_Score",
    title="Komandaların performans balları",
    labels={
        "Team": "Komanda",
        "Total_Score": "Performans balı",
        "Performance_Level": "Performans səviyyəsi"
    }
)

fig1.update_traces(texttemplate="%{text:.2f}", textposition="outside")
fig1.update_layout(yaxis_range=[0, 110])

st.plotly_chart(fig1, width="stretch")

st.divider()


# DORA metriklərinin müqayisəsi
st.subheader("DORA metriklərinin müqayisəsi")

metric = st.selectbox(
    "Metriki seçin:",
    [
        "Deployment_Frequency",
        "Average_Lead_Time",
        "Change_Failure_Rate",
        "Average_Recovery_Time"
    ],
    format_func=lambda x: {
        "Deployment_Frequency": "Deployment Frequency",
        "Average_Lead_Time": "Lead Time for Changes",
        "Change_Failure_Rate": "Change Fail Rate",
        "Average_Recovery_Time": "Failed Deployment Recovery Time"
    }[x]
)

metric_titles = {
    "Deployment_Frequency": "Həftəlik yerləşdirmə sayı",
    "Average_Lead_Time": "Dəyişikliklərin çatdırılma müddəti (saat)",
    "Change_Failure_Rate": "Dəyişiklik uğursuzluq faizi (%)",
    "Average_Recovery_Time": "Xidməti bərpa etmək üçün orta müddət (saat)"
}


fig2 = px.bar(
    df.sort_values(metric),
    x="Team",
    y=metric,
    color="Team",
    text=metric,
    title=metric_titles[metric]
)

fig2.update_layout(showlegend=False)
st.plotly_chart(fig2, width="stretch")


metric_descriptions = {
    "Deployment_Frequency": "Komandanın müəyyən müddət ərzində proqram təminatını neçə dəfə istifadəyə təqdim etdiyini göstərir.",
    "Average_Lead_Time": "Kod dəyişikliyinin hazırlanmasından istifadəyə verilməsinə qədər keçən orta müddəti göstərir.",
    "Change_Failure_Rate": "Deployment-ların hansı hissəsinin uğursuzluq və ya düzəliş tələb edən problemlə nəticələndiyini göstərir.",
    "Average_Recovery_Time": "Uğursuz dəyişiklikdən sonra xidmətin bərpası üçün tələb olunan orta müddəti göstərir."
}

st.info(metric_descriptions[metric])


st.divider()

st.header("📈 Həftəlik DORA Trendləri")

# Tarix sütununu tarix formatına çeviririk
weekly_df["Week ending"] = pd.to_datetime(
    weekly_df["Week ending"]
)

# Komanda seçimi
selected_team = st.selectbox(
    "Komandanı seçin:",
    sorted(weekly_df["Team"].unique())
)

team_weekly = weekly_df[
    weekly_df["Team"] == selected_team
].sort_values("Week ending")

# Deployment Frequency
st.subheader("1. Həftəlik yerləşdirmə sayı")

fig3 = px.line(
    team_weekly,
    x="Week ending",
    y="Deploys",
    markers=True,
    title=f"{selected_team} - Həftəlik yerləşdirmə sayı"
)

st.plotly_chart(fig3, width="stretch")

# Lead Time
st.subheader("2. Lead Time dəyişiklikləri")

fig4 = px.line(
    team_weekly,
    x="Week ending",
    y="Average lead time hours",
    markers=True,
    title=f"{selected_team} - Lead Time"
)

st.plotly_chart(fig4, width="stretch")

# Change Failure Rate
st.subheader("3. Change Failure Rate dəyişiklikləri")

fig5 = px.line(
    team_weekly,
    x="Week ending",
    y="Change failure rate pct",
    markers=True,
    title=f"{selected_team} - Change Failure Rate"
)

st.plotly_chart(fig5, width="stretch")

# Recovery Time
st.subheader("4. Recovery Time dəyişiklikləri")

fig6 = px.line(
    team_weekly,
    x="Week ending",
    y="Time to restore hours",
    markers=True,
    title=f"{selected_team} - Recovery Time"
)

st.plotly_chart(fig6, width="stretch")


st.divider()

st.header("🎯 Komandalar üçün avtomatik tövsiyələr")

st.write(
    "Hər komandanın DORA göstəricilərinə və performans balına "
    "əsasən hazırlanmış tövsiyələr."
)

# Komandaları performans balına görə sıralayırıq
sorted_teams = df.sort_values(
    "Total_Score",
    ascending=False
)

for _, row in sorted_teams.iterrows():

    team = row["Team"]
    score = row["Total_Score"]
    level = row["Performance_Level"]
    recommendations = row["Recommendations"]

    with st.expander(
        f"📌 {team} — {level} ({score:.2f}/100)"
    ):

        st.write(f"**Komanda:** {team}")
        st.write(f"**Performans səviyyəsi:** {level}")
        st.write(f"**Ümumi bal:** {score:.2f}/100")

        st.progress(
            min(max(float(score) / 100, 0), 1)
        )

        st.subheader("İnkişaf üçün tövsiyələr")

        if pd.isna(recommendations) or not str(recommendations).strip():
            st.info("Bu komanda üçün tövsiyə mövcud deyil.")
        else:
            st.write(recommendations)


st.divider()

st.header("📄 PDF Hesabat")

st.write(
    "Komandaların DORA göstəricilərini və tövsiyələrini "
    "PDF formatında əldə edə bilərsiniz."
)


def create_pdf_report(data):

    buffer = io.BytesIO()

    pdf = SimpleDocTemplate(
        buffer,
        pagesize=landscape(A4),
        rightMargin=15 * mm,
        leftMargin=15 * mm,
        topMargin=15 * mm,
        bottomMargin=15 * mm
    )

    
   # Azərbaycan hərfləri üçün Unicode dəstəkləyən şrift
    font_path = "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"
    bold_font_path = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"

    if not os.path.exists(font_path):
        raise FileNotFoundError("DejaVu Sans şrifti tapılmadı.")

    if not os.path.exists(bold_font_path):
        raise FileNotFoundError("DejaVu Sans Bold şrifti tapılmadı.")

    pdfmetrics.registerFont(
        TTFont("ArialCustom", font_path)
)

    pdfmetrics.registerFont(
        TTFont("ArialCustom-Bold", bold_font_path)
)

    styles = getSampleStyleSheet()

    title_style = ParagraphStyle(
        "CustomTitle",
        parent=styles["Title"],
        fontName="ArialCustom-Bold",
        fontSize=19,
        alignment=TA_CENTER,
        spaceAfter=15
)

    normal_style = ParagraphStyle(
        "CustomNormal",
        parent=styles["Normal"],
        fontName="ArialCustom",
        fontSize=9,
        leading=13
)

    heading_style = ParagraphStyle(
        "CustomHeading",
         parent=styles["Heading2"],
         fontName="ArialCustom-Bold",
         fontSize=12,
         spaceBefore=10,
         spaceAfter=6
)

    story = []

    story.append(
        Paragraph(
            "DORA METRİKLƏRİ ÜZRƏ HESABAT",
            title_style
    )
)

    story.append(
        Paragraph(
            "Proqram təminatı komandalarının performans "
            "qiymətləndirilməsi",
            normal_style
    )
)

    story.append(Spacer(1, 15))


    # Ümumi məlumatlar
    story.append(
        Paragraph("Ümumi nəticələr", heading_style)
    )

    average_score = data["Total_Score"].mean()

    summary = [
        ["Komandaların sayı", "Orta performans balı"],
        [
            str(len(data)),
            f"{average_score:.2f}/100"
        ]
    ]

    summary_table = Table(
        summary,
        colWidths=[80 * mm, 80 * mm]
    )

    summary_table.setStyle(
        TableStyle([
            ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#263B55")),
            ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
            ("FONTNAME", (0, 0), (-1, -1), "ArialCustom"),
            ("FONTNAME", (0, 0), (-1, 0), "ArialCustom-Bold"),
            ("ALIGN", (0, 0), (-1, -1), "CENTER"),
            ("GRID", (0, 0), (-1, -1), 0.5, colors.grey),
            ("PADDING", (0, 0), (-1, -1), 8)
        ])
    )

    story.append(summary_table)
    story.append(Spacer(1, 15))

    # Komandaların DORA göstəriciləri
    story.append(
        Paragraph(
            "Komandaların DORA göstəriciləri",
            heading_style
        )
    )

    table_data = [[
        "Komanda",
        "Deploy/ həftə",
        "Lead Time (saat)",
        "Failure Rate (%)",
        "Recovery (saat)",
        "Bal",
        "Səviyyə"
    ]]

    for _, row in data.iterrows():

        table_data.append([
            str(row["Team"]),
            f'{row["Deployment_Frequency"]:.2f}',
            f'{row["Average_Lead_Time"]:.2f}',
            f'{row["Change_Failure_Rate"]:.2f}',
            f'{row["Average_Recovery_Time"]:.2f}',
            f'{row["Total_Score"]:.2f}',
            str(row["Performance_Level"])
        ])

    results_table = Table(
        table_data,
        colWidths=[
            27 * mm,
            27 * mm,
            30 * mm,
            30 * mm,
            27 * mm,
            20 * mm,
            25 * mm
        ],
        repeatRows=1
    )

    results_table.setStyle(
        TableStyle([
            ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#263B55")),
            ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
            ("FONTNAME", (0, 0), (-1, 0), "ArialCustom-Bold"),
            ("FONTNAME", (0, 1), (-1, -1), "ArialCustom"),
            ("FONTSIZE", (0, 0), (-1, -1), 8),
            ("GRID", (0, 0), (-1, -1), 0.5, colors.grey),
            ("ALIGN", (0, 0), (-1, -1), "CENTER"),
            ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
            ("PADDING", (0, 0), (-1, -1), 7)
        ])
    )

    story.append(results_table)
    story.append(Spacer(1, 15))

    # Avtomatik tövsiyələr
    story.append(
        Paragraph(
            "Komandalar üzrə inkişaf tövsiyələri",
            heading_style
        )
    )

    for _, row in data.iterrows():

        team = str(row["Team"])
        score = float(row["Total_Score"])
        level = str(row["Performance_Level"])
        recommendation = str(row["Recommendations"])

        story.append(
            Paragraph(
                f"<b>{team}</b> — {level} "
                f"({score:.2f}/100)",
                normal_style
            )
        )

        story.append(
            Paragraph(
                recommendation.replace("\n", "<br/>"),
                normal_style
            )
        )

        story.append(Spacer(1, 8))

    # Qiymətləndirmə haqqında qeyd
    story.append(Spacer(1, 10))

    story.append(
        Paragraph(
            "<b>Qeyd:</b> Bu layihədə istifadə olunan 100 ballıq "
            "qiymətləndirmə modeli layihə çərçivəsində müəyyən "
            "edilmiş meyarlara əsaslanır və rəsmi DORA yetkinlik "
            "qiymətləndirməsi hesab edilmir. Datasetdə məlumat "
            "olmadığı üçün dörd DORA metrikindən istifadə edilmişdir.",
            normal_style
        )
    )

    pdf.build(story)

    buffer.seek(0)

    return buffer.getvalue()


if st.button("📄 PDF hesabatı yarat"):

    try:
        pdf_file = create_pdf_report(df)

        st.download_button(
            label="⬇️ PDF hesabatı yüklə",
            data=pdf_file,
            file_name="DORA_Hesabat.pdf",
            mime="application/pdf"
        )

        st.success("PDF hesabat uğurla yaradıldı!")

    except Exception as e:
        st.error(f"PDF yaradılarkən xəta baş verdi: {e}")

 

st.divider()

st.header("📂 CSV yükləmə və avtomatik DORA analizi")

st.write(
    "Yeni CSV faylı yükləyərək komandaların DORA nəticələrini "
    "yenidən hesablaya bilərsiniz."
)

uploaded_file = st.file_uploader(
    "CSV faylını seçin",
    type=["csv"],
    key="dora_upload"
)


def calculate_uploaded_metrics(raw_df):

    required_columns = [
        "Week ending",
        "Team",
        "Deploys",
        "Failed deploys",
        "Changes merged",
        "Total lead time hours",
        "Incidents",
        "Total restore hours"
    ]

    missing = [
        col for col in required_columns
        if col not in raw_df.columns
    ]

    if missing:
        raise ValueError(
            "Çatışmayan sütunlar: " + ", ".join(missing)
        )

    raw_df = raw_df.copy()

    if raw_df.empty:
        raise ValueError("CSV faylı boşdur.")

    if raw_df["Team"].isna().any():
        raise ValueError("Komanda adı boş ola bilməz.")

    numeric_columns = [
        "Deploys",
        "Failed deploys",
        "Changes merged",
        "Total lead time hours",
        "Incidents",
        "Total restore hours"
    ]

    for col in numeric_columns:
        raw_df[col] = pd.to_numeric(
            raw_df[col], errors="coerce"
        )

    if raw_df[numeric_columns].isna().any().any():
        raise ValueError("Rəqəmsal sütunlarda boş və ya səhv məlumat var.")

    if (raw_df[numeric_columns] < 0).any().any():
        raise ValueError("Mənfi göstəricilərə icazə verilmir.")

    if (raw_df["Failed deploys"] > raw_df["Deploys"]).any():
        raise ValueError(
            "Failed deploys göstəricisi Deploys göstəricisindən böyük ola bilməz."
        )

    raw_df["Week ending"] = pd.to_datetime(
        raw_df["Week ending"], errors="raise"
    )

    grouped = raw_df.groupby("Team")

    result = grouped.agg(
        Total_Deployments=("Deploys", "sum"),
        Total_Failed_Deployments=("Failed deploys", "sum"),
        Total_Incidents=("Incidents", "sum"),
        Total_Changes=("Changes merged", "sum"),
        Total_Lead_Hours=("Total lead time hours", "sum"),
        Total_Restore_Hours=("Total restore hours", "sum"),
        Total_Weeks=("Week ending", "nunique")
    ).reset_index()

    result["Deployment_Frequency"] = (
        result["Total_Deployments"] / result["Total_Weeks"]
    )

    result["Change_Failure_Rate"] = (
        result["Total_Failed_Deployments"]
        / result["Total_Deployments"].replace(0, float("nan"))
        * 100
    ).fillna(0)

    result["Average_Lead_Time"] = (
        result["Total_Lead_Hours"]
        / result["Total_Changes"].replace(0, float("nan"))
    ).fillna(0)

    result["Average_Recovery_Time"] = (
        result["Total_Restore_Hours"]
        / result["Total_Incidents"].replace(0, float("nan"))
    ).fillna(0)

    def higher_score(value, target):
        return min(value / target, 1) * 25 if value > 0 else 0

    def lower_score(value, target):
        return 25 if value <= 0 else min(target / value, 1) * 25

    result["Deployment_Score"] = result[
        "Deployment_Frequency"
    ].apply(lambda x: higher_score(x, 10))

    result["Lead_Time_Score"] = result[
        "Average_Lead_Time"
    ].apply(lambda x: lower_score(x, 24))

    result["Failure_Rate_Score"] = result[
        "Change_Failure_Rate"
    ].apply(lambda x: lower_score(x, 10))

    result["Recovery_Score"] = result[
        "Average_Recovery_Time"
    ].apply(lambda x: lower_score(x, 2))

    result["Total_Score"] = result[
        [
            "Deployment_Score",
            "Lead_Time_Score",
            "Failure_Rate_Score",
            "Recovery_Score"
        ]
    ].sum(axis=1).round(2)

    def performance_level(score):
        if score >= 80:
            return "Yüksək"
        elif score >= 60:
            return "Yaxşı"
        elif score >= 40:
            return "Orta"
        return "Aşağı"

    result["Performance_Level"] = result[
        "Total_Score"
    ].apply(performance_level)

    def make_recommendations(row):

        recommendations = []

        if row["Deployment_Frequency"] < 10:
            recommendations.append(
                "Deployment tezliyini artırmaq."
            )

        if row["Average_Lead_Time"] > 24:
            recommendations.append(
                "Kodun hazırlanmasından istifadəyə verilməsinə qədər olan vaxtı azaltmaq."
            )

        if row["Change_Failure_Rate"] > 10:
            recommendations.append(
                "Avtomatlaşdırılmış testləri gücləndirmək və uğursuz dəyişiklikləri azaltmaq."
            )

        if row["Average_Recovery_Time"] > 2:
            recommendations.append(
                "Hadisələrə müdaxilə və bərpa prosesini sürətləndirmək."
            )

        if not recommendations:
            recommendations.append(
                "Mövcud performansı qorumaq və davamlı təkmilləşdirməni davam etdirmək."
            )

        return " ".join(recommendations)

    result["Recommendations"] = result.apply(
        make_recommendations, axis=1
    )

    return raw_df, result


if uploaded_file is not None:

    try:
        uploaded_df = pd.read_csv(uploaded_file)

        st.success("CSV faylı oxundu!")

        st.write("Məlumat sayı:", len(uploaded_df))

        st.dataframe(
            uploaded_df.head(10),
            width="stretch"
        )

        if st.button("🚀 DORA analizini həyata keçir"):

            clean_data, new_metrics = calculate_uploaded_metrics(
                uploaded_df
            )

            os.makedirs("data", exist_ok=True)

            clean_data.to_csv(
                "data/uploaded_dora_metrics.csv",
                index=False
            )

            new_metrics.to_csv(
                "data/dora_team_metrics.csv",
                index=False
            )

            conn = sqlite3.connect(DB_PATH)

            clean_data.to_sql(
                "dora_raw_data",
                conn,
                if_exists="replace",
                index=False
            )

            new_metrics.to_sql(
                "team_metrics",
                conn,
                if_exists="replace",
                index=False
            )

            conn.close()

            load_team_data.clear()
            load_weekly_data.clear()

            st.success(
                "DORA analizi tamamlandı! Yeni nəticələr SQLite bazasına yazıldı."
            )

            st.subheader("Yeni komanda nəticələri")

            st.dataframe(
                new_metrics,
                width="stretch"
            )

          

    except Exception as e:
        st.error(f"Analiz zamanı xəta: {e}")


