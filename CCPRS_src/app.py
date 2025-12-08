from flask import Flask, render_template, request, redirect, url_for
import pandas as pd
import xgboost as xgb
from lime_explainer import explain_lime_for_input  # Custom function you created for LIME

# mysql connection start
from flask import Flask, render_template, request,jsonify, redirect, url_for, session, flash
import mysql.connector
from mysql.connector import Error
from werkzeug.security import generate_password_hash, check_password_hash
import re
import json
from datetime import datetime

app = Flask(__name__)
app.secret_key = 'ccprs_final_year_project'  

# con =mysql.connector.connect()
db_config = {
    
    'host' : 'localhost',
    'user' : 'praveen',
    'password' : 'project786$',
    'database' : 'CCPRS'
}

@app.route('/')
def welcome():
    return render_template('welcome.html')

def get_db_connection():
    return mysql.connector.connect(**db_config)

# User Signup
@app.route('/signup', methods=['GET', 'POST'])
def signup():
    if request.method == 'POST':
        username = request.form['username'].strip()
        email = request.form['email'].strip().lower()
        password = request.form['password']
        confirm_password = request.form['confirm_password']

        # Server-side validation
        if not re.match(r"^[A-Za-z0-9_]{3,20}$", username):
            flash("Invalid username. Only letters, numbers, underscores allowed.", "danger")
            return redirect(url_for('signup'))

        if not re.match(r"[^@]+@[^@]+\.[^@]+", email):
            flash("Invalid email address.", "danger")
            return redirect(url_for('signup'))

        if password != confirm_password:
            flash("Passwords do not match.", "danger")
            return redirect(url_for('signup'))

        if not re.match(r"^(?=.*[a-z])(?=.*[A-Z])(?=.*\d).{8,}$", password):
            flash("Password must be at least 8 characters with uppercase, lowercase and number.", "danger")
            return redirect(url_for('signup'))

        con = get_db_connection()
        cursor = con.cursor()

        cursor.execute("SELECT * FROM users WHERE email = %s OR username = %s", (email, username))
        if cursor.fetchone():
            flash("Email or username already exists.", "danger")
            return redirect(url_for('signup'))

        hashed_password = generate_password_hash(password)
        cursor.execute("INSERT INTO users (username, email, password) VALUES (%s, %s, %s)",
                       (username, email, hashed_password))
        con.commit()
        cursor.close()
        con.close()
        flash("Signup successful. Please login.", "success")
        return redirect(url_for('login'))

    return render_template('signup.html')

# User Login
@app.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        email = request.form['email'].strip().lower()
        password = request.form['password']

        con = get_db_connection()
        cursor = con.cursor(dictionary=True)
        cursor.execute("SELECT * FROM users WHERE email = %s", (email,))
        user = cursor.fetchone()
        cursor.close()
        con.close()

        if user and check_password_hash(user['password'], password):
            session['user_id'] = user['id']
            session['username'] = user['username']
            flash("Logged in successfully!", "success")
            return redirect(url_for('index'))  # Assume a dashboard route
        else:
            flash("Invalid email or password.", "danger")
            return redirect(url_for('login'))

    return render_template('login.html')

# User Logout
@app.route('/logout')
def logout():
    session.clear()
    flash("Logged out successfully.", "info")
    return redirect(url_for('login'))

# Admin Signup
@app.route('/admin/signup', methods=['GET', 'POST'])
def admin_signup():
    if request.method == 'POST':
        email = request.form['email'].strip().lower()
        password = request.form['password']
        confirm_password = request.form['confirm_password']

        if password != confirm_password:
            flash("Passwords do not match.", "danger")
            return redirect(url_for('admin_signup'))

        if not re.match(r"^(?=.*[a-z])(?=.*[A-Z])(?=.*\d).{8,}$", password):
            flash("Password must be at least 8 characters with uppercase, lowercase, and number.", "danger")
            return redirect(url_for('admin_signup'))

        con = get_db_connection()
        cursor = con.cursor()
        cursor.execute("SELECT * FROM admins WHERE email = %s", (email,))
        if cursor.fetchone():
            flash("Email already exists.", "danger")
            cursor.close()
            con.close()
            return redirect(url_for('admin_signup'))  # ✅ ensure return here

        hashed_password = generate_password_hash(password)
        cursor.execute("INSERT INTO admins (email, password) VALUES (%s, %s)", (email, hashed_password))
        con.commit()
        cursor.close()
        con.close()
        flash("Admin account created successfully.", "success")
        return redirect(url_for('admin_login'))

    # ✅ Fallback return for GET request
    return render_template('admin_signup.html')


