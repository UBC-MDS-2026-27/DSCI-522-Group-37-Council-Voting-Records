"""Train council voting classifiers, evaluate the selected model, and save results."""

import pickle
import sys
from pathlib import Path

import click
import matplotlib.pyplot as plt
import pandas as pd
from sklearn.dummy import DummyClassifier
from sklearn.metrics import (
    ConfusionMatrixDisplay,
    RocCurveDisplay,
    accuracy_score,
    balanced_accuracy_score,
    confusion_matrix,
    roc_auc_score,
)
from sklearn.model_selection import GridSearchCV, StratifiedKFold, cross_validate

# Allow direct execution from scripts/ while importing project helpers.
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from src.build_logistic_model import build_logistic_model


@click.command()
@click.option(
    "--train-path",
    type=click.Path(exists=True, dir_okay=False, path_type=Path),
    required=True,
    help="Path to the training CSV.",
)
@click.option(
    "--test-path",
    type=click.Path(exists=True, dir_okay=False, path_type=Path),
    required=True,
    help="Path to the testing CSV.",
)
@click.option(
    "--output-path",
    type=click.Path(file_okay=False, path_type=Path),
    required=True,
    help="Directory for the fitted model, tables, and figure.",
)
@click.option(
    "--seed",
    type=int,
    default=123,
    show_default=True,
    help="Random seed for cross-validation and model fitting.",
)
def main(train_path, test_path, output_path, seed):
    """Fit and evaluate models predicting unanimous council votes."""
    plt.switch_backend("Agg")
    output_path.mkdir(parents=True, exist_ok=True)

    train_votes = pd.read_csv(train_path)
    test_votes = pd.read_csv(test_path)

    features = ["meeting_type", "year"]
    target = "is_unanimous"
    X_train, y_train = train_votes[features], train_votes[target]
    X_test, y_test = test_votes[features], test_votes[target]

    models = {
        "Dummy (Most Frequent)": DummyClassifier(strategy="most_frequent"),
        "Logistic Regression": build_logistic_model(features, seed=seed),
        "Logistic Regression (Balanced)": build_logistic_model(
            features, class_weight="balanced", seed=seed
        ),
    }

    # Compare models using training data only.
    cv = StratifiedKFold(n_splits=5, shuffle=True, random_state=seed)
    scoring = ["accuracy", "balanced_accuracy", "roc_auc"]
    cv_rows = []

    # Tune both logistic models on the same training folds. Keep the dummy
    # baseline untuned and preserve the existing cross-validation CSV schema.
    c_values = [0.001, 0.01, 0.1, 1.0, 10.0, 100.0]
    for name, model in models.items():
        if name == "Dummy (Most Frequent)":
            scores = cross_validate(
                model, X_train, y_train, cv=cv, scoring=scoring, error_score="raise"
            )
            row = {
                "Model": name,
                "CV Accuracy": scores["test_accuracy"].mean(),
                "CV Balanced Accuracy": scores["test_balanced_accuracy"].mean(),
                "CV ROC-AUC": scores["test_roc_auc"].mean(),
            }
        else:
            search = GridSearchCV(
                estimator=model,
                param_grid={"logisticregression__C": c_values},
                scoring=scoring,
                cv=cv,
                refit=False,
                error_score="raise",
            )
            search.fit(X_train, y_train)
            # Break ties using ROC-AUC, then prefer stronger regularization.
            best = (
                pd.DataFrame(search.cv_results_)
                .sort_values(
                    [
                        "mean_test_balanced_accuracy",
                        "mean_test_roc_auc",
                        "param_logisticregression__C",
                    ],
                    ascending=[False, False, True],
                )
                .iloc[0]
            )
            model.set_params(**best["params"])
            row = {
                "Model": name,
                "CV Accuracy": best["mean_test_accuracy"],
                "CV Balanced Accuracy": best["mean_test_balanced_accuracy"],
                "CV ROC-AUC": best["mean_test_roc_auc"],
            }
        cv_rows.append(row)

    cv_results = pd.DataFrame(cv_rows)
    cv_results.round(3).to_csv(output_path / "model_cv_results.csv", index=False)

    # Select the best logistic model before evaluating the test set.
    dummy_name = "Dummy (Most Frequent)"
    best_name = (
        cv_results.loc[cv_results["Model"] != dummy_name]
        .sort_values(["CV Balanced Accuracy", "CV ROC-AUC"], ascending=False)
        .iloc[0]["Model"]
    )
    best_model = models[best_name]
    best_c = best_model.get_params()["logisticregression__C"]
    pd.DataFrame([{"Model": best_name, "C": best_c}]).to_csv(
        output_path / "model_selected_params.csv", index=False
    )

    # Fit the baseline and selected model on all training data.
    test_rows = []
    for name in [dummy_name, best_name]:
        model = models[name]
        model.fit(X_train, y_train)
        predictions = model.predict(X_test)
        probabilities = model.predict_proba(X_test)[:, 1]
        test_rows.append(
            {
                "Model": name,
                "Test Accuracy": accuracy_score(y_test, predictions),
                "Test Balanced Accuracy": balanced_accuracy_score(y_test, predictions),
                "Test ROC-AUC": roc_auc_score(y_test, probabilities),
            }
        )

    pd.DataFrame(test_rows).round(3).to_csv(
        output_path / "model_test_summary.csv", index=False
    )

    # Save test-set confusion counts using the agreed negative/positive order.
    tn, fp, fn, tp = confusion_matrix(
        y_test, best_model.predict(X_test), labels=[0, 1]
    ).ravel()
    pd.DataFrame([{"tn": tn, "fp": fp, "fn": fn, "tp": tp}]).to_csv(
        output_path / "model_confusion_matrix.csv", index=False
    )

    # Save the fitted model, including preprocessing.
    with (output_path / "model_fitted.pkl").open("wb") as file:
        pickle.dump(best_model, file)

    # Save the ROC curve and confusion matrix from the existing report.
    fig, axes = plt.subplots(1, 2, figsize=(8, 4), constrained_layout=True)
    RocCurveDisplay.from_estimator(
        best_model, X_test, y_test, name="Selected logistic model", ax=axes[0]
    )
    axes[0].plot([0, 1], [0, 1], "--", color="#64748b", label="Random (AUC = 0.50)")
    axes[0].set_title("ROC Curve (Test Set)")
    axes[0].legend(fontsize=8)

    ConfusionMatrixDisplay.from_estimator(
        best_model,
        X_test,
        y_test,
        display_labels=["Not Unanimous", "Unanimous"],
        cmap="Blues",
        colorbar=False,
        ax=axes[1],
    )
    axes[1].set_title("Confusion Matrix (Test Set)")
    fig.savefig(output_path / "model_diagnostics.png", dpi=150, bbox_inches="tight")
    plt.close(fig)

    # Save the five largest and five smallest coefficients.
    encoder = best_model.named_steps["columntransformer"].named_transformers_[
        "onehotencoder"
    ]
    names = [
        name.replace("meeting_type_", "Meeting Type: ").replace("year_", "Year: ")
        for name in encoder.get_feature_names_out(features)
    ]
    coefficients = best_model.named_steps["logisticregression"].coef_[0]
    coef_summary = pd.DataFrame(
        {"Feature": names, "Coefficient": coefficients}
    ).sort_values("Coefficient", ascending=False)
    top_coefs = pd.concat(
        [coef_summary.head(5), coef_summary.tail(5)]
    ).drop_duplicates()
    top_coefs.round(3).to_csv(output_path / "model_top_coefs.csv", index=False)

    click.echo(f"Selected model: {best_name} (C={best_c:g})")
    click.echo(f"Saved model and evaluation results to {output_path}")


if __name__ == "__main__":
    main()
