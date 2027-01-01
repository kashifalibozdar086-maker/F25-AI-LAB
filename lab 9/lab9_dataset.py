import pandas as pd
pd.set_option("display.max_columns", None)
pd.set_option("display.width", 200)

data = pd.read_csv("StudentPerformanceFactors.csv")

show_columns = [
    "Hours_Studied",
    "Attendance",
    "Sleep_Hours",
    "Previous_Scores",
    "Tutoring_Sessions",
    "Physical_Activity",
    "Exam_Score",
]

print("First 5 Rows:")
print(data[show_columns].head())

print("\nLast 5 Rows:")
print(data[show_columns].tail())

print("\nDataset Shape:")
print(data.shape)

print("\nColumn Names:")
print(list(data.columns))

target = "Exam_Score"
features = [column for column in data.columns if column != target]

print("\nPrediction Target:", target)
print("Input Features:", features)