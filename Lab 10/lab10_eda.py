import pandas as pd

pd.set_option("display.max_columns", None)
pd.set_option("display.width", 200)

data = pd.read_csv("StudentPerformanceFactors.csv")

print("Dataset Shape:")
print(data.shape)

print("\nColumn Names:")
print(list(data.columns))

print("\nData Information:")
data.info()

print("\nSummary Statistics:")
print(data.describe())

print("\nMissing Values:")
print(data.isnull().sum())

print("\nDuplicate Rows:")
print(data.duplicated().sum())

import matplotlib.pyplot as plt

plt.figure(figsize=(8, 5))
plt.hist(data["Exam_Score"], bins=20)
plt.title("Distribution of Exam Score")
plt.xlabel("Exam Score")
plt.ylabel("Number of Students")
plt.tight_layout()
plt.savefig("02_exam_score_plot.png")
plt.show()

print("\nPlot saved as 02_exam_score_plot.png")

clean_data = data.copy()

print("\nBefore Cleaning Shape:")
print(clean_data.shape)

clean_data = clean_data.drop_duplicates()

for column in clean_data.columns:
    if clean_data[column].dtype == "str":
        most_common = clean_data[column].mode()[0]
        clean_data[column] = clean_data[column].fillna(most_common)

clean_data = pd.get_dummies(clean_data, drop_first=True)
clean_data = clean_data.astype(int)

print("\nAfter Cleaning Shape:")
print(clean_data.shape)

print("\nMissing Values After Cleaning:")
print(clean_data.isnull().sum().sum())

print("\nDuplicate Rows After Cleaning:")
print(clean_data.duplicated().sum())

clean_data.to_csv("student_performance_cleaned.csv", index=False)

print("\nCleaned file saved as student_performance_cleaned.csv")