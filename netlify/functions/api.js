// Netlify serverless function to handle Vehicle Predictive Maintenance API requests
const path = require('path');

// Common data storage (similar to the Flask app's global variables)
let vehicle_data = {
  brakes: {
    value1: 8.5,  // pad thickness in mm
    value2: 22.3,  // rotor thickness in mm
    value3: 85.0,  // brake fluid level in %
    status: 'good',
    last_updated: new Date().toISOString()
  },
  battery: {
    value1: 12.6,  // voltage in V
    value2: 85.0,  // charge level in %
    value3: 90.0,  // health in %
    status: 'good',
    last_updated: new Date().toISOString()
  },
  tyre: {
    value1: 32.0,  // pressure in PSI
    value2: 6.0,  // tread depth in mm
    value3: 95.0,  // alignment quality in %
    status: 'good',
    last_updated: new Date().toISOString()
  },
  engine: {
    value1: 90.0,  // temperature in C
    value2: 80.0,  // oil level in %
    value3: 90.0,  // performance in %
    status: 'good',
    last_updated: new Date().toISOString()
  },
  fuel: {
    value1: 60.0,  // fuel level in %
    value2: 85.0,  // fuel efficiency in %
    value3: 90.0,  // fuel quality in %
    status: 'good',
    last_updated: new Date().toISOString()
  },
  maintenance_cost: {
    value1: 150.0,  // monthly maintenance cost
    value2: 1800.0,  // yearly maintenance cost
    value3: 500.0,  // unexpected repairs cost
    status: 'good',
    last_updated: new Date().toISOString()
  }
};

let historical_data = {};
let alerts_list = [];

// Function to initialize data
function initialize_data() {
  // Initialize historical data for each component
  historical_data = Object.keys(vehicle_data).reduce((acc, component) => {
    acc[component] = [];
    return acc;
  }, {});
  
  // Simulate some initial historical data
  const currentTime = new Date();
  for (let i = 0; i < 10; i++) {
    const timePoint = new Date(currentTime.getTime() - (10 - i) * 60000);
    const timeStr = timePoint.toISOString();
    
    for (const component in vehicle_data) {
      const value1 = vehicle_data[component].value1 + (Math.random() * 4 - 2);
      const value2 = vehicle_data[component].value2 + (Math.random() * 4 - 2);
      const value3 = vehicle_data[component].value3 + (Math.random() * 4 - 2);
      
      // Add a data point (keep values within reasonable ranges)
      historical_data[component].push({
        timestamp: timeStr,
        value1: Math.max(0, Math.min(100, value1)),
        value2: Math.max(0, Math.min(100, value2)),
        value3: Math.max(0, Math.min(100, value3))
      });
    }
  }
  
  // Initialize alerts
  alerts_list = [];
}

