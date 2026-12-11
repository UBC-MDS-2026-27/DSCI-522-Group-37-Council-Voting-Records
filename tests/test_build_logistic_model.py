"""Unit tests for the reusable logistic regression pipeline builder."""

import pandas as pd
import pytest
from sklearn.pipeline import Pipeline

from src.build_logistic_model import build_logistic_model


@pytest.fixture
def votes():
    """Return a tiny offline dataset with both outcome classes."""
    X = pd.DataFrame(
        {"meeting_type": ["A", "A", "B", "B", "B", "B"], "year": [2020] * 6}
    )
    y = [0, 0, 1, 1, 1, 1]
    return X, y


def test_unweighted_model(votes):
    """Normal: an unweighted pipeline fits and predicts the known classes."""
    X, y = votes
    model = build_logistic_model(["meeting_type", "year"], seed=123)
    assert isinstance(model, Pipeline)
    assert model.get_params()["logisticregression__class_weight"] is None
    assert model.get_params()["logisticregression__random_state"] == 123
    model.fit(X, y)
    assert model.predict(X).tolist() == y


def test_balanced_model(votes):
    """Normal: balanced class weights are used and probabilities are valid."""
    X, y = votes
    model = build_logistic_model(["meeting_type", "year"], class_weight="balanced")
    assert model.get_params()["logisticregression__class_weight"] == "balanced"
    model.fit(X, y)
    probabilities = model.predict_proba(X)
    assert probabilities.shape == (6, 2)
    assert probabilities.sum(axis=1).tolist() == pytest.approx([1.0] * 6)


def test_unseen_categories(votes):
    """Edge: previously unseen meeting types and years can be predicted."""
    X, y = votes
    model = build_logistic_model(["meeting_type", "year"]).fit(X, y)
    unseen = pd.DataFrame({"meeting_type": ["C"], "year": [2030]})
    probabilities = model.predict_proba(unseen)
    assert probabilities.shape == (1, 2)
    assert probabilities.sum() == pytest.approx(1.0)


@pytest.mark.parametrize("features", [[], ["year", "year"], [""], "year", [123]])
def test_invalid_features(features):
    """Error: invalid predictor specifications raise a clear error."""
    with pytest.raises(ValueError, match="features must contain"):
        build_logistic_model(features)


def test_invalid_class_weight():
    """Error: unsupported weighting options fail before fitting."""
    with pytest.raises(ValueError, match="class_weight must be"):
        build_logistic_model(["year"], class_weight="invalid")


def test_invalid_seed():
    """Error: negative random seeds are rejected before fitting."""
    with pytest.raises(ValueError, match="seed must be"):
        build_logistic_model(["year"], seed=-1)
