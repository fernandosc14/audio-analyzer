import json

from audio_analyzer.config import Settings
from audio_analyzer.services import suggestions as suggestions_service
from audio_analyzer.services.suggestions import filter_suggestions_for_issues, generate_suggestions


def test_generate_suggestions_falls_back_to_rules_without_key():
    settings = Settings()
    settings.groq_api_key = None

    suggestions, source = generate_suggestions(
        analysis={},
        genre="pop",
        score=70,
        issues=[{"type": "clipping", "message": "Clipping detected"}],
        settings=settings,
    )

    assert source == "rules"
    assert suggestions
    assert suggestions[0]["title"] == "Tame clipping"
    assert "pre-limiter" in suggestions[0]["text"]


def test_generate_suggestions_uses_groq_when_available(monkeypatch):
    settings = Settings()
    settings.groq_api_key = "test-key"

    class FakeResponse:
        def raise_for_status(self):
            pass

        def json(self):
            return {
                "choices": [
                    {
                        "message": {
                            "content": json.dumps(
                                {
                                    "suggestions": [
                                            {
                                                "title": "Control vocal harshness",
                                                "text": "Use dynamic EQ around the harsh band and compare at matched loudness.",
                                                "category": "highs",
                                            }
                                    ]
                                }
                            )
                        }
                    }
                ]
            }

    monkeypatch.setattr(suggestions_service.httpx, "post", lambda *args, **kwargs: FakeResponse())

    suggestions, source = generate_suggestions(
        analysis={"integrated_lufs": -7.0},
        genre="pop",
        score=72,
        issues=[{"type": "harsh_highs"}],
        settings=settings,
    )

    assert source == "groq"
    assert suggestions == [
        {
            "title": "Control vocal harshness",
            "text": "Use dynamic EQ around the harsh band and compare at matched loudness.",
            "category": "highs",
        }
    ]


def test_ai_suggestions_are_filtered_to_detected_issue_categories():
    suggestions = [
        {
            "title": "Reduce clipping",
            "text": "Lower master gain and catch peaks with a limiter.",
            "category": "clipping",
        },
        {
            "title": "Boost high frequencies",
            "text": "Use a gentle high-shelf above 8 kHz.",
            "category": "highs",
        },
        {
            "title": "Adjust sub-bass balance",
            "text": "Reduce sub-bass below 60 Hz.",
            "category": "bass",
        },
        {
            "title": "Widen stereo image",
            "text": "Use a stereo widener.",
            "category": "stereo",
        },
    ]

    filtered = filter_suggestions_for_issues(
        suggestions,
        issues=[{"type": "clipping"}, {"type": "weak_highs"}],
    )

    assert [item["title"] for item in filtered] == [
        "Reduce clipping",
        "Boost high frequencies",
    ]