# Admin Login
@app.route('/admin/login', methods=['GET', 'POST'])
def admin_login():
    if request.method == 'POST':
        email = request.form['email'].strip().lower()
        password = request.form['password']

        con = get_db_connection()
        cursor = con.cursor()
        cursor.execute("SELECT * FROM admins WHERE email = %s", (email,))
        admin = cursor.fetchone()
        cursor.close()
        con.close()

        if admin and check_password_hash(admin[2], password):  # Use hashed password at index 2
            session['admin_id'] = admin[0]
            session['admin_email'] = admin[1]
            flash("Admin logged in successfully.", "success")
            return redirect(url_for('admin_dashboard'))
        else:
            flash("Invalid email or password.", "danger")
            return redirect(url_for('admin_login'))

    return render_template('admin_login.html')

# Admin Logout
@app.route('/admin/logout')
def admin_logout():
    session.pop('admin_email', None)
    flash("Logged out successfully.", "info")
    return redirect(url_for('admin_login'))

# Admin Dashboard
@app.route('/admin/dashboard')
def admin_dashboard():
    if 'admin_id' not in session:
        return redirect(url_for('admin_login'))

    con = get_db_connection()
    cursor = con.cursor()
    cursor.execute("SELECT * FROM users")
    users = cursor.fetchall()
    cursor.close()
    con.close()

    return render_template('admin_dashboard.html', users=users)


# Helper function to validate table name
def is_valid_table_name(table_name):
    # Check if the table name only contains alphanumeric characters and underscores (no SQL injection risk)
    return table_name.isidentifier()

# Get list of tables
@app.route('/getTable', methods=['GET'])
def get_tables():
    try:
        con = mysql.connector.connect(**db_config)
        if con.is_connected():
            cursor = con.cursor()
            cursor.execute("SHOW TABLES;")
            tables = cursor.fetchall()
            cursor.close()
            con.close()
            table_names = [table[0] for table in tables]
            return jsonify({"tables": table_names}), 200
        else:
            return jsonify({"error": "Database connection failed."}), 500
    except Error as e:
        return jsonify({"error": str(e)}), 500

# Get data from specific table
@app.route('/getTableData/<table_name>', methods=['GET'])
def get_table_data(table_name):
    # Validate table name
    if not is_valid_table_name(table_name):
        return jsonify({"error": "Invalid table name."}), 400
    
    try:
        con = mysql.connector.connect(**db_config)
        if con.is_connected():
            cursor = con.cursor()
            cursor.execute(f"SELECT * FROM `{table_name}` LIMIT 100;")  # Limit for safety
            rows = cursor.fetchall()
            columns = [desc[0] for desc in cursor.description]
            cursor.close()
            con.close()
            return jsonify({"columns": columns, "rows": rows}), 200
        else:
            return jsonify({"error": "Database connection failed."}), 500
    except Error as e:
        return jsonify({"error": str(e)}), 500



from flask import request, jsonify
from datetime import datetime
import dateutil.parser
from datetime import datetime
from datetime import datetime
from flask import jsonify, request

from flask import jsonify, request
from datetime import datetime

@app.route('/admin/update_record/<table>', methods=['POST'])
def update_record(table):
    print(f"Updating record in table: {table}")  # Debugging line
    data = request.get_json()
    record_id = data.get('id')
    
    if not record_id:
        return jsonify({'success': False, 'error': 'Missing ID in request data'})

    try:
        # Fetch current column names excluding 'id'
        con = get_db_connection()
        cursor = con.cursor()
        cursor.execute(f"SHOW COLUMNS FROM {table}")
        columns = [col[0] for col in cursor.fetchall() if col[0] != 'id']

        # Specify columns to be excluded
        exclude_columns = ['submitted_at', 'created_at','submission_time']

        # Filter out the excluded columns and date/time fields
        update_data = {}
        for col in columns:
            if col in data:
                if col in exclude_columns:
                    continue  # Skip specified columns
                if 'date' in col.lower() or 'time' in col.lower():
                    continue  # Skip date/time columns
                update_data[col] = data[col]

        # Prepare SET clause dynamically
        set_clause = ', '.join([f"{col}=%s" for col in update_data])
        values = list(update_data.values())

        # Update the record in the database
        update_sql = f"UPDATE {table} SET {set_clause} WHERE id=%s"
        cursor.execute(update_sql, values + [record_id])
        con.commit()
        flash("Record deleted successfully!", "success")
        return jsonify({'success': True})
    except Exception as e:
        flash(f"Delete record failed: {str(e)}", "danger")
        return jsonify({'success': False, 'error': str(e)})


@app.route('/admin/delete_record/<table>/<int:record_id>', methods=['POST'])
def delete_record(table, record_id):
    try:
        con = get_db_connection()
        cursor = con.cursor()
        cursor.execute(f"DELETE FROM {table} WHERE id = %s", (record_id,))
        con.commit()
        cursor.close()
        con.close()
        flash("Record deleted successfully!", "success")
        return jsonify({'success': True})
    except Error as e:
        flash(f"Delete record failed: {str(e)}", "danger")
        return jsonify({'error': str(e)})
    


