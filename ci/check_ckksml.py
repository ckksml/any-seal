"""Runs ckksml end to end on this wheel: encrypted predictions of a linear model and of a tree ensemble."""

import os

import numpy as np
from sklearn.datasets import load_breast_cancer
from sklearn.model_selection import train_test_split

os.environ["CKKSML_BACKEND"] = "seal"

import ckksml  # noqa: E402
from ckksml.ckks.libraries import get_library  # noqa: E402
from ckksml.sklearn import LogisticRegression, RandomForestClassifier  # noqa: E402

library = get_library("seal")
assert library.distribution == "ckksml-seal", library.distribution

X, y = load_breast_cancer(return_X_y=True)
X_train, X_test, y_train, _ = train_test_split(X, y, test_size=0.2, random_state=0)
X_test = X_test[:16]

for model in (LogisticRegression(max_iter=5000), RandomForestClassifier(n_estimators=4, max_depth=3, random_state=0)):
    model.fit(X_train, y_train).compile(X_train)
    simulated = model.predict_proba(X_test, fhe="simulate")
    encrypted = model.predict_proba(X_test, fhe="execute")
    error = float(np.abs(simulated - encrypted).max())
    print(f"{type(model).__name__}: max |execute - simulate| = {error:.1e}")
    assert error < 1e-3, error

print("ckksml", ckksml.__version__, "on ckksml-seal", library.version(), ": ok")
