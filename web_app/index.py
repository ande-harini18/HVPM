from flask import Flask, render_template, jsonify
import os
import random
import datetime

app = Flask(__name__)

# Global data storage
vehicle_data = {
    'brakes': {
        'value1': 8.5,  # pad thickness in mm
        'value2': 22.3,  # rotor thickness in mm
        'value3': 85.0,  # brake fluid level in %
        'status': 'good',
        'last_updated': datetime.datetime.now().strftime('%Y-%m-%d %H:%M:%S')
    },
    'battery': {
        'value1': 12.6,  # voltage in V
        'value2': 85.0,  # charge level in %
        'value3': 90.0,  # health in %
        'status': 'good',
        'last_updated': datetime.datetime.now().strftime('%Y-%m-%d %H:%M:%S')
    },
    'tyre': {
        'value1': 32.0,  # pressure in PSI
        'value2': 6.0,  # tread depth in mm
        'value3': 95.0,  # alignment quality in %
        'status': 'good',
        'last_updated': datetime.datetime.now().strftime('%Y-%m-%d %H:%M:%S')
    },
    'engine': {
        'value1': 90.0,  # temperature in C
        'value2': 80.0,  # oil level in %
        'value3': 90.0,  # performance in %
        'status': 'good',
        'last_updated': datetime.datetime.now().strftime('%Y-%m-%d %H:%M:%S')
    },
    'fuel': {
        'value1': 60.0,  # fuel level in %
        'value2': 85.0,  # fuel efficiency in %
        'value3': 90.0,  # fuel quality in %
        'status': 'good',
        'last_updated': datetime.datetime.now().strftime('%Y-%m-%d %H:%M:%S')
    },
    'maintenance_cost': {
        'value1': 150.0,  # monthly maintenance cost
        'value2': 1800.0,  # yearly maintenance cost
        'value3': 500.0,  # unexpected repairs cost
        'status': 'good',
        'last_updated': datetime.datetime.now().strftime('%Y-%m-%d %H:%M:%S')
    }
}

# Routes
@app.route('/')
def index():
    """Render the main dashboard"""
    return render_template('index.html')

@app.route('/data')
def get_data():
    """Return the current component data"""
    return jsonify(vehicle_data)

@app.route('/alerts')
def get_alerts():
    """Return the current alerts"""
    return jsonify([])

@app.route('/predictions')
def get_predictions():
    """Return predictions for all components"""
    predictions = {}
    for component in vehicle_data:
        predictions[component] = {
            'dates': [(datetime.datetime.now() + datetime.timedelta(days=i)).strftime('%Y-%m-%d') for i in range(30)],
            'predictions': [random.uniform(70, 90) for _ in range(30)],
            'maintenance_required': random.choice([True, False]),
            'days_to_maintenance': random.randint(10, 30),
            'remaining_useful_life_percent': random.uniform(60, 95)
        }
    
    return jsonify(predictions)

@app.route('/component/<component>')
def get_component(component):
    """Return data for a specific component"""
    if component in vehicle_data:
        return jsonify(vehicle_data[component])
    return jsonify({'error': 'Component not found'}), 404

# For local development
if __name__ == '__main__':
    app.run(debug=True) 