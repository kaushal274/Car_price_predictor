<<<<<<< HEAD
<div align="center">
  <img src="assets/banner.svg" alt="CarValuate — Used Car Price Predictor Banner" width="100%" />

  <br /><br />

  <p>
    <img src="https://img.shields.io/badge/Python-3.10%2B-3776AB?style=for-the-badge&logo=python&logoColor=white" alt="Python" />
    <img src="https://img.shields.io/badge/Flask-3.0%2B-000000?style=for-the-badge&logo=flask&logoColor=white" alt="Flask" />
    <img src="https://img.shields.io/badge/scikit--learn-Ridge%20Regression-F7931E?style=for-the-badge&logo=scikit-learn&logoColor=white" alt="scikit-learn" />
    <img src="https://img.shields.io/badge/Waitress-WSGI%20Server-0EA5E9?style=for-the-badge" alt="Waitress" />
  </p>

  <h3>An interactive Flask &amp; Machine Learning web app for estimating used car resale prices in India.</h3>

  <p>
    <a href="#features">Features</a> &nbsp;•&nbsp;
    <a href="#project-structure">Project Structure</a> &nbsp;•&nbsp;
    <a href="#model-pipeline">Model Pipeline</a> &nbsp;•&nbsp;
    <a href="#quick-start">Quick Start</a> &nbsp;•&nbsp;
    <a href="#api-reference">API Reference</a>
  </p>
</div>

<hr />

<h2 id="features">✨ Key Features</h2>

<table>
  <tr>
    <td width="50%" valign="top">
      <h3>🚗 Smart Vehicle Configurator</h3>
      <p>
        Cascading <strong>Brand → Car Model</strong> dropdowns dynamically filtered across
        <strong>25 brands</strong>, <strong>254 models</strong>, and <strong>815 cleaned listings</strong>,
        with live vehicle age and mileage-tier indicators.
      </p>
    </td>
    <td width="50%" valign="top">
      <h3>⚡ 1-Click Popular Presets</h3>
      <p>
        Test valuations instantly using built-in presets like <code>2015 Swift Diesel</code>,
        <code>2016 Elite i20</code>, <code>2014 Honda City</code>, and <code>2016 Scorpio S10</code>.
      </p>
    </td>
  </tr>
  <tr>
    <td width="50%" valign="top">
      <h3>📊 Market Range &amp; Sensitivity</h3>
      <p>
        Displays INR &amp; Lakhs valuations with an indicative <code>±8%</code> band,
        dataset min/avg/max position gauge, and live counterfactual deltas
        (<code>+1 year newer</code> and <code>15,000 fewer km</code>).
      </p>
    </td>
    <td width="50%" valign="top">
      <h3>🖥️ Native Windows Launcher</h3>
      <p>
        Served via <code>waitress</code> with automatic browser launch on startup and a
        double-clickable <code>Start_Car_Predictor.bat</code> launcher.
      </p>
    </td>
  </tr>
</table>

<hr />

<h2 id="project-structure">📁 Project Structure</h2>

```text
Car_Prediction/
├── app.py                     # Flask + Waitress server, preprocessing, and /predict API
├── LinearRegressionModel.pkl  # Trained sklearn Pipeline (OneHotEncoder + Ridge)
├── main.ipynb                 # Data cleaning, EDA, and model training notebook
├── quikr_car.csv              # Source used-car listings dataset
├── requirements.txt           # Python dependencies
├── Start_Car_Predictor.bat    # Windows one-click launcher
├── assets/
│   └── banner.svg             # GitHub README hero banner
├── static/
│   └── style.css              # Dark showroom UI styling
└── templates/
    └── index.html             # Interactive frontend & client-side history
```

<hr />

<h2 id="model-pipeline">🧠 Model Pipeline</h2>

<p>
  Trained in <code>main.ipynb</code> on <code>quikr_car.csv</code> (892 raw rows → 815 cleaned rows)
  using a scikit-learn <code>Pipeline</code>:
