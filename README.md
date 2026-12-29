# 🎮 NEXUS Gaming Intelligence

### 🚀 AI-Powered Gaming Performance Prediction & Intelligent Game Recommendation Platform

\<p align="center">
&#x20; \<b>Discover Games. Predict Performance. Upgrade Your Gaming Experience.\</b>
\</p>

---

## 🌟 About The Project

**NEXUS Gaming Intelligence** is an AI-powered gaming intelligence platform designed to help gamers discover games that match their PC hardware and predict gaming performance using Machine Learning.

The platform combines Artificial Intelligence, Machine Learning, and modern web technologies to provide intelligent FPS predictions, hardware-based game recommendations, and similar game discovery.

Whether you want to know how a game might perform on your PC or discover games compatible with your hardware, NEXUS makes gaming decisions smarter and easier.

## 📸 Project Preview



*The NEXUS Gaming Intelligence interface and its intelligent gaming features.*

## ✨ Key Features

🎯 **AI FPS Predictor**

- Predicts estimated FPS using a Random Forest Machine Learning model.
- Uses GPU benchmark scores and RAM information.
- Displays model validation information.

🎮 **Smart Game Finder**

- Discovers games based on selected hardware.
- Ranks games using estimated FPS.
- Supports GPU, RAM, and processor selection.

🧠 **Similar Games Recommendation**

- Uses the K-Nearest Neighbors (KNN) algorithm.
- Finds games with similar hardware requirements.
- Helps users discover more compatible games.

⚙️ **Hardware Compatibility**

- GPU-based performance analysis.
- RAM requirement comparison.
- CPU requirement information.
- Hardware-based game discovery.

🖼️ **Dynamic Game Cover Images**

- Retrieves game cover images through Steam search.
- Caches previously retrieved images.
- Displays fallback designs when images are unavailable.

💾 **Persistent Machine Learning Model**

- Saves the trained model using Joblib.
- Loads the existing model on subsequent launches.
- Automatically retrains when source datasets change.

🎨 **Modern Gaming Interface**

- Gaming-themed user interface.
- Responsive web design.
- Interactive controls and recommendations.

## 🛠️ Technologies Used

| Technology      | Purpose                   |
| --------------- | ------------------------- |
| 🐍 Python       | Core programming          |
| 🌐 Flask        | Backend web framework     |
| 🧱 HTML5        | Web structure             |
| 🎨 CSS3         | UI styling                |
| ⚡ JavaScript    | Interactive functionality |
| 🧮 NumPy        | Numerical operations      |
| 🐼 Pandas       | Dataset processing        |
| 🤖 Scikit-learn | Machine Learning          |
| 💾 Joblib       | Model persistence         |

## 🤖 Machine Learning Algorithms

**1. Random Forest Regressor**

- Used for FPS prediction.
- Learns relationships between GPU benchmark scores, RAM, and available benchmark FPS data.

**2. K-Nearest Neighbors (KNN)**

- Used for similar game recommendations.
- Identifies games with comparable hardware requirements.

## 📂 Project Structure

```text
NEXUS-Gaming-Intelligence/
│
├── app.py
├── requirements.txt
├── README.md
│
├── games.csv
├── gpus.csv
│
├── nexus_model.pkl
├── cover_cache.json
│
├── templates/
│   └── HTML files
│
├── static/
│   ├── css/
│   ├── js/
│   └── images/
│
└── screenshots/
    └── nexus-dashboard.png
```

*Note: The structure above is a representative overview. Keep only the folders and files that exist in your actual project.*

## 💻 Installation & Setup

Follow these steps to run NEXUS Gaming Intelligence on your Windows PC.

### 1️⃣ Prerequisites

Make sure you have installed:

- Python
- pip (Python package manager)
- Visual Studio Code (recommended)
- Git (optional)

### 2️⃣ Clone the Repository

Open Command Prompt or VS Code Terminal.

```bash
git clone YOUR_GITHUB_REPOSITORY_URL
```

Navigate to the project folder:

```bash
cd NEXUS-Gaming-Intelligence
```

### 3️⃣ Install Dependencies

Install all required Python libraries:

```bash
pip install -r requirements.txt
```

### 4️⃣ Run the Application

Start the Flask application:

```bash
python app.py
```

### 5️⃣ Open in Browser

After starting the application, open:

```text
http://127.0.0.1:5000
```

🎉 **Congratulations! NEXUS Gaming Intelligence is now running locally.**

## 📊 Dataset Information

The project uses two primary datasets:

- `games.csv` – Game hardware requirements and available 1080p High benchmark FPS data.
- `gpus.csv` – GPU benchmark information.

These datasets are used to train the Machine Learning model and generate gaming recommendations.

## 📈 Model Accuracy & Limitations

- FPS predictions are based on available GPU benchmark scores and RAM information.
- Predictions for GPUs without direct benchmark FPS records may be less reliable.
- CPU-specific performance is not independently included in the current FPS calculation.
- Similar game recommendations are based on hardware requirements rather than game genre or gameplay.

Actual gaming performance may vary depending on system configuration, drivers, game optimization, and other hardware factors.

## 🔮 Future Improvements

- 🔹 More GPU and CPU benchmark datasets.
- 🔹 Improved FPS prediction accuracy.
- 🔹 Real-time hardware detection.
- 🔹 Advanced game recommendation engine.
- 🔹 More gaming performance analytics.
- 🔹 Expanded game database.

## 👨‍💻 Developer

**Sethupathy**

🎓 B.Voc Data Science Student

💡 Interested in Artificial Intelligence, Machine Learning, Data Science, and Software Development.

🔗 **GitHub:** [https://github.com/sethupathy11](https://github.com/sethupathy11)

🔗 **LinkedIn:** [https://linkedin.com/sethupathy11](https://linkedin.com/sethupathy11)

## 📜 License

This project is developed for educational, research, and portfolio purposes.

---

\<p align="center">   ⭐ If you find NEXUS Gaming Intelligence interesting, consider giving this repository a star! \</p>

\<p align="center">   \<b>🎮 NEXUS GAMING INTELLIGENCE\</b>\<br>   \<i>Smarter Gaming Starts Here.\</i> \</p>
