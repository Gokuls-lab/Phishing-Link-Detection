# 🛡️ DefendNet: AI-Powered Phishing URL Detection

![Python](https://img.shields.io/badge/Python-3.10%2B-blue)
![FastAPI](https://img.shields.io/badge/FastAPI-0.100%2B-009688)
![XGBoost](https://img.shields.io/badge/XGBoost-Models-orange)
![License](https://img.shields.io/badge/License-MIT-green)

A robust, real-time Phishing URL detection system powered by Machine Learning. This project features a high-performance **XGBoost** classifier, a blazing fast **FastAPI** backend, and a modern, cyber-security themed **Dashboard**.

## ✨ Features

- **🚀 Real-Time Analysis**: Instantly scans URLs and extracts lexical features (Length, HTTPS status, Domain entropy, etc.).
- **🧠 Advanced AI Model**: Trained on the *PhiUSIIL Phishing URL Dataset* (134k+ Phishing, 100k+ Safe URLs) with ~99% accuracy.
- **⚡ Fast API**: Built with FastAPI for millisecond-latency predictions.
- **🎨 Modern Dashboard**: sleek, dark-mode UI with detailed breakdown of why a URL was flagged.
- **🔒 Privacy First**: All analysis happens locally; no external APIs required for feature extraction.

## 🛠️ Tech Stack

- **Core**: Python 3.12+
- **ML**: XGBoost, Scikit-Learn, Pandas
- **Backend**: FastAPI, Uvicorn
- **Frontend**: HTML5, CSS3 (Glassmorphism), Vanilla JS
- **DataOps**: Joblib (Serialization), KaggleHub

## 📸 Screenshots

![Alt text](images/image1.png)
![Alt text](images/image2.png)
![Alt text](images/image3.png)
> The dashboard visualizes confidence scores and creates a detailed analysis report for every scanned link.

## 🚀 Quick Start

### Prerequisites
- Python 3.10 or higher installed.

### Installation

1.  **Clone the Repository**
    ```bash
    git clone https://github.com/Gokuls-lab/Phishing-Link-Detection.git
    cd Phishing-Link-Detection
    ```

2.  **Install Dependencies**
    ```bash
    pip install -r requirements.txt
    ```

3.  **Download Dataset & Train Model**
    *Note: This script automatically downloads the dataset from Kaggle (~20MB).*
    ```bash
    python train_model.py
    ```

4.  **Run the Server**
    ```bash
    python -m uvicorn main:app --port 8000 --reload
    ```

5.  **Access the Dashboard**
    Open your browser and navigate to:
    `http://localhost:8000`

## 🧠 How It Works

### 1. Feature Extraction (`feature_extractor.py`)
Instead of relying on slow external APIs (like WHOIS or Google Safe Browsing), we extract **15 strictly lexical features** directly from the URL string. This ensures 0-latency inference.
*   **Structure**: Domain length, TLD length, number of subdomains.
*   **Security**: HTTPS presence, IP address usage.
*   **Composition**: Count of special chars (`@`, `?`, `%`, etc.), numeric ratios.

### 2. The Model (`phishing_model.joblib`)
We use an **XGBoost Classifier** optimized for tabular data. 
*   **Training Strategy**: To prevent data leakage, we re-calculate features for the entire training dataset using our custom extractor logic, ensuring the training data perfectly matches the shape of real-world inference data.

## 📊 Dataset

This project utilizes the **PhiUSIIL Phishing URL Dataset** (University of Phayao).
*   **Source**: [Kaggle](https://www.kaggle.com/datasets/ndarvind/phiusiil-phishing-url-dataset)
*   **Size**: ~235k URLs
*   **Classes**: Balanced (Safe vs Phishing)

## 🤝 Contributing

Contributions are welcome!
1.  Fork the Project
2.  Create your Feature Branch (`git checkout -b feature/AmazingFeature`)
3.  Commit your Changes (`git commit -m 'Add some AmazingFeature'`)
4.  Push to the Branch (`git push origin feature/AmazingFeature`)
5.  Open a Pull Request

---
*Built with ❤️ for a safer web.*