// Function to update data with randomized changes
function update_data() {
  const currentTime = new Date();
  const timeStr = currentTime.toISOString();
  
  // Update each component with a slight random change
  for (const component in vehicle_data) {
    // Generate random changes with a sine wave pattern to look more realistic
    const timeFactor = Math.sin((currentTime.getTime() % 60000) / 60000 * Math.PI * 2);
    const value1Change = (Math.random() - 0.5) + timeFactor * 0.3;
    const value2Change = (Math.random() - 0.5) + timeFactor * 0.3;
    const value3Change = (Math.random() - 0.5) + timeFactor * 0.3;
    
    // Update values
    vehicle_data[component].value1 += value1Change;
    vehicle_data[component].value2 += value2Change;
    vehicle_data[component].value3 += value3Change;
    
    // Keep values within reasonable ranges
    if (component === 'brakes') {
      // Pad thickness between 3 and 12 mm
      vehicle_data[component].value1 = Math.max(3.0, Math.min(12.0, vehicle_data[component].value1));
      // Rotor thickness between 18 and 25 mm
      vehicle_data[component].value2 = Math.max(18.0, Math.min(25.0, vehicle_data[component].value2));
      // Brake fluid level between 60 and 100%
      vehicle_data[component].value3 = Math.max(60.0, Math.min(100.0, vehicle_data[component].value3));
      
      // Set status based on values
      if (vehicle_data[component].value1 < 4.0 || vehicle_data[component].value3 < 65.0) {
        vehicle_data[component].status = 'critical';
      } else if (vehicle_data[component].value1 < 6.0 || vehicle_data[component].value3 < 75.0) {
        vehicle_data[component].status = 'warning';
      } else {
        vehicle_data[component].status = 'good';
      }
    } else if (component === 'battery') {
      // Voltage between 10.5 and 14 V
      vehicle_data[component].value1 = Math.max(10.5, Math.min(14.0, vehicle_data[component].value1));
      // Charge level between 50 and 100%
      vehicle_data[component].value2 = Math.max(50.0, Math.min(100.0, vehicle_data[component].value2));
      // Health between 60 and 100%
      vehicle_data[component].value3 = Math.max(60.0, Math.min(100.0, vehicle_data[component].value3));
      
      // Set status based on values
      if (vehicle_data[component].value1 < 11.0 || vehicle_data[component].value2 < 60.0) {
        vehicle_data[component].status = 'critical';
      } else if (vehicle_data[component].value1 < 12.0 || vehicle_data[component].value2 < 75.0) {
        vehicle_data[component].status = 'warning';
      } else {
        vehicle_data[component].status = 'good';
      }
    } else if (component === 'tyre') {
      // Pressure between 25 and 40 PSI
      vehicle_data[component].value1 = Math.max(25.0, Math.min(40.0, vehicle_data[component].value1));
      // Tread depth between 2 and 8 mm
      vehicle_data[component].value2 = Math.max(2.0, Math.min(8.0, vehicle_data[component].value2));
      // Alignment between 70 and 100%
      vehicle_data[component].value3 = Math.max(70.0, Math.min(100.0, vehicle_data[component].value3));
      
      // Set status based on values
      if (vehicle_data[component].value2 < 3.0) {
        vehicle_data[component].status = 'critical';
      } else if (vehicle_data[component].value2 < 4.0 || vehicle_data[component].value1 < 28.0 || vehicle_data[component].value1 > 38.0) {
        vehicle_data[component].status = 'warning';
      } else {
        vehicle_data[component].status = 'good';
      }
    } else if (component === 'engine') {
      // Temperature between 75 and 110 C
      vehicle_data[component].value1 = Math.max(75.0, Math.min(110.0, vehicle_data[component].value1));
      // Oil level between 50 and 100%
      vehicle_data[component].value2 = Math.max(50.0, Math.min(100.0, vehicle_data[component].value2));
      // Performance between 70 and 100%
      vehicle_data[component].value3 = Math.max(70.0, Math.min(100.0, vehicle_data[component].value3));
      
      // Set status based on values
      if (vehicle_data[component].value1 > 105.0 || vehicle_data[component].value2 < 60.0) {
        vehicle_data[component].status = 'critical';
      } else if (vehicle_data[component].value1 > 100.0 || vehicle_data[component].value2 < 70.0) {
        vehicle_data[component].status = 'warning';
      } else {
        vehicle_data[component].status = 'good';
      }
    }
    
    // Update timestamp
    vehicle_data[component].last_updated = timeStr;
    
    // Add to historical data (keep only the last 100 points)
    if (!historical_data[component]) {
      historical_data[component] = [];
    }
    
    historical_data[component].push({
      timestamp: timeStr,
      value1: vehicle_data[component].value1,
      value2: vehicle_data[component].value2,
      value3: vehicle_data[component].value3
    });
    
    // Limit historical data length
    if (historical_data[component].length > 100) {
      historical_data[component] = historical_data[component].slice(-100);
    }
    
    // Generate alerts for critical status (5% chance to avoid alert fatigue)
    if (vehicle_data[component].status === 'critical' && Math.random() < 0.05) {
      alerts_list.push({
        component: component.replace('_', ' ').charAt(0).toUpperCase() + component.replace('_', ' ').slice(1),
        message: `Critical condition detected: ${get_component_issue(component)}`,
        severity: 'danger',
        timestamp: timeStr
      });
    }
    
    // Generate alerts for warning status (2% chance)
    else if (vehicle_data[component].status === 'warning' && Math.random() < 0.02) {
      alerts_list.push({
        component: component.replace('_', ' ').charAt(0).toUpperCase() + component.replace('_', ' ').slice(1),
        message: `Warning condition detected: ${get_component_issue(component)}`,
        severity: 'warning',
        timestamp: timeStr
      });
    }
  }
  
  // Limit alerts to most recent 20
  if (alerts_list.length > 20) {
    alerts_list = alerts_list.slice(-20);
  }
}