</p>

<table>
  <thead>
    <tr>
      <th align="left">Component</th>
      <th align="left">Details</th>
    </tr>
  </thead>
  <tbody>
    <tr>
      <td><strong>Input Features</strong></td>
      <td><code>name</code> (first 3 words), <code>company</code>, <code>year</code>, <code>kms_driven</code>, <code>fuel_type</code></td>
    </tr>
    <tr>
      <td><strong>Target Variable</strong></td>
      <td><code>np.log(Price)</code> — predictions are exponentiated with <code>np.exp()</code> back to INR</td>
    </tr>
    <tr>
      <td><strong>Encoder</strong></td>
      <td><code>OneHotEncoder(drop='first', handle_unknown='ignore', sparse_output=False)</code></td>
    </tr>
    <tr>
      <td><strong>Regressor</strong></td>
      <td><code>Ridge(alpha=1)</code></td>
    </tr>
  </tbody>
</table>

<details>
  <summary><strong>View data cleaning rules applied in <code>main.ipynb</code> &amp; <code>app.py</code></strong></summary>
  <br />
  <ul>
    <li>Keep only numeric <code>year</code> rows and cast to integer.</li>
    <li>Remove <code>"Ask For Price"</code> rows, strip commas from <code>Price</code>, and keep <code>Price &lt; 6,000,000</code>.</li>
    <li>Strip <code>" kms"</code> and commas from <code>kms_driven</code>, keeping numeric values only.</li>
    <li>Drop rows with missing <code>fuel_type</code>.</li>
    <li>Normalize <code>name</code> to the first 3 space-separated tokens.</li>
  </ul>
</details>

<hr />

<h2 id="quick-start">🚀 Quick Start</h2>

<h3>1. Clone the repository</h3>

```bash
git clone https://github.com/<your-username>/<your-repo-name>.git
cd <your-repo-name>
```

<h3>2. Install dependencies</h3>

```bash
pip install -r requirements.txt
```

<h3>3. Launch the application</h3>

<ul>
  <li><strong>Windows (One-Click):</strong> Double-click <code>Start_Car_Predictor.bat</code></li>
  <li><strong>Terminal / Cross-Platform:</strong> Run <code>python app.py</code></li>
</ul>

<p>
  Your default browser opens automatically at <code>http://127.0.0.1:5000</code>.
  Press <kbd>Ctrl</kbd> + <kbd>C</kbd> in the terminal to stop the server.
</p>

<hr />

<h2 id="api-reference">🔌 API Reference</h2>

<p><code>POST /predict</code> accepts either <code>application/json</code> or HTML form data.</p>

<details open>
  <summary><strong>Example JSON Request &amp; Response</strong></summary>

<h4>Request</h4>

```json
{
  "company": "Hyundai",
  "car_model": "Hyundai Santro Xing",
  "year": 2015,
  "kms_driven": 45000,
  "fuel_type": "Petrol"
}
```

<h4>Response (<code>200 OK</code>)</h4>

```json
{
  "predicted_price": 206892.44,
  "formatted_price": "₹2,06,892",
  "lakhs": 2.07,
  "band_low": "₹1,90,341",
  "band_high": "₹2,23,444",
  "insights": {
    "newer_year_delta": 21127,
    "fewer_kms_delta": 3936,
    "market_ref": {
      "count": 15,
      "avg": 95667,
      "min": 45000,
      "max": 179000
    }
  },
  "inputs": {
    "company": "Hyundai",
    "car_model": "Hyundai Santro Xing",
    "year": 2015,
    "kms_driven": 45000,
    "fuel_type": "Petrol"
  }
}
```

</details>

<hr />

<div align="center">
  <sub>Built with Flask, scikit-learn, pandas, and Waitress · <strong>CarValuate</strong></sub>
</div>
=======
# Car_price_predictor
>>>>>>> cbafc60e7912f888d8af6e9545fd26393cca7b30