# Delete User
@app.route('/admin/delete_user/<int:user_id>', methods=['POST'])
def delete_user(user_id):
    if 'admin_id' not in session:
        return redirect(url_for('admin_login'))
    try:
        con = get_db_connection()
        cursor = con.cursor()
        cursor.execute("DELETE FROM users WHERE id = %s", (user_id,))
        con.commit()
        cursor.close()
        con.close()
        flash("User deleted successfully.", "success")
        return redirect(url_for('admin_dashboard'))
    except Error as e:
        flash(f"Delete user failed: {str(e)}", "danger")
        return redirect(url_for('admin_dashboard'))

# mysql connection end

# =========================================================
# Load trained XGBoost model
model = xgb.XGBClassifier()
model.load_model("telecom_xgmodel1.json")

# Feature list for form (should match training features exactly)
form_features  = [
    'Gender', 'Senior Citizen', 'Partner', 'Dependents', 'Tenure Months',
    'Phone Service', 'Multiple Lines', 'Internet Service', 'Online Security',
    'Online Backup', 'Device Protection', 'Tech Support', 'Streaming TV',
    'Streaming Movies', 'Contract', 'Paperless Billing', 'Payment Method',
    'Monthly Charges', 'Total Charges'
]
# =========================================================
@app.route('/home')
def index():
    return render_template('index.html')

# =========================================================

@app.route('/telecom_predict')
def telecom_predict():
    # return "<h1>telecom_predict</h1>" 
    return render_template('telecom_predict.html',features=form_features )

