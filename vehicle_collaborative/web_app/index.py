#!/usr/bin/env python3
"""
Enhanced Vehicle Predictive Maintenance System - Web UI
"""

import os
import sys
import threading
import time
from pathlib import Path
import json
import datetime
import random
import numpy as np
import pandas as pd
from flask import Flask, render_template, jsonify, request
import plotly.graph_objects as go
import plotly
import argparse

# Custom JSON encoder to handle NumPy types
class NumpyEncoder(json.JSONEncoder):
    def default(self, obj):
        if isinstance(obj, np.ndarray):
            return obj.tolist()
        elif isinstance(obj, np.integer):
            return int(obj)
        elif isinstance(obj, np.floating):
            return float(obj)
        elif isinstance(obj, np.bool_):
            return bool(obj)
        return super(NumpyEncoder, self).default(obj)

# Initialize app outside of if block for serverless compatibility
app = Flask(__name__)
# Custom JSON encoder to handle NumPy types
app.json_encoder = NumpyEncoder

# Global data storage
DATA_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'data')
datasets = {}
current_values = {}
alerts = []
predictions = {}  # Store all predictions here

# Create example data
def initialize_data():
    """Initialize data for the application"""
    # Create some example datasets if they don't exist
    os.makedirs(DATA_DIR, exist_ok=True)
    
    # Generate sample data for components
    generate_sample_data()
    
    # Load data from CSVs
    load_datasets()
    
    # Initialize current values
    initialize_current_values()
    
    # Initialize predictive models
    initialize_models()

# Generate sample datasets
def generate_sample_data():
    """Generate sample data for the application"""
    components = [
        'brakes', 'battery', 'tyre', 'engine', 'fuel', 
        'driving_behavior', 'parking', 'trip', 
        'maintenance_cost', 'ac', 'corrosion', 'service'
    ]
    
    for component in components:
        file_path = os.path.join(DATA_DIR, f"{component}_data.csv")
        if not os.path.exists(file_path):
            # Generate 1000 rows of random data
            data = []
            for i in range(1000):
                timestamp = datetime.datetime.now() - datetime.timedelta(days=i)
                row = {
                    'timestamp': timestamp.strftime('%Y-%m-%d %H:%M:%S'),
                    'value1': random.uniform(0, 100),
                    'value2': random.uniform(0, 100),
                    'value3': random.uniform(0, 100),
                    'status': random.choice(['good', 'warning', 'critical'])
                }
                data.append(row)
            
            df = pd.DataFrame(data)
            df.to_csv(file_path, index=False)
            print(f"Generated {file_path}")

# Load datasets from CSVs
def load_datasets():
    """Load datasets from CSV files"""
    global datasets
    
    for file in os.listdir(DATA_DIR):
        if file.endswith('.csv'):
            component = file.split('_')[0]
            file_path = os.path.join(DATA_DIR, file)
            try:
                datasets[component] = pd.read_csv(file_path)
                # Convert timestamp strings to datetime objects
                if 'timestamp' in datasets[component].columns:
                    datasets[component]['timestamp'] = pd.to_datetime(datasets[component]['timestamp'])
            except Exception as e:
                print(f"Error loading {file}: {e}")

# Initialize current values
def initialize_current_values():
    """Initialize current values for components"""
    global current_values
    
    components = [
        'brakes', 'battery', 'tyre', 'engine', 'fuel', 
        'driving_behavior', 'parking', 'trip', 
        'maintenance_cost', 'ac', 'corrosion', 'service'
    ]
    
    for component in components:
        current_values[component] = {
            'value1': random.uniform(0, 100),
            'value2': random.uniform(0, 100),
            'value3': random.uniform(0, 100),
            'status': random.choice(['good', 'warning', 'critical']),
            'last_updated': datetime.datetime.now().strftime('%Y-%m-%d %H:%M:%S')
        }

