# lime_explainer.py
from lime.lime_tabular import LimeTabularExplainer
import pandas as pd
import numpy as np

# You should reuse this same training data format you used when training
training_data = pd.read_csv('models/lime_training_data1.csv')  # load your original data here

# Setup LIME explainer once globally
explainer = LimeTabularExplainer(
    training_data.values,
    feature_names=training_data.columns,
    class_names=["No Churn", "Churn"],
    mode="classification"
)


def explain_lime_for_input(input_df, model):
    input_np = input_df.values[0]
    exp = explainer.explain_instance(input_np, model.predict_proba, num_features=10)
    return exp.as_html(), exp
