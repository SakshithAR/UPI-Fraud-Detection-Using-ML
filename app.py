from flask import Flask, render_template, request
import pickle
import pandas as pd

app = Flask(__name__)

model = pickle.load(open('model/rfc_model.pkl', 'rb'))
encoders = pickle.load(open('model/encoders.pkl', 'rb'))

@app.route('/')
def home():
    return render_template('home.html')

@app.route('/about')
def about():
    return render_template('about.html')

@app.route('/index')
def index():
    return render_template('index.html')

users = {
    "admin": "admin123",
    "guest": "guest"
}

@app.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        username = request.form['username']
        password = request.form['password']
        if username in users and users[username] == password:
            return render_template('index.html')
        else:
            error = "Incorrect username or password. Please try again."
            return render_template('login.html', error=error)
    return render_template('login.html')

@app.route('/predict', methods=['POST'])
def predict():
    def to_float(val, default=0.0):
        try:
            return float(val)
        except:
            return default

    latitude = to_float(request.form.get('Latitude'))
    longitude = to_float(request.form.get('Longitude'))

    data = {
        'Amount': to_float(request.form['Amount']),
        'MerchantCategory': request.form['MerchantCategory'],
        'TransactionType': request.form['TransactionType'],
        'Latitude': latitude,
        'Longitude': longitude,
        'AvgTransactionAmount': to_float(request.form['AvgTransactionAmount']),
        'UnusualLocation': request.form.get('UnusualLocation') == 'yes',
        'UnusualAmount': request.form.get('UnusualAmount') == 'yes',
        'NewDevice': request.form.get('NewDevice') == 'yes',
        'FailedAttempts': int(request.form['FailedAttempts']),
        'BankName': request.form['BankName'],
        'Transaction_frequency': request.form['Transaction_frequency']
    }

    df = pd.DataFrame([data])

    for col in ['MerchantCategory','TransactionType','UnusualLocation',
                'UnusualAmount','NewDevice','BankName']:
        df[col] = encoders[col].transform(df[[col]])

    df['Transaction_frequency'] = encoders['Transaction_frequency'].transform(
        df[['Transaction_frequency']].values
    )

    expected_order = ['Amount','MerchantCategory','TransactionType','Latitude',
                      'Longitude','AvgTransactionAmount','UnusualLocation','UnusualAmount',
                      'NewDevice','FailedAttempts','BankName','Transaction_frequency']
    df = df[expected_order]

    prediction = int(model.predict(df)[0])
    prediction_status = "fraud" if prediction == 1 else "safe"

    return render_template('result.html', status=prediction_status)

if __name__ == '__main__':
    app.run(debug=True)
