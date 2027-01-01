import joblib
import matplotlib.pyplot as plt
import pandas as pd
from sklearn.compose import ColumnTransformer
from sklearn.ensemble import RandomForestClassifier
from sklearn.impute import SimpleImputer
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import accuracy_score, confusion_matrix
from sklearn.model_selection import train_test_split
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import OneHotEncoder, StandardScaler
from sklearn.svm import SVC
from sklearn.tree import DecisionTreeClassifier

passengers = pd.read_csv("train.csv")
chosen_columns = ["Pclass", "Sex", "Age", "SibSp", "Parch", "Fare", "Embarked"]

print("TITANIC DATA CHECK")
print("Dataset source: Kaggle Titanic - Machine Learning from Disaster")
print("\nFirst 5 rows:")
print(passengers[["Survived"] + chosen_columns].head().to_string(index=False))
print("\nLast 5 rows:")
print(passengers[["Survived"] + chosen_columns].tail().to_string(index=False))
print("\nShape:", passengers.shape)
print("Columns:", list(passengers.columns))
print("\nData types:")
print(passengers.dtypes)
print("\nMissing values:")
print(passengers.isnull().sum())
print("\nDuplicate rows:", passengers.duplicated().sum())
print("\nTarget column: Survived")
print("Selected input columns:", chosen_columns)
print("\nSurvival counts:")
print(passengers["Survived"].value_counts().sort_index())
print("\nSurvival rate by Sex:")
print(passengers.groupby("Sex")["Survived"].mean().round(3))
print("\nSurvival rate by Passenger Class:")
print(passengers.groupby("Pclass")["Survived"].mean().round(3))

# Chart 1: Number of passengers who survived or did not survive
counts = passengers["Survived"].value_counts().sort_index()
plt.figure(figsize=(7, 5))
plt.bar(["Did not survive", "Survived"], counts.values, color=["#c0392b", "#27ae60"])
plt.title("Titanic Survival Distribution")
plt.xlabel("Result")
plt.ylabel("Number of Passengers")
for index, value in enumerate(counts.values):
    plt.text(index, value + 10, str(value), ha="center")
plt.tight_layout()
plt.savefig("02_survival_chart.png")
plt.close()

# Chart 2: Survival rate by sex and passenger class
sex_rate = passengers.groupby("Sex")["Survived"].mean() * 100
class_rate = passengers.groupby("Pclass")["Survived"].mean() * 100

fig, axes = plt.subplots(1, 2, figsize=(10, 4))
axes[0].bar(sex_rate.index, sex_rate.values, color=["#e67e22", "#2980b9"])
axes[0].set_title("Survival Rate by Sex")
axes[0].set_ylabel("Survival Rate (%)")
axes[0].set_ylim(0, 100)

axes[1].bar(["Class 1", "Class 2", "Class 3"], class_rate.values, color="#16a085")
axes[1].set_title("Survival Rate by Passenger Class")
axes[1].set_ylabel("Survival Rate (%)")
axes[1].set_ylim(0, 100)

plt.tight_layout()
plt.savefig("03_relationships_chart.png")
plt.close()

features = passengers[chosen_columns]
target = passengers["Survived"]

features_train, features_test, target_train, target_test = train_test_split(
    features,
    target,
    test_size=0.2,
    random_state=42,
    stratify=target,
)

number_columns = ["Pclass", "Age", "SibSp", "Parch", "Fare"]
category_columns = ["Sex", "Embarked"]

number_steps = Pipeline([
    ("fill_missing", SimpleImputer(strategy="median")),
    ("scale_values", StandardScaler()),
])

category_steps = Pipeline([
    ("fill_missing", SimpleImputer(strategy="most_frequent")),
    ("make_numbers", OneHotEncoder(handle_unknown="ignore")),
])

prepare_data = ColumnTransformer([
    ("numbers", number_steps, number_columns),
    ("categories", category_steps, category_columns),
])

print("\nCLEANING AND SPLIT CHECK")
print("Training rows:", len(features_train))
print("Testing rows:", len(features_test))
print("Numeric missing values are filled with the training median.")
print("Category missing values are filled with the most common training value.")
print("Sex and Embarked are converted with one-hot encoding.")
print("Preprocessing is fitted only on training data to avoid data leakage.")

model_choices = {
    "Logistic Regression": LogisticRegression(max_iter=1000),
    "Decision Tree": DecisionTreeClassifier(random_state=42),
    "Random Forest": RandomForestClassifier(n_estimators=200, random_state=42),
    "SVM": SVC(),
}

results = []
trained_pipelines = {}

for model_name, model in model_choices.items():
    complete_pipeline = Pipeline([
        ("prepare", prepare_data),
        ("classifier", model),
    ])
    complete_pipeline.fit(features_train, target_train)
    predictions = complete_pipeline.predict(features_test)
    score = accuracy_score(target_test, predictions)

    results.append({
        "Model": model_name,
        "Test Accuracy": round(score, 4),
        "Accuracy (%)": round(score * 100, 2),
    })
    trained_pipelines[model_name] = complete_pipeline

comparison = pd.DataFrame(results).sort_values("Test Accuracy", ascending=False)
best_model_name = comparison.iloc[0]["Model"]
best_pipeline = trained_pipelines[best_model_name]
best_predictions = best_pipeline.predict(features_test)
matrix = confusion_matrix(target_test, best_predictions)

print("\nMODEL ACCURACY COMPARISON")
print(comparison.to_string(index=False))
print("\nBest model on this test split:", best_model_name)
print("Best test accuracy:", comparison.iloc[0]["Accuracy (%)"], "%")
print("\nBest model confusion matrix:")
print(matrix)
print("Correct predictions:", matrix[0][0] + matrix[1][1], "out of", len(target_test))
print("Wrong predictions:", matrix[0][1] + matrix[1][0], "out of", len(target_test))
print("Limitation: The highest test accuracy does not guarantee the best result for every new passenger.")

joblib.dump(best_pipeline, "best_survival_pipeline.pkl")
print("\nSaved complete pipeline as best_survival_pipeline.pkl")
print("Charts saved as 02_survival_chart.png and 03_relationships_chart.png")