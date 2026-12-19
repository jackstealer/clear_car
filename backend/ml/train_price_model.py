"""Train XGBoost price prediction model."""
from datetime import date
import pandas as pd
from sklearn.model_selection import train_test_split
from sklearn.preprocessing import LabelEncoder
from sklearn.metrics import mean_absolute_percentage_error, r2_score
from xgboost import XGBRegressor
import joblib
import logging

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


def train_price_model(data_path: str, output_path: str = './price_model.joblib'):
    """
    Train XGBoost model for used car price prediction.
    
    Args:
        data_path: Path to CSV file with training data
        output_path: Path to save trained model
    """
    logger.info(f"Loading data from {data_path}")
    
    # Load data
    df = pd.read_csv(data_path)
    
    # Feature engineering
    logger.info("Engineering features...")
    df['car_age'] = date.today().year - df['year']
    
    # Encode categorical features
    encoders = {}
    categorical_cols = ['make', 'model', 'fuel', 'city']
    
    for col in categorical_cols:
        le = LabelEncoder()
        df[f'{col}_enc'] = le.fit_transform(df[col].astype(str))
        encoders[col] = le
    
    # Same features, in the same order, as _predict_price in services/price_service.py
    feature_cols = ['make_enc', 'model_enc', 'car_age', 'km_driven', 'fuel_enc', 'city_enc']
    
    X = df[feature_cols]
    y = df['selling_price']
    
    # Split data
    X_train, X_test, y_train, y_test = train_test_split(
        X, y, test_size=0.2, random_state=42
    )
    
    logger.info(f"Training on {len(X_train)} samples, testing on {len(X_test)} samples")
    
    # Train model
    logger.info("Training XGBoost model...")
    model = XGBRegressor(
        n_estimators=500,
        learning_rate=0.05,
        max_depth=6,
        subsample=0.8,
        colsample_bytree=0.8,
        random_state=42,
        early_stopping_rounds=50
    )
    
    model.fit(
        X_train, y_train,
        eval_set=[(X_test, y_test)],
        verbose=50
    )
    
    # Evaluate
    logger.info("Evaluating model...")
    y_pred = model.predict(X_test)
    
    mape = mean_absolute_percentage_error(y_test, y_pred) * 100
    r2 = r2_score(y_test, y_pred)
    
    logger.info(f"MAPE: {mape:.2f}%")
    logger.info(f"R²: {r2:.4f}")
    
    # Feature importance
    feature_importance = pd.DataFrame({
        'feature': feature_cols,
        'importance': model.feature_importances_
    }).sort_values('importance', ascending=False)
    
    logger.info("\nFeature Importance:")
    logger.info(feature_importance.to_string())
    
    # Save model
    logger.info(f"Saving model to {output_path}")
    joblib.dump({
        'model': model,
        'encoders': encoders,
        'feature_cols': feature_cols,
        'metrics': {
            'mape': mape,
            'r2': r2
        }
    }, output_path)
    
    logger.info("Training complete!")
    
    return model, encoders


if __name__ == "__main__":
    import sys
    
    if len(sys.argv) < 2:
        print("Usage: python train_price_model.py <data_path> [output_path]")
        print("Example: python train_price_model.py ./data/used_cars.csv ./price_model.joblib")
        sys.exit(1)
    
    data_path = sys.argv[1]
    output_path = sys.argv[2] if len(sys.argv) > 2 else './price_model.joblib'
    
    train_price_model(data_path, output_path)
