from flask import Flask, render_template, request, redirect, flash, url_for
import pandas as pd
import os

app = Flask(__name__)
app.secret_key = 'secret'

# Folder for uploaded files
UPLOAD_FOLDER = 'uploads'
app.config['UPLOAD_FOLDER'] = UPLOAD_FOLDER
os.makedirs(UPLOAD_FOLDER, exist_ok=True)

# Landing Page
@app.route('/')
def landing():
    return render_template('landing.html')

# Main Upload & Prediction Page
@app.route('/index')
def index():
    return render_template('index.html')





# About Page
@app.route('/about')
def about():
    return render_template('about.html')
#conatct page
@app.route('/contact')
def contact():
    return render_template('contact.html')


# Prediction Logic
@app.route('/predict', methods=['POST'])
def predict():
    parent_file = request.files.get('parent_file')
    patient_file = request.files.get('patient_file')

    if not parent_file or not patient_file:
        flash('⚠️ Upload both Parent & Patient reports')
        return redirect(url_for('index'))

    if parent_file.filename == '' or patient_file.filename == '':
        flash('⚠️ Please upload valid files')
        return redirect(url_for('index'))

    try:
        parent_df = pd.read_csv(parent_file)
        patient_df = pd.read_csv(patient_file)
    except Exception as e:
        flash('❌ File is not a valid health report')
        return redirect(url_for('index'))

    # Load disease dataset
    try:
        disease_df = pd.read_csv('disease_dataset.csv')
    except FileNotFoundError:
        flash('❌ Disease dataset not found')
        return redirect(url_for('index'))

    if 'Known_Conditions' not in parent_df.columns:
        flash("❌ 'Known_Conditions' column missing in Parent Report")
        return redirect(url_for('index'))

    diseases_found = []

    for conditions in parent_df['Known_Conditions']:
        if pd.isna(conditions):
            continue
        for disease in conditions.split(','):
            disease = disease.strip()
            match = disease_df[disease_df['Disease'].str.lower() == disease.lower()]
            if not match.empty:
                prob = int(match['Inheritance_Probability (%)'].values[0])
                suggestion = match['Prevention_Suggestion'].values[0]
                diseases_found.append({
                    'disease': disease,
                    'probability': prob,
                    'suggestion': suggestion
                })

    if not diseases_found:
        flash('✨ No inherited diseases found from Parent Report')
        return redirect(url_for('index'))

    return render_template('result.html', diseases=diseases_found)


if __name__ == '__main__':
    app.run(debug=True)
