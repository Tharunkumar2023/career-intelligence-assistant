from ..services.recommendations import recommend_learning_order


def test_recommend_learning_order():
    missing = ["Kubernetes", "Docker", "AWS"]
    recs = recommend_learning_order(missing)
    assert recs[0]["skill"].lower() == "docker"
    assert any("aws" in r["skill"].lower() for r in recs)