class PredictiveModel:
    """Class to handle predictive analytics for each component"""
    def __init__(self, component_name, training_data=None):
        self.component_name = component_name
        self.model = None
        self.confidence = 0.85 + random.uniform(-0.1, 0.1)  # Base confidence level with some randomness
        
        # Initialize with training data if provided
        if training_data is not None:
            self.train(training_data)
    
    def train(self, data):
        """Train the predictive model with the given data"""
        try:
            # Simple linear regression for demonstration
            X = np.array(range(len(data))).reshape(-1, 1)
            y = data['value1'].values
            
            self.model = LinearRegression()
            self.model.fit(X, y)
            return True
        except Exception as e:
            print(f"Error training model for {self.component_name}: {e}")
            return False
    
    def predict_future(self, days=30):
        """Predict component status for the next n days"""
        if self.model is None:
            return None
        
        # Generate prediction dates
        current_date = datetime.datetime.now()
        dates = [(current_date + datetime.timedelta(days=i)).strftime('%Y-%m-%d') for i in range(days)]
        
        # Generate predictions with some noise to simulate uncertainty
        X_future = np.array(range(days)).reshape(-1, 1)
        base_predictions = self.model.predict(X_future)
        
        # Add some noise to the predictions
        noise = np.random.normal(0, 5, days)
        predictions = base_predictions + noise
        
        # Calculate confidence intervals
        lower_bound = predictions - (10 * (1 - self.confidence))
        upper_bound = predictions + (10 * (1 - self.confidence))
        
        # Return predictions and dates
        prediction_data = {
            'dates': dates,
            'predictions': predictions.tolist(),
            'lower_bound': lower_bound.tolist(),
            'upper_bound': upper_bound.tolist(),
            'confidence': self.confidence
        }
        
        # Generate maintenance recommendations
        threshold_value = 20  # Example threshold for maintenance
        days_to_threshold = None
        maintenance_required = False
        
        for i, pred in enumerate(predictions):
            if pred < threshold_value:
                days_to_threshold = i
                maintenance_required = True
                break
        
        prediction_data['maintenance_required'] = maintenance_required
        prediction_data['days_to_maintenance'] = days_to_threshold if days_to_threshold is not None else "30+"
        prediction_data['maintenance_date'] = (current_date + datetime.timedelta(days=days_to_threshold)).strftime('%Y-%m-%d') if days_to_threshold is not None else "Not required in next 30 days"
        
        # Calculate remaining useful life
        initial_value = predictions[0]
        end_of_life_value = threshold_value  # When component reaches this value, it needs replacement
        current_value_percent = (initial_value - end_of_life_value) / initial_value * 100 if initial_value > 0 else 0
        
        prediction_data['remaining_useful_life_percent'] = max(0, min(100, current_value_percent))
        
        # Calculate optimal replacement date
        # This would typically be based on cost optimization algorithms
        # For this example, we'll use a simple heuristic
        optimal_days = int(days * 0.8) if maintenance_required else days + 15
        prediction_data['optimal_replacement_date'] = (current_date + datetime.timedelta(days=optimal_days)).strftime('%Y-%m-%d')
        
        return prediction_data

# Initialize predictive models
def initialize_models():
    """Initialize predictive models for each component"""
    global predictive_models, datasets
    
    for component, data in datasets.items():
        predictive_models[component] = PredictiveModel(component, data)

# Function to update component data
def update_component_data(component, values):
    """Update component data with new values"""
    global current_values
    
    current_values[component] = {
        **values,
        'last_updated': datetime.datetime.now().strftime('%Y-%m-%d %H:%M:%S')
    }

# Update brakes data
def update_brakes_data():
    """Update brakes data with simulated values"""
    pad_thickness = max(0, min(15, current_values.get('brakes', {}).get('value1', 10) - random.uniform(0, 0.2)))
    rotor_thickness = max(0, min(30, current_values.get('brakes', {}).get('value2', 25) - random.uniform(0, 0.1)))
    brake_fluid = max(0, min(100, current_values.get('brakes', {}).get('value3', 80) - random.uniform(0, 0.5)))
    
    # Determine status based on thresholds
    status = 'good'
    if pad_thickness < 4 or rotor_thickness < 10 or brake_fluid < 30:
        status = 'critical'
    elif pad_thickness < 6 or rotor_thickness < 15 or brake_fluid < 50:
        status = 'warning'
    
    update_component_data('brakes', {
        'value1': pad_thickness,  # pad thickness in mm
        'value2': rotor_thickness,  # rotor thickness in mm
        'value3': brake_fluid,  # brake fluid level in %
        'status': status
    })
    
    # Show alert for critical condition
    if status == 'critical' and random.random() < 0.05:  # 5% chance to show alert to avoid alert fatigue
        _show_alert('Brake System', 'Critical brake condition detected. Service required immediately.')

