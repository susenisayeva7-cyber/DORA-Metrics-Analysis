-- 1. Komandaların ümumi performans balına görə sıralanması

SELECT
    Team,
    Total_Score,
    Performance_Level
FROM team_metrics
ORDER BY Total_Score DESC;

-- 2. Komandaların deployment göstəricilərinin müqayisəsi

SELECT
    Team,
    Total_Deployments,
    Total_Failed_Deployments,
    Deployment_Frequency,
    Change_Failure_Rate
FROM team_metrics
ORDER BY Deployment_Frequency DESC;

-- 3. Komandaların çatdırılma və bərpa müddətlərinin təhlili

SELECT
    Team,
    Average_Lead_Time,
    Average_Recovery_Time,
    Total_Incidents
FROM team_metrics
ORDER BY Average_Lead_Time DESC;