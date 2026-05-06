# Smart Energy Grid Dashboard

A modern, interactive Streamlit-based dashboard for analyzing and visualizing smart grid energy consumption data. This project provides comprehensive data cleaning, analysis, and visualization capabilities for understanding energy usage patterns.

## 📋 Table of Contents

- [Features](#features)
- [Project Structure](#project-structure)
- [Installation](#installation)
- [Usage](#usage)
- [Dataset Requirements](#dataset-requirements)
- [Technologies Used](#technologies-used)
- [Project Screenshots](#project-screenshots)
- [Contributing](#contributing)
- [License](#license)

## ✨ Features

- **Interactive Dashboard**: Built with Streamlit for real-time data exploration
- **Data Cleaning**: Automated data preprocessing with missing value handling
- **Feature Engineering**: Advanced feature extraction and transformation
- **Time Series Analysis**: Temporal patterns and hourly ranking analysis
- **Data Visualization**: Beautiful charts and heatmaps using Matplotlib and Seaborn
- **Dark Theme Support**: Professional styling with custom color scheme
- **Responsive Layout**: Wide layout configuration for optimal viewing experience

## 📁 Project Structure

```
DS HOTS Vaishnavi/
├── app.py                  # Main Streamlit application
├── requirements.txt        # Python dependencies
├── help.txt               # Setup instructions
├── inspect_columns.py     # Dataset column inspection utility
├── README.md              # This file
├── .gitignore             # Git ignore rules
├── data/
│   ├── dataset.csv        # Main energy consumption dataset
│   └── data.txt           # Alternative data format
├── src/
│   └── analysis.py        # Data cleaning and analysis functions
└── images/                # Dashboard screenshots
    └── (screenshots)
```

## 🚀 Installation

### Prerequisites

- Python 3.7 or higher
- pip (Python package manager)

### Setup Instructions

1. **Clone the repository**
   ```bash
   git clone https://github.com/yourusername/smart-energy-grid-dashboard.git
   cd smart-energy-grid-dashboard
   ```

2. **Create a virtual environment**
   ```bash
   python -m venv venv
   ```

3. **Activate the virtual environment**
   
   **Windows:**
   ```bash
   venv\Scripts\activate
   ```
   
   **macOS/Linux:**
   ```bash
   source venv/bin/activate
   ```

4. **Install dependencies**
   ```bash
   pip install -r requirements.txt
   ```

5. **Prepare your dataset**
   - Download your energy consumption dataset from your source
   - Place it at `data/dataset.csv`
   - Supported formats: CSV or TXT files with delimited data
   - See [Dataset Requirements](#dataset-requirements) section below for more details

6. **Run the application**
   ```bash
   streamlit run app.py
   ```

The dashboard will open in your default browser at `http://localhost:8501`

## 📊 Usage

1. Launch the dashboard using the installation instructions above
2. The application automatically loads and cleans your dataset
3. Explore various visualizations and metrics:
   - Energy consumption trends
   - Time-based analysis
   - Feature engineering results
   - Interactive charts and heatmaps

## 📥 Dataset Requirements

**Note:** The dataset is not included in this repository for the following reasons:
- Repository size optimization
- Data privacy and confidentiality
- Large file handling best practices

### To obtain and use your dataset:

1. **Acquire the dataset** from your source (e.g., Kaggle, UCI Machine Learning Repository, or your own data collection)
2. **Place the dataset** in the `data/` folder with the filename `dataset.csv`
3. **Supported formats:**
   - CSV files (comma, semicolon, tab, or pipe delimited)
   - TXT files with delimited data
   - The application includes automatic delimiter detection

### Dataset Format

Your dataset should contain energy consumption data with columns such as:
- **Date and Time** information (can be separate or combined columns)
- **Global Active Power** - total active power consumption
- **Reactive Power** - reactive power measurements
- **Voltage** - voltage readings
- **Current Intensity** - current measurements

The application includes automatic column detection and name normalization, so exact column naming is not critical.

### Example Directory Structure After Adding Data:
```
data/
├── dataset.csv        # Your energy consumption dataset
└── data.txt           # (Optional) Alternative format
```

## 🛠️ Technologies Used

- **Streamlit** - Interactive web application framework
- **Pandas** - Data manipulation and analysis
- **NumPy** - Numerical computing
- **Matplotlib** - Data visualization
- **Seaborn** - Statistical data visualization

## 📸 Project Screenshots

### Dashboard Overview
![Dashboard Screenshot 1](images/Screenshot%202026-04-06%20213736.png)
![Dashboard Screenshot 2](images/Screenshot%202026-04-06%20213746.png)

### Energy Analysis Visualizations
![Analysis Screenshot 1](images/Screenshot%202026-04-06%20213827.png)
![Analysis Screenshot 2](images/Screenshot%202026-04-06%20213842.png)

### Detailed Charts
![Chart Screenshot 1](images/Screenshot%202026-04-06%20213853.png)
![Chart Screenshot 2](images/Screenshot%202026-04-06%20214012.png)

### Additional Visualizations
![Visualization Screenshot 1](images/Screenshot%202026-04-06%20214042.png)

## 📝 Key Functions

### Data Loading (`src/analysis.py`)
- `load_data()` - Load dataset from CSV or TXT files with automatic delimiter detection
- Supports various delimiters (comma, semicolon, tab, pipe)
- Automatic conversion from TXT to CSV format

### Data Cleaning
- `clean_data()` - Remove missing values and normalize column names
- Replace placeholder values ('?') with NaN
- Standardize column naming conventions

### Feature Engineering
- `feature_engineering()` - Create new features from raw data
- `transform()` - Apply transformations to the dataset
- `rank_hours()` - Analyze and rank hourly energy consumption

## 🤝 Contributing

Contributions are welcome! To contribute:

1. Fork the repository
2. Create a feature branch (`git checkout -b feature/AmazingFeature`)
3. Commit your changes (`git commit -m 'Add some AmazingFeature'`)
4. Push to the branch (`git push origin feature/AmazingFeature`)
5. Open a Pull Request

## 📄 License

This project is licensed under the MIT License - see the LICENSE file for details.

## 📧 Contact

For questions or support, please open an issue on the GitHub repository.

---

**Last Updated:** May 2026
