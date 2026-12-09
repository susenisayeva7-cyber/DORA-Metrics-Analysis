import pandas as pd

df = pd.read_csv("data/dora-metrics-template.csv")
print("Ümumi həftə sayı:", df["Week ending"].nunique())
print(df.groupby("Team")["Week ending"].nunique())

"""print("DATASETİN İLK 5 SƏTRİ:")
print(df.head())

print("\nDATASET HAQQINDA MƏLUMAT:")
print(df.info())

print("\nSÜTUNLAR:")
print(df.columns.tolist())

print("\nSƏTİR VƏ SÜTUN SAYI:")
print(df.shape) """

"""# 1. Tarix sütununun formatını dəyişirik
df["Week ending"] = pd.to_datetime(df["Week ending"])

# 2. Boş məlumatların yoxlanılması
print("\n===== BOŞ MƏLUMATLAR =====")
print(df.isnull().sum())

# 3. Təkrarlanan sətirlərin yoxlanılması
print("\n===== TƏKRARLANAN SƏTİRLƏR =====")
print(df.duplicated().sum())

# 4. Komandaların sayı
print("\n===== KOMANDALAR =====")
print(df["Team"].unique())

print("\nKomandaların sayı:", df["Team"].nunique())

# 5. Hər komandaya aid məlumatların sayı
print("\n===== KOMANDALAR ÜZRƏ QEYDLƏR =====")
print(df["Team"].value_counts())

# 6. Tarix aralığı
print("\n===== TARİX ARALIĞI =====")
print("Başlanğıc:", df["Week ending"].min())
print("Son tarix:", df["Week ending"].max())

# 7. Ədədi sütunların statistikası
print("\n===== STATİSTİK GÖSTƏRİCİLƏR =====")
print(df.describe())"""

# ===== DATA CLEANING =====

# Tarix sütununun formatı artıq dəyişdirilib

# Ədədi sütunları müəyyən edirik
numeric_columns = [
    "Deploys",
    "Failed deploys",
    "Changes merged",
    "Total lead time hours",
    "Incidents",
    "Total restore hours",
    "Change failure rate pct",
    "Average lead time hours",
    "Time to restore hours"
]

"""# Mənfi qiymətlərin yoxlanılması
print("\n===== MƏNFI QİYMƏTLƏR =====")
print((df[numeric_columns] < 0).sum())

# Uğursuz deployment sayının ümumi deployment sayından
# böyük olub-olmadığını yoxlayırıq
print("\n===== DEPLOYMENT YOXLAMASI =====")
print(
    df[df["Failed deploys"] > df["Deploys"]]
)

# Təmizlənmiş məlumatı saxlayırıq
df.to_csv(
    "data/dora_metrics_cleaned.csv",
    index=False
)

print("\nTəmizlənmiş dataset uğurla saxlanıldı!")"""

# ===== DORA METRICS CALCULATION =====

team_metrics = df.groupby("Team").agg(
    Total_Deployments=("Deploys", "sum"),
    Total_Failed_Deployments=("Failed deploys", "sum"),
    Total_Incidents=("Incidents", "sum"),
    Total_Changes=("Changes merged", "sum"),
    Total_Lead_Hours=("Total lead time hours", "sum"),
    Total_Restore_Hours=("Total restore hours", "sum")
).reset_index()

# Deployment Frequency
team_metrics["Deployment_Frequency"] = (
    team_metrics["Total_Deployments"] / 26
)

# Change Failure Rate
team_metrics["Change_Failure_Rate"] = (
    team_metrics["Total_Failed_Deployments"]
    / team_metrics["Total_Deployments"].replace(0, float("nan"))
) * 100

# Lead Time for Changes
team_metrics["Average_Lead_Time"] = (
    team_metrics["Total_Lead_Hours"]
    / team_metrics["Total_Changes"].replace(0, float("nan"))
)

# Time to Restore
team_metrics["Average_Recovery_Time"] = (
    team_metrics["Total_Restore_Hours"]
    / team_metrics["Total_Incidents"].replace(0, float("nan"))
)

print("\n===== DORA METRİKLƏRİ =====")
print(team_metrics.round(2).to_string(index=False))

