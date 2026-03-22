# Data Science Concepts

## Data Preprocessing
Data preprocessing involves cleaning and transforming raw data before feeding it to ML models.
Key steps:
- Handling missing values: Drop rows or fill with mean/median/mode.
- Outlier removal: Use IQR or z-score to detect and remove outliers.
- Feature scaling: Normalize (0-1) or standardize (mean=0, std=1) numerical features.
- Encoding categoricals: Label encoding or one-hot encoding for text categories.

## Train-Test Split
Data is split into training (80%) and testing (20%) sets to evaluate model performance.
The training set is used to train the model; the test set is used to evaluate it on unseen data.
Use sklearn: from sklearn.model_selection import train_test_split
X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.2, random_state=42)

## Overfitting and Underfitting
Overfitting: Model performs well on training data but poorly on new test data.
  Solutions: L1/L2 regularization, dropout (neural nets), cross-validation, more training data.
Underfitting: Model is too simple and performs poorly on both training and test data.
  Solutions: Use a more complex model, add features, reduce regularization.

## Evaluation Metrics
Classification metrics:
  - Accuracy: (TP + TN) / total — overall correctness
  - Precision: TP / (TP + FP) — how many predicted positives are correct
  - Recall: TP / (TP + FN) — how many actual positives are detected
  - F1-Score: Harmonic mean of precision and recall
  - ROC-AUC: Area under the ROC curve, measures discrimination ability

Regression metrics:
  - MAE (Mean Absolute Error): Average of absolute differences
  - MSE (Mean Squared Error): Average of squared differences (penalizes large errors)
  - RMSE: Square root of MSE, in original units
  - R-squared: Proportion of variance explained by the model (1 is perfect)

## Feature Engineering
Feature engineering is creating new informative features from existing data.
Examples: extracting weekday from a date, combining two columns, computing ratios.
Good feature engineering often improves model performance more than changing the algorithm.

## Cross-Validation
Cross-validation evaluates model performance more reliably than a single train-test split.
K-Fold CV: Split data into k folds, train on k-1 folds, test on 1 fold, repeat k times.
Average the scores across all folds for a robust performance estimate.