# Update battery data
def update_battery_data():
    """Update battery data with simulated values"""
    voltage = max(10, min(15, current_values.get('battery', {}).get('value1', 12.6) + random.uniform(-0.2, 0.1)))
    charge_level = max(0, min(100, current_values.get('battery', {}).get('value2', 85) + random.uniform(-2, 1)))
    health = max(0, min(100, current_values.get('battery', {}).get('value3', 90) - random.uniform(0, 0.2)))
    
    # Determine status based on thresholds
    status = 'good'
    if voltage < 11.5 or charge_level < 30 or health < 40:
        status = 'critical'
    elif voltage < 12.0 or charge_level < 50 or health < 70:
        status = 'warning'
    
    update_component_data('battery', {
        'value1': voltage,  # voltage in V
        'value2': charge_level,  # charge level in %
        'value3': health,  # health in %
        'status': status
    })
    
    # Show alert for critical condition
    if status == 'critical' and random.random() < 0.05:
        _show_alert('Battery System', 'Low battery voltage detected. Check charging system.')

# Update tyre data
def update_tyre_data():
    """Update tyre data with simulated values"""
    pressure = max(25, min(40, current_values.get('tyre', {}).get('value1', 32) + random.uniform(-0.5, 0.3)))
    tread_depth = max(0, min(10, current_values.get('tyre', {}).get('value2', 6) - random.uniform(0, 0.05)))
    alignment = max(0, min(100, current_values.get('tyre', {}).get('value3', 95) - random.uniform(0, 0.2)))
    
    # Determine status based on thresholds
    status = 'good'
    if pressure < 28 or pressure > 38 or tread_depth < 2 or alignment < 70:
        status = 'critical'
    elif pressure < 30 or pressure > 36 or tread_depth < 3 or alignment < 85:
        status = 'warning'
    
    update_component_data('tyre', {
        'value1': pressure,  # pressure in PSI
        'value2': tread_depth,  # tread depth in mm
        'value3': alignment,  # alignment quality in %
        'status': status
    })
    
    # Show alert for critical condition
    if status == 'critical' and random.random() < 0.05:
        _show_alert('Tyre System', 'Tyre pressure or tread depth below safe levels. Check tyres immediately.')

# Update engine data
def update_engine_data():
    """Update engine data with simulated values"""
    temperature = max(70, min(130, current_values.get('engine', {}).get('value1', 90) + random.uniform(-2, 3)))
    oil_level = max(0, min(100, current_values.get('engine', {}).get('value2', 80) - random.uniform(0, 0.3)))
    performance = max(0, min(100, current_values.get('engine', {}).get('value3', 90) - random.uniform(0, 0.1)))
    
    # Determine status based on thresholds
    status = 'good'
    if temperature > 110 or oil_level < 40 or performance < 60:
        status = 'critical'
    elif temperature > 100 or oil_level < 60 or performance < 80:
        status = 'warning'
    
    update_component_data('engine', {
        'value1': temperature,  # temperature in C
        'value2': oil_level,  # oil level in %
        'value3': performance,  # performance in %
        'status': status
    })
    
    # Show alert for critical condition
    if status == 'critical' and random.random() < 0.05:
        _show_alert('Engine System', 'Engine temperature or oil level critical. Check engine immediately.')

# Update fuel data
def update_fuel_data():
    """Update fuel data with simulated values"""
    level = max(0, min(100, current_values.get('fuel', {}).get('value1', 60) - random.uniform(0.1, 0.5)))
    efficiency = max(0, min(100, current_values.get('fuel', {}).get('value2', 85) + random.uniform(-1, 0.5)))
    quality = max(0, min(100, current_values.get('fuel', {}).get('value3', 90) - random.uniform(0, 0.1)))
    
    # Determine status based on thresholds
    status = 'good'
    if level < 15 or efficiency < 60 or quality < 70:
        status = 'critical'
    elif level < 25 or efficiency < 75 or quality < 85:
        status = 'warning'
    
    update_component_data('fuel', {
        'value1': level,  # fuel level in %
        'value2': efficiency,  # fuel efficiency in %
        'value3': quality,  # fuel quality in %
        'status': status
    })
    
    # Show alert for critical condition
    if status == 'critical' and random.random() < 0.05:
        _show_alert('Fuel System', 'Fuel level low or poor fuel efficiency detected. Refuel soon.')

# Update driving behavior data
def update_driving_behavior_data():
    """Update driving behavior data with simulated values"""
    acceleration = max(0, min(100, current_values.get('driving_behavior', {}).get('value1', 70) + random.uniform(-5, 5)))
    braking = max(0, min(100, current_values.get('driving_behavior', {}).get('value2', 75) + random.uniform(-5, 5)))
    cornering = max(0, min(100, current_values.get('driving_behavior', {}).get('value3', 80) + random.uniform(-5, 5)))
    
    # Determine status based on thresholds
    status = 'good'
    if acceleration < 40 or braking < 40 or cornering < 40:
        status = 'critical'
    elif acceleration < 60 or braking < 60 or cornering < 60:
        status = 'warning'
    
    update_component_data('driving_behavior', {
        'value1': acceleration,  # acceleration score
        'value2': braking,  # braking score
        'value3': cornering,  # cornering score
        'status': status
    })
    
    # Show alert for critical condition
    if status == 'critical' and random.random() < 0.05:
        _show_alert('Driving Behavior', 'Driving behavior indicates potential safety risks. Consider adjusting driving style.')

