from flask import Flask, render_template, request, redirect, url_for, jsonify
import pandas as pd
import matplotlib.pyplot as plt
import os
import json
import datetime

# ================== APP INIT ==================
app = Flask(__name__)

# ================== FOLDERS ==================
UPLOAD_FOLDER = "uploads"
PLOT_FOLDER = "static/plots"
OUTPUT_FOLDER = "output"

os.makedirs(UPLOAD_FOLDER, exist_ok=True)
os.makedirs(PLOT_FOLDER, exist_ok=True)
os.makedirs(OUTPUT_FOLDER, exist_ok=True)

app.config["UPLOAD_FOLDER"] = UPLOAD_FOLDER

# ================== HELPERS ==================
def find_column(df, keywords):
    for col in df.columns:
        for key in keywords:
            if key in col.lower():
                return col
    return None

# ================== LOGIN ==================
@app.route("/")
def login():
    return render_template("loginpg.html")

@app.route("/login", methods=["POST"])
def login_submit():
    return redirect("/mode")

# ================== MODE SELECT ==================
@app.route("/mode")
def mode_select():
    return render_template("mode_select.html")

# ================== UPLOAD (HISTORICAL MODE) ==================
@app.route("/upload", methods=["GET", "POST"])
def upload():

    if request.method == "POST":

        if "file" not in request.files:
            return "No file uploaded", 400

        file = request.files["file"]

        if file.filename == "":
            return "No selected file", 400

        filepath = os.path.join(app.config["UPLOAD_FOLDER"], file.filename)
        file.save(filepath)

        return redirect(url_for("dashboard", filename=file.filename))

    return render_template("upload.html")