function get_component_issue(component) {
  if (component === 'brakes') {
    if (vehicle_data[component].value1 < 4.0) {
      return `Brake pad thickness critically low (${vehicle_data[component].value1.toFixed(1)} mm)`;
    } else if (vehicle_data[component].value3 < 65.0) {
      return `Brake fluid level critically low (${vehicle_data[component].value3.toFixed(0)}%)`;
    } else {
      return 'Brake system requires maintenance';
    }
  } else if (component === 'battery') {
    if (vehicle_data[component].value1 < 11.0) {
      return `Battery voltage critically low (${vehicle_data[component].value1.toFixed(1)} V)`;
    } else if (vehicle_data[component].value2 < 60.0) {
      return `Battery charge critically low (${vehicle_data[component].value2.toFixed(0)}%)`;
    } else {
      return 'Battery requires maintenance';
    }
  } else if (component === 'tyre') {
    if (vehicle_data[component].value2 < 3.0) {
      return `Tyre tread depth critically low (${vehicle_data[component].value2.toFixed(1)} mm)`;
    } else if (vehicle_data[component].value1 < 28.0) {
      return `Tyre pressure critically low (${vehicle_data[component].value1.toFixed(1)} PSI)`;
    } else if (vehicle_data[component].value1 > 38.0) {
      return `Tyre pressure critically high (${vehicle_data[component].value1.toFixed(1)} PSI)`;
    } else {
      return 'Tyres require maintenance';
    }
  } else if (component === 'engine') {
    if (vehicle_data[component].value1 > 105.0) {
      return `Engine temperature critically high (${vehicle_data[component].value1.toFixed(0)}°C)`;
    } else if (vehicle_data[component].value2 < 60.0) {
      return `Engine oil level critically low (${vehicle_data[component].value2.toFixed(0)}%)`;
    } else {
      return 'Engine requires maintenance';
    }
  }
  
  return 'Maintenance required';
}