# Update parking data
def update_parking_data():
    """Update parking data with simulated values"""
    duration = max(0, min(24, current_values.get('parking', {}).get('value1', 3) + random.uniform(-0.5, 0.5)))
    location_safety = max(0, min(100, current_values.get('parking', {}).get('value2', 85) + random.uniform(-2, 2)))
    exposure = max(0, min(100, current_values.get('parking', {}).get('value3', 60) + random.uniform(-3, 3)))
    
    # Determine status based on thresholds
    status = 'good'
    if duration > 20 or location_safety < 40 or exposure > 80:
        status = 'critical'
    elif duration > 15 or location_safety < 60 or exposure > 70:
        status = 'warning'
    
    update_component_data('parking', {
        'value1': duration,  # parking duration in hours
        'value2': location_safety,  # location safety score
        'value3': exposure,  # environmental exposure score
        'status': status
    })
    
    # Show alert for critical condition
    if status == 'critical' and random.random() < 0.05:
        _show_alert('Parking', 'Vehicle parked in potentially unsafe conditions or for extended period.')

# Update trip data
def update_trip_data():
    """Update trip data with simulated values"""
    distance = max(0, min(1000, current_values.get('trip', {}).get('value1', 120) + random.uniform(-5, 10)))
    duration = max(0, min(24, current_values.get('trip', {}).get('value2', 2.5) + random.uniform(-0.2, 0.3)))
    efficiency = max(0, min(100, current_values.get('trip', {}).get('value3', 85) + random.uniform(-2, 2)))
    
    # Determine status based on thresholds
    status = 'good'
    if duration > 8 or distance > 500 or efficiency < 60:
        status = 'critical'
    elif duration > 6 or distance > 300 or efficiency < 75:
        status = 'warning'
    
    update_component_data('trip', {
        'value1': distance,  # trip distance in km
        'value2': duration,  # trip duration in hours
        'value3': efficiency,  # trip efficiency score
        'status': status
    })
    
    # Show alert for critical condition
    if status == 'critical' and random.random() < 0.05:
        _show_alert('Trip Analysis', 'Long trip detected. Consider taking a break for safety.')

# Update maintenance cost data
def update_maintenance_cost_data():
    """Update maintenance cost data with simulated values"""
    monthly = max(0, min(1000, current_values.get('maintenance_cost', {}).get('value1', 150) + random.uniform(-10, 15)))
    yearly = max(0, min(10000, current_values.get('maintenance_cost', {}).get('value2', 1800) + random.uniform(-50, 60)))
    unexpected = max(0, min(5000, current_values.get('maintenance_cost', {}).get('value3', 500) + random.uniform(-100, 200)))
    
    # Determine status based on thresholds
    status = 'good'
    if monthly > 300 or yearly > 3000 or unexpected > 1500:
        status = 'critical'
    elif monthly > 200 or yearly > 2400 or unexpected > 1000:
        status = 'warning'
    
    update_component_data('maintenance_cost', {
        'value1': monthly,  # monthly maintenance cost
        'value2': yearly,  # yearly maintenance cost
        'value3': unexpected,  # unexpected repairs cost
        'status': status
    })
    
    # Show alert for critical condition
    if status == 'critical' and random.random() < 0.05:
        _show_alert('Maintenance Costs', 'Maintenance costs trending higher than expected. Consider service plan review.')

# Update AC system data
def update_ac_data():
    """Update AC system data with simulated values"""
    cooling = max(0, min(100, current_values.get('ac', {}).get('value1', 90) + random.uniform(-2, 1)))
    refrigerant = max(0, min(100, current_values.get('ac', {}).get('value2', 85) - random.uniform(0, 0.2)))
    air_quality = max(0, min(100, current_values.get('ac', {}).get('value3', 80) - random.uniform(0, 0.3)))
    
    # Determine status based on thresholds
    status = 'good'
    if cooling < 60 or refrigerant < 50 or air_quality < 50:
        status = 'critical'
    elif cooling < 75 or refrigerant < 70 or air_quality < 70:
        status = 'warning'
    
    update_component_data('ac', {
        'value1': cooling,  # cooling efficiency in %
        'value2': refrigerant,  # refrigerant level in %
        'value3': air_quality,  # air quality score
        'status': status
    })
    
    # Show alert for critical condition
    if status == 'critical' and random.random() < 0.05:
        _show_alert('AC System', 'AC system showing reduced efficiency. Consider service.')

