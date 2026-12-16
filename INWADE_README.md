# ⚡ INWADE — Invisible Energy Waste Detection

**Explainable energy intelligence for smarter and more sustainable infrastructure.**

INWADE is a web-based energy analytics and simulation platform developed by Team SkillIssue during a 24-hour hackathon. It identifies potential hidden energy inefficiencies by learning historical hourly consumption patterns, detecting deviations from expected usage, and simulating equipment operation during periods associated with low or unusual consumption behavior.

Rather than relying on black-box AI or live IoT infrastructure, INWADE uses interpretable statistical analysis and rule-based behavioral modeling to support energy audits and infrastructure optimization.

## 🎯 Problem Statement

Infrastructure energy waste is not always visible through obvious consumption spikes. Off-hour electricity usage, unnecessary equipment operation, partial loads and repeated deviations from normal behavior can go unnoticed in conventional monitoring.

INWADE evaluates energy consumption against historical time-based baselines and highlights patterns that merit further investigation.

## 🚀 Key Features

### 📊 Historical Energy Analysis

- Upload historical energy datasets in CSV or Excel (.xlsx) format.
- Automatically detect timestamp and energy consumption columns.
- Clean invalid timestamps and non-numeric consumption readings.
- Analyze hourly average consumption and standard deviation using Pandas.
- Detect peak and lowest usage hours.
- Flag abnormal deviations from typical hourly consumption.
- Display measured versus expected consumption and deviation severity.
- Generate hourly consumption visualizations using Matplotlib.
- Save the learned hourly behavior profile as JSON for subsequent simulation.

### 🕒 Behavioral Energy Profiling

The statistical engine classifies each hour into four behavioral categories:

| Category | Interpretation |
| --- | --- |
| UNOCCUPIED | Lower-than-typical average usage with relatively low variability |
| SUSPICIOUS | Higher-than-typical average usage with relatively low variability |
| OCCUPIED | Comparatively high usage variability |
| TRANSITION | Other usage patterns |

These categories are inferred from aggregate energy statistics. They are not verified measurements of physical occupancy.

### 💡 Real-Time Monitoring Simulation

- Select a simulated hour of the day.
- Toggle lighting and air-conditioning equipment states.
- Retrieve the hour's learned behavioral classification.
- Check equipment states during unoccupied or suspicious periods.
- Display potential energy waste alerts and a suggested monitoring interval.

The simulation uses **15-minute intervals for unoccupied periods** and **30-minute intervals for suspicious periods** as displayed recommendations. It does not automatically poll devices or connect to real IoT sensors.

## 🧠 Technology Stack

| Component | Technology |
| --- | --- |
| Programming Language | Python |
| Backend | Flask |
| Data Processing | Pandas |
| Data Visualization | Matplotlib |
| Excel Support | openpyxl |
| Frontend | HTML, CSS, JavaScript |
| UI Styling | Tailwind CSS (CDN) |
| Templating | Jinja2 |
| Behavior Profile | JSON |
| Data Sources | CSV and Excel datasets |

## 🏗️ System Architecture

```mermaid
flowchart TD
    A[Infrastructure Access Interface] --> B[Select Analysis Mode]
    B --> C[Historical Analysis]
    B --> D[Real-Time Simulation]
    C --> E[CSV or Excel Upload]
    E --> F[Data Validation and Cleaning]
    F --> G[Pandas Hourly Statistical Analysis]
    G --> H[Behavior Classification]
    G --> I[Baseline-Based Anomaly Detection]
    G --> J[Matplotlib Dashboard]
    H --> K[JSON Behavior Profile]
    I --> J
    D --> L[Simulated Hour and Equipment States]
    K --> M[Rule-Based Waste Detection API]
    L --> M
    M --> N[Simulation Status and Waste Alert]
```

## ⚙️ Analytical Methodology

### 1. Historical Baseline

Each consumption reading is grouped by its hour of the day. The mean consumption for an hour becomes its expected usage baseline.

```text
Expected Consumption(h) = Mean of historical readings at hour h
```

### 2. Behavioral Classification

For each hour, the system calculates mean consumption and standard deviation. These are compared with the overall mean of hourly averages and the overall mean of hourly standard deviations to classify the usage behavior.

### 3. Deviation Detection

A reading is evaluated against its expected hourly consumption.

```text
Deviation = Actual Consumption - Expected Hourly Consumption
Threshold = 0.25 × Mean of Hourly Average Consumption

Anomaly if |Deviation| > Threshold
```

The dashboard reports the total anomaly count and displays the first 10 detected deviations, with timestamp, actual consumption, typical consumption and a severity note.

Severity is determined by the absolute percentage deviation from expected consumption:

| Severity | Percentage deviation |
| --- | --- |
| Mild | Below 25% |
| Moderate | 25% to below 50% |
| Severe | 50% or above |

The threshold is a prototype heuristic, not a calibrated guarantee of actual energy waste.