// Generate predictions for all components
function get_predictions() {
  const predictions = {};
  
  for (const component in vehicle_data) {
    // Get current value
    const currentValue = vehicle_data[component].value1;
    
    // Generate dates for next 30 days
    const dates = [];
    for (let i = 0; i < 30; i++) {
      const date = new Date();
      date.setDate(date.getDate() + i);
      dates.push(date.toISOString().split('T')[0]);
    }
    
    // Generate predictions with a slight downward trend + noise
    const trendFactor = -0.05;  // Downward trend
    const noiseLevel = 0.02;    // Noise level
    
    const basePredictions = [];
    for (let i = 0; i < 30; i++) {
      // Calculate trend and add noise
      const trend = currentValue + (i * trendFactor);
      const noise = (Math.random() * 2 - 1) * noiseLevel * currentValue;
      const predictedValue = Math.max(0, trend + noise);
      basePredictions.push(predictedValue);
    }
    
    // Determine maintenance thresholds
    let warningThreshold = 70.0;  // generic %
    let criticalThreshold = 60.0;  // generic %
    
    if (component === 'brakes') {
      warningThreshold = 5.0;  // mm pad thickness
      criticalThreshold = 3.0;  // mm pad thickness
    } else if (component === 'battery') {
      warningThreshold = 12.0;  // V
      criticalThreshold = 11.0;  // V
    } else if (component === 'tyre') {
      warningThreshold = 4.0;  // mm tread depth
      criticalThreshold = 3.0;  // mm tread depth
    } else if (component === 'engine') {
      warningThreshold = 70.0;  // % oil level
      criticalThreshold = 60.0;  // % oil level
    }
    
    // Find days until maintenance needed
    let daysToMaintenance = 30;  // Default if no threshold crossed
    let maintenanceRequired = false;
    
    for (let i = 0; i < basePredictions.length; i++) {
      if ((component === 'brakes' || component === 'battery' || component === 'tyre') && 
          basePredictions[i] < warningThreshold) {
        daysToMaintenance = i;
        maintenanceRequired = true;
        break;
      } else if (component === 'engine' && basePredictions[i] < warningThreshold) {
        daysToMaintenance = i;
        maintenanceRequired = true;
        break;
      }
    }
    
    let remainingUsefulLifePercent = 100;
    if (warningThreshold !== criticalThreshold) {
      remainingUsefulLifePercent = ((currentValue - criticalThreshold) / 
                                   (warningThreshold - criticalThreshold)) * 100;
    }
    
    predictions[component] = {
      dates: dates,
      predictions: basePredictions,
      maintenance_required: maintenanceRequired,
      days_to_maintenance: daysToMaintenance,
      remaining_useful_life_percent: remainingUsefulLifePercent
    };
  }
  
  return predictions;
}

// Initialize data on module load
initialize_data();

// Main handler function
exports.handler = async function(event, context) {
  // Get the path parameter from the query
  const path = event.queryStringParameters.path || '';
  const component = event.path.split('/').pop();
  
  // Update data for most endpoints
  if (path === 'data') {
    update_data();
  }
  
  // Handle different API paths
  if (path === 'data') {
    return {
      statusCode: 200,
      headers: {
        'Content-Type': 'application/json',
        'Access-Control-Allow-Origin': '*'
      },
      body: JSON.stringify(vehicle_data)
    };
  } else if (path === 'alerts') {
    return {
      statusCode: 200,
      headers: {
        'Content-Type': 'application/json',
        'Access-Control-Allow-Origin': '*'
      },
      body: JSON.stringify(alerts_list)
    };
  } else if (path === 'predictions') {
    return {
      statusCode: 200,
      headers: {
        'Content-Type': 'application/json',
        'Access-Control-Allow-Origin': '*'
      },
      body: JSON.stringify(get_predictions())
    };
  } else if (path === 'component') {
    if (component in vehicle_data) {
      return {
        statusCode: 200,
        headers: {
          'Content-Type': 'application/json',
          'Access-Control-Allow-Origin': '*'
        },
        body: JSON.stringify(vehicle_data[component])
      };
    } else {
      return {
        statusCode: 404,
        headers: {
          'Content-Type': 'application/json',
          'Access-Control-Allow-Origin': '*'
        },
        body: JSON.stringify({ error: 'Component not found' })
      };
    }
  } else if (path === 'history') {
    if (component in historical_data) {
      return {
        statusCode: 200,
        headers: {
          'Content-Type': 'application/json',
          'Access-Control-Allow-Origin': '*'
        },
        body: JSON.stringify(historical_data[component])
      };
    } else {
      return {
        statusCode: 404,
        headers: {
          'Content-Type': 'application/json',
          'Access-Control-Allow-Origin': '*'
        },
        body: JSON.stringify({ error: 'Component history not found' })
      };
    }
  } else {
    return {
      statusCode: 404,
      headers: {
        'Content-Type': 'application/json',
        'Access-Control-Allow-Origin': '*'
      },
      body: JSON.stringify({ error: 'Endpoint not found' })
    };
  }
}; 