# Update corrosion data
def update_corrosion_data():
    """Update corrosion data with simulated values"""
    body = max(0, min(100, current_values.get('corrosion', {}).get('value1', 95) - random.uniform(0, 0.1)))
    undercarriage = max(0, min(100, current_values.get('corrosion', {}).get('value2', 90) - random.uniform(0, 0.15)))
    components = max(0, min(100, current_values.get('corrosion', {}).get('value3', 92) - random.uniform(0, 0.12)))
    
    # Determine status based on thresholds
    status = 'good'
    if body < 70 or undercarriage < 65 or components < 68:
        status = 'critical'
    elif body < 85 or undercarriage < 80 or components < 85:
        status = 'warning'
    
    update_component_data('corrosion', {
        'value1': body,  # body condition score
        'value2': undercarriage,  # undercarriage condition score
        'value3': components,  # components condition score
        'status': status
    })
    
    # Show alert for critical condition
    if status == 'critical' and random.random() < 0.05:
        _show_alert('Corrosion Protection', 'Significant corrosion detected. Rust protection treatment recommended.')

# Update service data
def update_service_data():
    """Update service data with simulated values"""
    days_since = min(365, current_values.get('service', {}).get('value1', 45) + 1)
    days_to_next = max(0, current_values.get('service', {}).get('value2', 135) - 1)
    adherence = max(0, min(100, current_values.get('service', {}).get('value3', 90) - random.uniform(0, 0.1)))
    
    # Determine status based on thresholds
    status = 'good'
    if days_since > 200 or days_to_next < 15 or adherence < 70:
        status = 'critical'
    elif days_since > 150 or days_to_next < 30 or adherence < 85:
        status = 'warning'
    
    update_component_data('service', {
        'value1': days_since,  # days since last service
        'value2': days_to_next,  # days to next service
        'value3': adherence,  # service schedule adherence score
        'status': status
    })
    
    # Show alert for critical condition
    if status == 'critical' and random.random() < 0.05:
        _show_alert('Service Schedule', 'Service schedule overdue. Schedule maintenance soon.')

# Show alert
def _show_alert(system, message):
    """Add an alert to the alerts list"""
    global alerts
    
    alerts.append({
        'system': system,
        'message': message,
        'timestamp': datetime.datetime.now().strftime('%Y-%m-%d %H:%M:%S')
    })
    
    # Keep only the 10 most recent alerts
    if len(alerts) > 10:
        alerts = alerts[-10:]

# Routes
@app.route('/')
def index():
    """Render the main dashboard"""
    return render_template('index.html')

@app.route('/data')
def get_data():
    """Return the current component data"""
    return jsonify(current_values)

@app.route('/alerts')
def get_alerts():
    """Return the current alerts"""
    return jsonify(alerts)

@app.route('/predictions')
def get_predictions():
    """Return predictions for all components"""
    global predictive_models
    
    # Make predictions for all components
    predictions = {}
    for component, model in predictive_models.items():
        predictions[component] = model.predict_future(days=30)
    
    return jsonify(predictions)

@app.route('/component/<component>')
def get_component(component):
    """Return data for a specific component"""
    if component in current_values:
        return jsonify(current_values[component])
    return jsonify({'error': 'Component not found'}), 404

# Function to update data periodically
def update_data_periodically():
    """Update data every 2 seconds"""
    while True:
        try:
            # Generate new data points for all components
            update_brakes_data()
            update_battery_data()
            update_tyre_data()
            update_engine_data()
            update_fuel_data()
            update_driving_behavior_data()
            update_parking_data()
            update_trip_data()
            update_maintenance_cost_data()
            update_ac_data()
            update_corrosion_data()
            update_service_data()
            
            # Sleep for 2 seconds
            time.sleep(2)
        except Exception as e:
            print(f"Error in update thread: {e}")
            time.sleep(5)  # Wait a bit longer if there's an error

# Initialize on import
initialize_data()

# Set up background thread for data updates (only in development)
if __name__ == '__main__':
    # Setup background thread for data updates
    update_thread = threading.Thread(target=update_data_periodically)
    update_thread.daemon = True
    update_thread.start()
    
    parser = argparse.ArgumentParser(description='Vehicle Predictive Maintenance Web Application')
    parser.add_argument('--port', type=int, default=5000, help='Port to run the application on')
    args = parser.parse_args()
    
    # Run the app
    app.run(debug=True, port=args.port, host='0.0.0.0') 