@app.route('/predict', methods=['POST'])
def predict():
    # Label encoding maps (same as you had)
    label_maps = {
        "Gender": {"Female": 0, "Male": 1},
        "Senior Citizen": {"No": 0, "Yes": 1},
        "Partner": {"No": 0, "Yes": 1},
        "Dependents": {"No": 0, "Yes": 1},
        "Phone Service": {"No": 0, "Yes": 1},
        "Multiple Lines": {"No": 0, "Yes": 1, "Yes, with phone": 2},
        "Internet Service": {"No": 0, "DSL": 1, "Fiber optic": 2},
        "Online Security": {"No": 0, "Yes": 1, "No internet service": 2},
        "Online Backup": {"No": 0, "Yes": 1, "No internet service": 2},
        "Device Protection": {"No": 0, "Yes": 1, "No internet service": 2},
        "Tech Support": {"No": 0, "Yes": 1, "No internet service": 2},
        "Streaming TV": {"No": 0, "Yes": 1, "No internet service": 2},
        "Streaming Movies": {"No": 0, "Yes": 1, "No internet service": 2},
        "Contract": {"Month-to-month": 0, "One year": 1, "Two year": 2},
        "Paperless Billing": {"No": 0, "Yes": 1},
        "Payment Method": {
            "Electronic check": 0, "Mailed check": 1,
            "Bank transfer (automatic)": 2, "Credit card (automatic)": 3
        }
    }

    # Collect and encode user input
    input_data = [request.form.get(f) for f in form_features]

    input_df = pd.DataFrame([input_data], columns=form_features)
    print(input_df)
    print(type(input_df))
    for col, mapping in label_maps.items():
        input_df[col] = input_df[col].map(mapping)

    for col in ['Tenure Months', 'Monthly Charges', 'Total Charges']:
        input_df[col] = pd.to_numeric(input_df[col], errors='coerce')

    input_df = input_df.astype(float)

    # Model prediction
    prediction = model.predict(input_df)[0]
    prediction_proba = model.predict_proba(input_df)[0]

    # Save to MySQL start
    # try: 
    conn = get_db_connection()
    cursor = conn.cursor()

    
    insert_query = '''
        INSERT INTO churn_submissions (
    Gender, SeniorCitizen, Partner, Dependents, Tenure,
    PhoneService, MultipleLines, InternetService, OnlineSecurity,
    OnlineBackup, DeviceProtection, TechSupport, StreamingTV,
    StreamingMovies, Contract, PaperlessBilling, PaymentMethod,
    MonthlyCharges, TotalCharges
    ) VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s)

    '''


    raw = request.form
    cursor.execute(insert_query, (
    raw.get("Gender"),
    raw.get("Senior Citizen"),
    raw.get("Partner"),
    raw.get("Dependents"),
    int(raw.get("Tenure Months")),
    raw.get("Phone Service"),
    raw.get("Multiple Lines"),
    raw.get("Internet Service"),
    raw.get("Online Security"),
    raw.get("Online Backup"),
    raw.get("Device Protection"),
    raw.get("Tech Support"),
    raw.get("Streaming TV"),
    raw.get("Streaming Movies"),
    raw.get("Contract"),
    raw.get("Paperless Billing"),
    raw.get("Payment Method"),
    float(raw.get("Monthly Charges")),
    float(raw.get("Total Charges"))
))

   
    conn.commit()
    cursor.close() 
    conn.close()
   
    # Get LIME explanation and explainer object
    explanation_html,  lime_explanation = explain_lime_for_input(input_df, model)

    # Extract feature weights
    feature_weights =  lime_explanation.as_list()
    churn_features = [(f, w) for f, w in feature_weights if w > 0]
    no_churn_features = [(f, w) for f, w in feature_weights if w <= 0]


    # Step 1: Define mapping from churn feature to strategies
    strategy_map = {
        'Contract <= 0.0': 'Offer long-term contract discounts (1-year/2-year plans).',
        'Online Security <= 0.0': 'Promote online security add-on as a bundled offer.',
        'Online Backup <= 0.0': 'Highlight the importance of online backup and offer a free trial.',
        'Tech Support <= 0.0': 'Educate about tech support benefits or offer a free trial.',
        'Device Protection <= 0.0': 'Bundle device protection with other services or provide trial offers.',
        'Streaming TV <= 0.0': 'Promote streaming packages or suggest bundles with internet plans.',
        'Streaming Movies <= 0.0': 'Offer personalized movie bundles or trial offers.',
        'Phone Service <= 0.0': 'Educate on benefits of phone service or offer free activation.',
        'Multiple Lines <= 0.0': 'Promote family/multi-line discounts to add more users.',
        'Internet Service <= 0.0': 'Engage customer to offer upgraded internet options.',
        'Dependents <= 0.0': 'Promote family or shared plans.',
        'Partner <= 0.0': 'Offer couple or dual-user plan discounts or referral rewards.',
        'Senior Citizen <= 0.0': 'Promote senior-specific offers like simplified billing or personal support.',
        'Paperless Billing <= 0.0': 'Encourage switching to paperless billing with a bonus.',
        'Payment Method <= 0.0': 'Suggest setting up auto-pay for convenience and small discounts.',
        'Tenure Months <= 3.0': 'Provide onboarding support and early loyalty perks to engage new users.',
        'Tenure Months > 49.0': 'Offer loyalty rewards or appreciation incentives.',
        'Monthly Charges > 74.90': 'Offer discounts or lower-cost bundled plans.',
        'Monthly Charges <= 20.00': 'Upsell with value-added services that improve satisfaction.',
        'Total Charges > 5036.25': 'Suggest loyalty discounts for long-term valuable users.',
        'Total Charges <= 100.00': 'Provide onboarding materials or starter guides to boost early engagement.',
        'Gender <= 0.0': 'Offer women-centric offers, support channels, or educational resources (if applicable).'
    }


    # Step 2: Generate personalized suggestions
    personalized_strategies = []

    for feature, weight in churn_features:
        for key, suggestion in strategy_map.items():
            if key.split()[0] in feature and key.split()[1] in feature:
                personalized_strategies.append((feature, suggestion))
                break


    # Previous page content captured for print only
    # previous_content = request.form.get('previous_content', '') 


    return render_template("telecom_result.html",
                        #    previous_content = previous_content, 
                           prediction=prediction,
                           probability=round(prediction_proba[1] * 100, 2),
                           explanation_html=explanation_html,
                           churn_features=churn_features,
                           no_churn_features=no_churn_features,
                           strategies=personalized_strategies)
# =========================================================

@app.route('/telecom_result')
def telecom_result():
    # Optionally redirect to home if accessed directly
    return redirect(url_for('telecom_predict'))

# =========================================================
@app.route('/analysis')
def analysis():
    return render_template('analysis.html')
# =========================================================

@app.route('/features')
def features():
    return render_template('features.html')
# =========================================================
@app.route('/contact', methods=['GET', 'POST'])
def contact():
    if request.method == 'POST':
        name = request.form['name']
        email = request.form['email']
        reason = request.form['reason']
        message = request.form['message']

        try:
            con = get_db_connection()
            cursor = con.cursor(dictionary=True)
            cursor.execute("""
                INSERT INTO inquiries (name, email, reason, message)
                VALUES (%s, %s, %s, %s)
            """, (name, email, reason, message))
            con.commit()
            cursor.close()
            con.close()

            flash("Your message has been submitted successfully!", "success")
        except Exception as e:
            flash(f"An error occurred: {str(e)}", "danger")

        return redirect('/contact')

    return render_template('contact.html')

# =========================================================
@app.route('/about')
def about():
    return render_template('about.html')

# =========================================================
@app.route('/pdf')
def pdf():
    # return render_template('index.html')
    return '<h1>PDF Successfully Downloaded</h1>'
# =========================================================

if __name__ == '__main__':
    app.run(debug=True)
