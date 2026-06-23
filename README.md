# 🏨 Rate Matching Dashboard

A powerful Streamlit dashboard for analyzing competitive OTA (Online Travel Agency) rate matching data across MakeMyTrip (MMT), Goibibo, Yatra, Cleartrip, Ixigo, Agoda, Booking.com, and EaseMyTrip.

## 📊 Features

- **KPI Cards** — Total MMT Spend, Sum of Delta, Parity Rate, Avg Delta, Max Delta
- **Best Fare Analysis** — Which OTA offers the cheapest rates most often
- **Worst Fare Analysis** — Which OTA is most expensive most often
- **Availability Charts** — NF (Not Found) and RNF (Rate Not Found) per OTA
- **Donut Charts** — Market share breakdown by best/worst fare
- **Daily Trends** — Delta and parity rate over time
- **OTA Summary Table** — Comprehensive comparison across all 8 platforms
- **Top Hotels** — Hotels with highest spend & worst rate disparity
- **Sidebar Filters** — Filter by OTA, date range, and hotel

## 🚀 Run Locally

```bash
pip install -r requirements.txt
streamlit run app.py
```

## 🌐 Deploy on Streamlit Cloud

1. Push this repo to GitHub
2. Go to [share.streamlit.io](https://share.streamlit.io)
3. Connect your GitHub account
4. Select this repository → `app.py` → Deploy!

## 📁 Data

The dashboard reads from `data.xlsx` (Rate Matching Tracker) placed in the root of the repository.

## 🛠️ Tech Stack

- **Streamlit** — UI framework
- **Plotly** — Interactive charts
- **Pandas** — Data processing
- **OpenPyXL** — Excel file reading
