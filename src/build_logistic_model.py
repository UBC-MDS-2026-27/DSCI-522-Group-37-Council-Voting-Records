"""Construct a reusable classification pipeline for categorical predictors."""

from sklearn.compose import make_column_transformer
from sklearn.linear_model import LogisticRegression
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import OneHotEncoder


def build_logistic_model(features, class_weight=None, seed=123):
    """Return an unfitted one-hot encoded logistic regression pipeline.

    Parameters
    ----------
    features : list of str or tuple of str
        Unique, non-empty predictor column names. Each predictor is treated
        as categorical, including calendar year when supplied.
    class_weight : None or str, optional
        Use None for unweighted fitting or "balanced" for inverse-frequency
        class weights.
    seed : int, optional
        Non-negative random seed for logistic regression.

    Returns
    -------
    sklearn.pipeline.Pipeline
        Unfitted pipeline that learns encoding and model parameters during
        fitting and ignores previously unseen categories during prediction.

    Raises
    ------
    ValueError
        If features, class_weight, or seed do not satisfy the stated contract.
    """
    if (
        not isinstance(features, (list, tuple))
        or not features
        or any(not isinstance(name, str) or not name.strip() for name in features)
        or len(set(features)) != len(features)
    ):
        raise ValueError("features must contain unique, non-empty column names")
    if class_weight is not None and class_weight != "balanced":
        raise ValueError('class_weight must be None or "balanced"')
    if not isinstance(seed, int) or isinstance(seed, bool) or seed < 0:
        raise ValueError("seed must be a non-negative integer")

    preprocessor = make_column_transformer(
        (OneHotEncoder(handle_unknown="ignore"), list(features))
    )
    return make_pipeline(
        preprocessor,
        LogisticRegression(max_iter=1000, class_weight=class_weight, random_state=seed),
    )