### 4. Equipment-State Simulation

The learned profile is saved in `output/behavior_profile.json`. The simulation compares a selected hour and simulated light/AC states with the stored behavior category. If equipment is switched on during a suspicious or unoccupied interval, the system displays a potential energy waste alert.

## 📈 Dataset and Project Achievement

| Metric | Details |
| --- | --- |
| Development Time | 24-hour hackathon |
| Example Dataset | AEP Hourly Energy Consumption |
| Valid AEP Records | 121,273 |
| Analytics | Hourly baselines, variability, deviations and load trends |
| Monitoring Modes | Historical analysis and equipment-state simulation |

The included AEP dataset uses the columns `Datetime` and `AEP_MW`. Its valid record count was verified from the supplied project files. The prototype analyzes historical data without requiring continuous IoT connectivity.

## 📁 Project Structure

```text
INWADE/
├── app.py
├── requirements.txt
├── templates/
│   ├── loginpg.html
│   ├── mode_select.html
│   ├── upload.html
│   ├── dashboard.html
│   └── simulation.html
├── static/
│   └── plots/
│       └── hourly_usage.png
├── output/
│   └── behavior_profile.json
├── uploads/
│   └── AEP_hourly.csv
└── README.md
```

Additional CSV datasets are present in the supplied project; they may need column names adjusted to match the application's automatic detection logic.

## 🛠️ Installation and Setup

### Prerequisites

- Python 3
- pip
- Git

### 1. Clone the repository

```bash
git clone https://github.com/YOUR_USERNAME/INWADE.git
cd INWADE
```

Replace `YOUR_USERNAME` with your GitHub username.

### 2. Create a virtual environment

```bash
python -m venv venv
```

Activate on Windows:

```powershell
.\venv\Scripts\activate
```

Activate on macOS/Linux:

```bash
source venv/bin/activate
```

### 3. Install dependencies

```bash
pip install -r requirements.txt
pip install matplotlib
```

Matplotlib is imported by the application but is missing from the original requirements file. Install it separately or add it to `requirements.txt`.

### 4. Start the Flask application

```bash
python app.py
```

Open http://127.0.0.1:5000 in your browser.

### 5. Run the analysis

1. Open the infrastructure access screen and enter demo information.
2. Select **Historical Analysis**.
3. Upload the included `uploads/AEP_hourly.csv` or a compatible dataset.
4. Review hourly consumption trends and detected anomalies.
5. Return to mode selection and select **Real-Time Monitoring**.
6. Choose an hour, toggle the light or AC controls and run a simulation check.

Run historical analysis first to generate the profile used by the simulation.

### Input Format

A dataset should contain a recognizable timestamp column and energy consumption column. For example:

```csv
Datetime,AEP_MW
2025-01-01 00:00:00,1200
2025-01-01 01:00:00,1150
2025-01-01 02:00:00,1100
```

Use consistent units and sufficiently representative historical records. The example above is illustrative only.

## 🔌 API and Application Routes

| Method | Route | Purpose |
| --- | --- | --- |
| GET | `/` | Infrastructure access interface |
| GET | `/mode` | Analysis mode selection |
| GET / POST | `/upload` | Dataset upload |
| GET | `/dashboard/<filename>` | Historical analytics dashboard |
| GET | `/simulation` | Energy waste simulation |
| POST | `/api/check` | Rule-based equipment-state evaluation |

Example request body for the simulation API:

```json
{
  "hour": 2,
  "light": true,
  "ac": false
}
```

The response depends on the saved hourly behavior profile.

## 🌱 Potential Applications

- Commercial buildings and corporate campuses
- Educational institutions
- Smart infrastructure
- Energy audits and facility management
- Sustainability initiatives
- Industrial energy monitoring

## 🔮 Future Enhancements

- Sensor and smart-meter integration for real monitoring.
- Secure server-side authentication and access control.
- Weather, occupancy and operating schedule integration.
- Configurable anomaly thresholds and multi-building analysis.
- Automated energy audit reporting and energy-saving estimates.
- Validated occupancy models and more robust anomaly detection.
- Secure file handling, tests and production deployment.

## 👥 Team SkillIssue

- [Kasturi Kathare](https://www.linkedin.com/in/kasturi-kathare-582318339/)
- [Vinaya Kamble](https://www.linkedin.com/in/vinaya-kamble-72727a312/)
- Ashvi Sachan

Built collaboratively as a 24-hour hackathon project.

## 📌 Project Status

INWADE is an academic development prototype. The access screen validates fields in the browser and stores information locally; it does not implement secure authentication. The Flask server runs in debug mode for local development. The current detection logic identifies possible inefficiencies, not independently verified energy waste or actual energy savings.

Before publishing, remove personal login records such as `login_data.json`, review dataset redistribution permissions, and avoid committing private or sensitive files.

**Learn from the past. Detect the invisible. Optimize the future.**