# ================== DASHBOARD ==================
@app.route("/dashboard/<filename>")
def dashboard(filename):

    filepath = os.path.join(app.config["UPLOAD_FOLDER"], filename)

    # ---------- Load dataset ----------
    if filename.endswith(".csv"):
        df = pd.read_csv(filepath)
    elif filename.endswith(".xlsx"):
        df = pd.read_excel(filepath)
    else:
        return "Unsupported file type", 400

    time_col = find_column(df, ["datetime", "timestamp", "time", "date"])
    energy_col = find_column(df, ["aep", "mw", "power", "energy", "usage", "kwh"])

    if not time_col or not energy_col:
        return f"Required columns not found: {list(df.columns)}", 400

    df = df.rename(columns={
        time_col: "Timestamp",
        energy_col: "Consumption"
    })

    df["Timestamp"] = pd.to_datetime(df["Timestamp"], errors="coerce")
    df["Consumption"] = pd.to_numeric(df["Consumption"], errors="coerce")
    df = df.dropna()

    if df.empty:
        return "No valid data after cleaning", 400

    # ---------- HUMAN BEHAVIOR LEARNING ----------
    df["hour"] = df["Timestamp"].dt.hour

    hourly_avg = df.groupby("hour")["Consumption"].mean()
    hourly_std = df.groupby("hour")["Consumption"].std()

    global_mean = hourly_avg.mean()
    global_std = hourly_std.mean()

    behavior_by_hour = {}
    unoccupied_hours = []
    suspicious_hours = []

    for hour in range(24):
        mean_val = hourly_avg.get(hour, global_mean)
        std_val = hourly_std.get(hour, global_std)

        if mean_val < global_mean and std_val < global_std:
            behavior = "UNOCCUPIED"
            unoccupied_hours.append(hour)
        elif mean_val > global_mean and std_val < global_std:
            behavior = "SUSPICIOUS"
            suspicious_hours.append(hour)
        elif std_val >= global_std:
            behavior = "OCCUPIED"
        else:
            behavior = "TRANSITION"

        behavior_by_hour[str(hour)] = behavior

    # ---------- SAVE BEHAVIOR PROFILE ----------
    with open(os.path.join(OUTPUT_FOLDER, "behavior_profile.json"), "w") as f:
        json.dump({
            "behavior_by_hour": behavior_by_hour,
            "unoccupied_hours": unoccupied_hours,
            "suspicious_hours": suspicious_hours
        }, f, indent=2)

    # ---------- DEVIATION / ANOMALY DETECTION ----------
    df["expected"] = df["hour"].map(hourly_avg)
    df["deviation"] = df["Consumption"] - df["expected"]

    threshold = 0.25 * hourly_avg.mean()
    anomalies = df[abs(df["deviation"]) > threshold]

    deviations = []
    for _, r in anomalies.head(10).iterrows():
        percent = ((r["Consumption"] - r["expected"]) / r["expected"]) * 100
        direction = "Above typical" if percent > 0 else "Below typical"

        severity = (
            "Mild" if abs(percent) < 25 else
            "Moderate" if abs(percent) < 50 else
            "Severe"
        )

        deviations.append({
            "timestamp": r["Timestamp"].strftime("%Y-%m-%d %H:%M"),
            "measured": round(r["Consumption"], 2),
            "typical": round(r["expected"], 2),
            "note": f"{severity} deviation ({direction}, {round(abs(percent),1)}%)"
        })

    # ---------- PLOT ----------
    plot_path = os.path.join(PLOT_FOLDER, "hourly_usage.png")

    plt.figure(figsize=(10, 4), facecolor="#F1EDE1")
    ax = plt.gca()
    ax.set_facecolor("#F1EDE1")
    hourly_avg.plot(ax=ax)
    ax.set_xlabel("Hour of Day")
    ax.set_ylabel("Average Load")
    plt.tight_layout()
    plt.savefig(plot_path, facecolor="#F1EDE1")
    plt.close()

    # ---------- SUMMARY + OBSERVATIONS ----------
    summary = (
        f"Analyzed {len(df)} records. "
        f"Average energy consumption: {round(df['Consumption'].mean(), 2)}."
    )

    key_findings = [
        f"Peak usage occurs at hour {hourly_avg.idxmax()}",
        f"Lowest usage occurs at hour {hourly_avg.idxmin()}",
        f"{len(anomalies)} anomalous consumption events detected",
        f"{len(unoccupied_hours)} hours classified as unoccupied"
    ]

    return render_template(
        "dashboard.html",
        summary=summary,
        plot_file="plots/hourly_usage.png",
        key_findings=key_findings,
        deviations=deviations
    )

# ================== SIMULATION PAGE ==================
@app.route("/simulation")
def simulation():
    return render_template("simulation.html")

# ================== REAL-TIME CHECK API ==================
@app.route("/api/check", methods=["POST"])
def api_check():

    data = request.get_json()

    light_on = data.get("light", False)
    ac_on = data.get("ac", False)

    # Use simulated hour if provided
    now_hour = int(data.get("hour", datetime.datetime.now().hour))

    try:
        with open(os.path.join(OUTPUT_FOLDER, "behavior_profile.json")) as f:
            behavior = json.load(f)["behavior_by_hour"]
    except:
        behavior = {}

    mode = behavior.get(str(now_hour), "UNKNOWN")

    # Only check during unoccupied or suspicious periods
    if mode not in ["UNOCCUPIED", "SUSPICIOUS"]:
        return jsonify({
            "hour": now_hour,
            "mode": mode,
            "checking": False,
            "message": "Occupied — monitoring paused"
        })

    interval = 15 if mode == "UNOCCUPIED" else 30

    waste = False
    notify = False
    message = "No energy waste detected"

    if light_on or ac_on:
        waste = True
        notify = True
        message = f"⚠ Energy waste detected during {mode} period"

    return jsonify({
        "hour": now_hour,
        "mode": mode,
        "checking": True,
        "interval_minutes": interval,
        "light_on": light_on,
        "ac_on": ac_on,
        "waste": waste,
        "notify": notify,
        "message": message
    })

# ================== RUN ==================
if __name__ == "__main__":
    app.run(debug=True)
