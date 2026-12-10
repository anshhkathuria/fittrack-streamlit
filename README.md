# FitTrack — Personal Fitness & Hydration Tracker

An interactive fitness web application built with **Python** and **Streamlit** for **MCA 411-2 (Python Programming — ESE II)**.

## Features
- **Dashboard**: Overall workout KPIs, today's activity & goal progress bars, 7-day Fitness Performance chart, Category Breakdown, Daily Steps, Water Tracker, Personal Records, and 1RM Predictor.
- **Add Workout**: Log multi-exercise workout sessions with sets, reps, duration, calories, and steps.
- **Fitness Goals**: Customize and save daily targets (`goals.json`).
- **BMI Calculator**: Interactive height (ft/in) and weight (kg) sliders with BMI category feedback.
- **Analytics**: Interactive Plotly visualizations (Pie, Bar, Line, Area) and CSV export.

## Project Structure
- `app.py` — Main Streamlit application
- `style.css` — Custom dark glassmorphism theme
- `effects.html` — Three.js 3D wireframe background & cursor sparkle effects
- `workouts.csv`, `water.csv`, `goals.json` — Local persistent data storage
- `requirements.txt` — Python dependencies

## Run Locally
```bash
pip install -r requirements.txt
streamlit run app.py
```
