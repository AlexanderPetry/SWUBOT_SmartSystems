# train_model.py
import os
import glob
import numpy as np
import pandas as pd
from sklearn.model_selection import train_test_split
from sklearn.preprocessing import StandardScaler
from sklearn.neural_network import MLPClassifier
from sklearn.metrics import classification_report
import joblib  # pip install joblib

DATA_DIR = "Labeled_data"
MODEL_PATH = "model.joblib"
SCALER_PATH = "scaler.joblib"

def load_clip_csv(path):
    df = pd.read_csv(path)
    # label is same for all rows in this file
    label = int(df["label"].iloc[0])

    # drop non-feature columns
    feats = df.drop(columns=["frame_idx", "label"]).values  # shape (T, F)
    # aggregate over time: mean and std for each feature
    mean = feats.mean(axis=0)
    std = feats.std(axis=0)
    clip_feat = np.concatenate([mean, std], axis=0)  # shape (2F,)
    return clip_feat, label

def load_dataset():
    X, y = [], []
    # match all CSVs in the folder
    for csv_path in glob.glob(os.path.join(DATA_DIR, "*.csv")):
        feat, label = load_clip_csv(csv_path)
        X.append(feat)
        y.append(label)

    if not X:
        raise RuntimeError(f"No CSV files found in {DATA_DIR}. Check path and pattern.")

    X = np.stack(X, axis=0)
    y = np.array(y)
    print("Loaded dataset:", X.shape, y.shape)
    return X, y


def main():
    X, y = load_dataset()

    # split train / test
    X_train, X_test, y_train, y_test = train_test_split(
        X, y, test_size=0.2, random_state=42, stratify=y
    )

    # scale features
    scaler = StandardScaler()
    X_train_scaled = scaler.fit_transform(X_train)
    X_test_scaled = scaler.transform(X_test)

    # simple MLP classifier
    clf = MLPClassifier(
        hidden_layer_sizes=(128, 64),
        activation="relu",
        max_iter=200,
        random_state=42
    )
    clf.fit(X_train_scaled, y_train)

    # evaluate
    y_pred = clf.predict(X_test_scaled)
    print(classification_report(y_test, y_pred))

    # save model + scaler
    joblib.dump(clf, MODEL_PATH)
    joblib.dump(scaler, SCALER_PATH)
    print("Saved model to", MODEL_PATH, "and scaler to", SCALER_PATH)

if __name__ == "__main__":
    main()
