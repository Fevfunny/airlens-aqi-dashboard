# AirLens: AQI Monitoring & Analytics Dashboard

AirLens is an interactive dashboard built with Python and Streamlit. It turns air quality records into easy-to-read charts, tables and summaries.

## Features

| Page | What you can do |
|---|---|
| **Home** | See totals, the yearly AQI trend and country rankings |
| **Dataset Overview** | Filter by status, search a city, choose columns and download CSV |
| **Country & City Spotlight** | Compare the five cities of a country |
| **Yearly Trends** | View mean, median, IQR band, year-on-year change and a heatmap |
| **Sources & Status** | Compare seven pollution sources and their status mix |
| **Pollutant Lab** | Study correlations and get a simple linear AQI estimate |

Country and year filters are available in the sidebar.

## Tech stack

Python, Streamlit, Pandas, NumPy and Matplotlib.

## Dataset

`air_quality_dataset.csv` has 10,000 records covering 10 countries and 50 cities from 2018 to 2026.

Columns: `Country`, `City`, `Year`, `AQI_Level`, `PM2_5`, `PM10`, `NO2`, `CO_Level`, `Pollution_Source`, `Air_Quality_Status`.

> **Note:** The original source of this dataset is not documented. Treat the results as analysis of sample data, not official air quality figures.

## Getting started

You need Python 3.9 or later.

```bash
git clone https://github.com/YOUR-USERNAME/YOUR-REPOSITORY.git
cd YOUR-REPOSITORY
pip install streamlit pandas numpy matplotlib
streamlit run app.py
```

The app opens in your browser, usually at `http://localhost:8501`.

## Project structure

```
├── app.py                    # Dashboard code
├── air_quality_dataset.csv   # Data used by the app
└── README.md
```

## Limitations

- Uses a fixed CSV file, not live data.
- The AQI estimator is a straight-line fit on one pollutant, not a forecast.
- The AQI status bands follow the dataset and differ from official national scales.

## Future improvements

- Live air quality API
- Database storage
- Machine learning forecasts
- Map view and health advice

## Author

**Nilesh Ramvir**, BCA (Hons.)

Developed as an On-the-Job Training project.


🔗 **Live Demo:** [https://airlens-aqi-dashboard.streamlit.app/](https://airlens-aqi-dashboard.streamlit.app/)
