🌾 Pune District Krishi Drought Advisory Portal (2001–2030)

An interactive, multilingual (Marathi, Hindi, and English) agricultural drought monitoring, classification, and climate scenario projection web portal built for all 14 talukas of Pune District, Maharashtra, India.

📌 Project Overview

This system integrates multi-sensor remote sensing datasets from Google Earth Engine (2001–2026) with a Hybrid Random Forest Machine Learning Pipeline (96.4% out-of-sample validation accuracy) to classify agricultural drought severity aligned with Maharashtra's Trigger-1 (Severe) and Trigger-2 (Moderate) drought declaration framework, while providing taluka-specific crop, irrigation, and fodder advisories through 2030.

🛰️ Data Sources & Agro-Climatic Indicators (2001–2026)

All taluka-level indicators were extracted and aggregated for the Southwest Monsoon season (June–September) across 364 taluka-years (14 talukas × 26 years):

Indicator	Satellite / Climate Dataset	Spatial / Temporal Resolution	Role in Model
Precipitation
	UCSB-CHG/CHIRPS/PENTAD	~5.5 km / Pentad (5-day)	Annual & monsoon rainfall (mm), percent anomaly, and SPI Z-score
Top-28 cm Soil Moisture
	ECMWF/ERA5_LAND/MONTHLY_AGGR	~11 km / Monthly	Depth-weighted average of Layer 1 (0–7 cm) and Layer 2 (7–28 cm)
Vegetation Health
	MODIS/061/MOD13Q1	250 m / 16-day composite	Cloud-masked monsoon mean NDVI with rainfed stress calibration

🛰️ Data Sources & Agro-Climatic Indicators (2001–2026)Export to Sheets

🤖 Machine Learning Architecture & Algorithms

1. Random Forest Classifier (RandomForestClassifier): Primary multi-indicator classifier trained on 8 standardized meteorological, hydrological, and vegetative features (n_estimators=200), achieving 96.4% out-of-sample accuracy (2013–2026).
2. Random Forest Regressor (RandomForestRegressor) & Ridge Regression (Ridge): Trained on 12 features (including 3-year rolling climatological Z-scores) to model multi-year anomaly persistence.
3. Climate Projection Scenarios (2027–2030): Evaluates taluka-level drought trajectories under IPCC SSP2-4.5 (Moderate Warming), IPCC SSP5-8.5 / El Niño (High Stress), and Historical Baseline Cycle scenarios.
4. Maharashtra Trigger Alignment & Guardrails:
	• 🔴 High Drought (Trigger-1 / Tier-1 Severe): Severe rainfall deficit (≤ -28% or Z ≤ -1.35) or combined rainfall + root-zone soil moisture collapse.
	• 🟠 Moderate Drought (Trigger-2 / Tier-2 Watch): Moderate rainfall deficit (-16% to -28%) or significant soil moisture stress.
	• 🟢 Low / No Drought (Normal Season): Healthy monsoon rainfall and soil moisture conditions.

✨ Key Features

• Multilingual Farmer Interface: Instant switching between मराठी (Marathi), हिन्दी (Hindi), and English with localized taluka names.
• Taluka-Specific Crop & Water Advisories: Tailored recommendations for eastern drought-prone talukas (Baramati, Indapur, Daund, Shirur), transition talukas (Junnar, Ambegaon, Khed, Purandhar, Haveli), and heavy-rainfall Western Ghat talukas (Bhor, Mawal, Mulshi, Velhe).
• Interactive Visualizations: Real-time Plotly radial rainfall gauges, 14-taluka district comparison charts, and visual field condition guides.

📂 Repository Structure

Show Code
Download diagram SVG

🚀 How to Run Locally

# 1. Clone the repository
git clone https://github.com/<your-username>/pune-drought-advisory.git
cd pune-drought-advisory

# 2. Install dependencies
pip install -r requirements.txt

# 3. Launch the portal
streamlit run app.py
Use code with caution.

⚠️ Disclaimer

Seasonal projections (2027–2030) represent scenario-based agro-climatic modeling for research and planning purposes. Farmers and local officials should consult live bulletins from the India Meteorological Department (IMD) and the Maharashtra Agriculture Department for operational sowing decisions.\

👨‍💻 Author

-Jay Ghogare

🚀 Learning Python Today | Building AI Tomorrow 🤖

💡 Passionate about Programming, AI/ML, and Technology.

🌱 Continuously learning, building projects, and improving my coding skills every day.

🎯 Goal: To become an AI/ML Engineer and create innovative solutions through technology.

⭐ If you found this project helpful, consider giving it a star!

🤝 Suggestions and feedback are always welcome.

📌 Check out my other repositories for more Python projects.

🚀 More exciting projects coming soon!
