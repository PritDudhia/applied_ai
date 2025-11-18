# 🌧️ Indian Monsoon Forecasting System

An AI-powered monsoon forecasting system designed to help Indian farmers make informed agricultural decisions based on weather predictions.

## Features

- 🌦️ Real-time monsoon prediction using XGBoost
- 🚜 Farming advice based on weather conditions
- 📊 Interactive dashboard with weather metrics
- 📍 Location-based forecasting
- 📱 Responsive design for mobile and desktop

## Prerequisites

- Python 3.8+
- pip (Python package manager)
- Internet connection (for API calls)

## Installation

1. **Clone the repository**
   ```bash
   git clone <repository-url>
   cd monsoon-forecast
   ```

2. **Create and activate a virtual environment**
   ```bash
   # On Windows
   python -m venv venv
   .\venv\Scripts\activate

   # On macOS/Linux
   python3 -m venv venv
   source venv/bin/activate
   ```

3. **Install dependencies**
   ```bash
   pip install -r requirements.txt
   ```

4. **Train the model**
   ```bash
   python train_model.py
   ```

## Running the Application

1. **Start the Flask server**
   ```bash
   python app.py
   ```

2. **Open your browser**
   Visit `http://localhost:5000` to access the application.

## Project Structure

```
monsoon-forecast/
├── models/                  # Trained model files
├── static/                  # Static files (CSS, JS, images)
├── templates/               # HTML templates
│   └── index.html          # Main web interface
├── .env                    # Environment variables
├── app.py                  # Flask application
├── train_model.py          # Model training script
└── requirements.txt        # Python dependencies
```

## API Endpoints

- `GET /` - Main application interface
- `GET /api/forecast?lat=<latitude>&lon=<longitude>` - Get monsoon forecast
- `GET /api/health` - Health check endpoint

## Technologies Used

- **Backend**: Python, Flask, XGBoost, scikit-learn
- **Frontend**: HTML5, CSS3, JavaScript, Tailwind CSS
- **Data**: NASA POWER API for weather data
- **Deployment**: Can be deployed on any WSGI server (Gunicorn, uWSGI)

## License

This project is licensed under the MIT License - see the [LICENSE](LICENSE) file for details.

## Contributing

Contributions are welcome! Please feel free to submit a Pull Request.

## Support

For support, please open an issue in the GitHub repository.