team_metrics.to_csv(
    "data/dora_team_metrics.csv",
    index=False
)

print("\nDORA metrikaları yenidən hesablandı!")


# ===== TEAM PERFORMANCE SCORING =====

# Yüksək olması yaxşı olan göstərici
def higher_is_better(value, target):
    if pd.isna(value) or value <= 0:
        return 0
    return min(value / target, 1) * 25


# Aşağı olması yaxşı olan göstərici
def lower_is_better(value, target):
    if pd.isna(value):
        return 0
    if value <= 0:
        return 25
    return min(target / value, 1) * 25


# Hər metrikaya görə bal
team_metrics["Deployment_Score"] = (
    team_metrics["Deployment_Frequency"]
    .apply(lambda x: higher_is_better(x, 10))
)

team_metrics["Lead_Time_Score"] = (
    team_metrics["Average_Lead_Time"]
    .apply(lambda x: lower_is_better(x, 24))
)

team_metrics["Failure_Rate_Score"] = (
    team_metrics["Change_Failure_Rate"]
    .apply(lambda x: lower_is_better(x, 10))
)

team_metrics["Recovery_Score"] = (
    team_metrics["Average_Recovery_Time"]
    .apply(lambda x: lower_is_better(x, 2))
)


# Ümumi bal
team_metrics["Total_Score"] = (
    team_metrics["Deployment_Score"]
    + team_metrics["Lead_Time_Score"]
    + team_metrics["Failure_Rate_Score"]
    + team_metrics["Recovery_Score"]
).round(2)


# Performans səviyyəsi
def evaluate_team(score):
    if score >= 80:
        return "Yüksək"
    elif score >= 60:
        return "Yaxşı"
    elif score >= 40:
        return "Orta"
    else:
        return "Aşağı"


team_metrics["Performance_Level"] = (
    team_metrics["Total_Score"].apply(evaluate_team)
)


# Nəticələr
print("\n===== KOMANDALARIN QİYMƏTLƏNDİRİLMƏSİ =====")

print(
    team_metrics[
        [
            "Team",
            "Deployment_Score",
            "Lead_Time_Score",
            "Failure_Rate_Score",
            "Recovery_Score",
            "Total_Score",
            "Performance_Level"
        ]
    ].round(2).to_string(index=False)
)


# Nəticələri saxlamaq
team_metrics.to_csv(
    "data/dora_team_metrics.csv",
    index=False
)

print("\nKomandaların qiymətləndirilməsi tamamlandı!")

# ===== AUTOMATIC RECOMMENDATIONS =====

def generate_recommendations(row):

    recommendations = []

    if row["Deployment_Frequency"] < 10:
        recommendations.append(
            "Deployment tezliyini artırmaq lazımdır."
        )

    if row["Average_Lead_Time"] > 24:
        recommendations.append(
            "Kod dəyişikliklərinin çatdırılma müddətini azaltmaq lazımdır."
        )

    if row["Change_Failure_Rate"] > 10:
        recommendations.append(
            "Avtomatlaşdırılmış testləri gücləndirmək lazımdır."
        )

    if row["Average_Recovery_Time"] > 2:
        recommendations.append(
            "İnsidentlərə müdaxilə və bərpa prosesini sürətləndirmək lazımdır."
        )

    if not recommendations:
        recommendations.append(
            "Komanda bütün müəyyən edilmiş hədəflərə çatır. "
            "Mövcud performansı qorumaq lazımdır."
        )

    return recommendations


team_metrics["Recommendations"] = team_metrics.apply(
    generate_recommendations,
    axis=1
)

print("\n===== KOMANDALAR ÜZRƏ TÖVSİYƏLƏR =====")

for _, row in team_metrics.iterrows():

    print(f"\nKomanda: {row['Team']}")
    print(f"Bal: {row['Total_Score']}")
    print(f"Səviyyə: {row['Performance_Level']}")

    for recommendation in row["Recommendations"]:
        print("-", recommendation)


# Nəticələri yenidən saxla
team_metrics.to_csv(
    "data/dora_team_metrics.csv",
    index=False
)

print("\nAvtomatik tövsiyələr yaradıldı!")
