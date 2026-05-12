from audio_analyzer.services.scoring import score_features
from audio_analyzer.adapters.genre_configs import load_config, normalize_genre


def test_scoring_uses_genre_loudness_range():
    pop_analysis = {
        "integrated_lufs": -7.0,
        "dynamic_range_db": 8.0,
        "spectral_centroid": 2200.0,
        "tempo": 110.0,
    }

    score, breakdown = score_features(pop_analysis, "pop", issues=[])

    assert score == 100
    assert breakdown["loudness_penalty"] == 0


def test_scoring_penalizes_detected_issues():
    analysis = {
        "integrated_lufs": -7.0,
        "dynamic_range_db": 8.0,
        "spectral_centroid": 2200.0,
        "tempo": 110.0,
    }

    score, breakdown = score_features(
        analysis,
        "pop",
        issues=[{"type": "clipping"}, {"type": "weak_highs"}],
    )

    assert score == 69
    assert breakdown["issue_penalty"] == 31


def test_genre_aliases_map_to_supported_configs():
    assert normalize_genre("eletronica") == "electronic"
    assert normalize_genre("classica") == "classical"
    assert normalize_genre("hip-hop") == "hiphop"
    assert normalize_genre("outro") == "default"

    assert load_config("eletronica") == load_config("electronic")
    assert load_config("classica") == load_config("classical")
