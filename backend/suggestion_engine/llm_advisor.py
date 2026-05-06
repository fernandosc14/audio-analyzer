from __future__ import annotations

import os
import re
import json
import logging

from dotenv import load_dotenv
from typing import List, Tuple, Dict, Any

from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from issue_detector.detectors import Issue

_logger = logging.getLogger(__name__)

load_dotenv()

class LLMClient:
    def __init__(self, model: str | None = None, temperature: float = 0.7, max_tokens: int = 256) -> None:
        self.model = model or os.getenv("GROQ_MODEL") or os.getenv("LLM_MODEL", "groq-default")
        self.temperature = temperature
        self.max_tokens = max_tokens
        self.groq_key = os.getenv("GROQ_API_KEY")
        if not self.groq_key:
            raise RuntimeError("GROQ_API_KEY not found in environment variables.")

    def _call_groq(self, prompt: str) -> str:
        import requests
        from requests.adapters import HTTPAdapter
        from urllib3.util.retry import Retry
        import json as _json

        try:
            import litellm
            try:
                setattr(litellm, "suppress_debug_info", True)
            except Exception:
                pass
            completion = getattr(litellm, "completion", None)
        except Exception:
            completion = None

        if completion is not None:
            try:
                _logger.debug("Using litellm completion helper for model %s", self.model)
                resp = completion(model=self.model, messages=[{"role": "user", "content": prompt}],)
                if isinstance(resp, dict):
                    for k in ("generated_text", "text", "content", "output"):
                        import re

                        for para in lines[i:]:
                            return resp[k]
                    return str(resp)
                return str(resp)
            except Exception as exc:
                _logger.debug("litellm completion failed: %s", exc)

        try:
            from groq import Groq
            _logger.debug("Using Groq SDK for model %s", self.model)
            client = Groq(api_key=self.groq_key)
            chat = client.chat.completions.create(
                messages=[{"role": "user", "content": prompt}],
                model=self.model,
                max_tokens=self.max_tokens,
                temperature=self.temperature,
            )
            import re

            def _extract_text(obj):
                if isinstance(obj, dict):
                    for k in ("output_text", "text", "generated_text", "content", "output", "result"):
                        if k in obj:
                            return str(obj[k])
                    if "choices" in obj and isinstance(obj["choices"], (list, tuple)) and obj["choices"]:
                        return _extract_text(obj["choices"][0])
                if isinstance(obj, (list, tuple)) and obj:
                    return _extract_text(obj[0])
                if hasattr(obj, "choices"):
                    try:
                        choices = getattr(obj, "choices")
                        return _extract_text(choices)
                    except Exception:
                        pass
                if hasattr(obj, "message"):
                    msg = getattr(obj, "message")
                    if isinstance(msg, dict) and "content" in msg:
                        return str(msg["content"])
                    if hasattr(msg, "content"):
                        return str(getattr(msg, "content"))
                for attr in ("content", "text", "output", "result"):
                    if hasattr(obj, attr):
                        val = getattr(obj, attr)
                        if val is not None:
                            return str(val)
                s = str(obj)
                m = re.search(r"content=\'(.+?)\'", s, re.DOTALL)
                if not m:
                    m = re.search(r'content=\"(.+?)\"', s, re.DOTALL)
                if m:
                    return m.group(1)
                return s

            extracted = _extract_text(chat)
            return extracted
        except Exception as exc:
            _logger.debug("Groq SDK call failed: %s", exc)
        try:
            url = "https://api.groq.ai/v1/chat/completions"
            headers = {"Authorization": f"Bearer {self.groq_key}", "Content-Type": "application/json"}
            payload = {"model": self.model, "messages": [{"role": "user", "content": prompt}], "max_tokens": self.max_tokens, "temperature": self.temperature}
            session = requests.Session()
            retries = Retry(total=3, backoff_factor=0.5, status_forcelist=[429, 502, 503, 504])
            session.mount("https://", HTTPAdapter(max_retries=retries))
            resp = session.post(url, headers=headers, json=payload, timeout=10)
            resp.raise_for_status()
            data = resp.json()
            if isinstance(data, dict):
                if "choices" in data and isinstance(data["choices"], list) and data["choices"]:
                    first = data["choices"][0]
                    if isinstance(first, dict):
                        if "message" in first and isinstance(first["message"], dict) and "content" in first["message"]:
                            return str(first["message"]["content"])
                        for k in ("text", "content", "output", "result"):
                            if k in first:
                                return str(first[k])
                for key in ("output", "generated_text", "text", "result"):
                    if key in data:
                        return str(data[key])
            return str(data)
        except Exception as exc:
            _logger.debug("Groq HTTP fallback failed: %s", exc)
            raise
    def complete(self, prompt: str) -> str:
        return self._call_groq(prompt)

class LLMAdvisor:
    def __init__(self, client: LLMClient | None = None):
        self.client = client or LLMClient()
    
    @staticmethod
    def _format_issue(issue: Issue) -> str:
        return f"- {issue.title} ({issue.severity}): {issue.message}"
    
    @staticmethod
    def _format_value(v):
        try:
            import numpy as np
        except Exception:
            np = None

        if np is not None:
            if isinstance(v, (float, int, np.floating, np.integer)) and not isinstance(v, bool):
                return f"{v:.2f}"
            elif isinstance(v, np.ndarray):
                if v.size == 1:
                    return f"{float(v.flatten()[0]):.2f}"
                else:
                    return f"[{', '.join(f'{float(x):.2f}' for x in v.flatten())}]"
        if isinstance(v, (float, int)) and not isinstance(v, bool):
            return f"{v:.2f}"
        if isinstance(v, (list, tuple)):
            try:
                return f"[{', '.join(f'{float(x):.2f}' for x in v)}]"
            except Exception:
                return str(v)
        return str(v)

    @staticmethod
    def _build_prompt(
        issues: List[Issue], analysis: Dict[str, float], genre_cfg: Dict[str, Tuple[float, float]]
    ) -> str:
        issue_section = "\n".join(LLMAdvisor._format_issue(i) for i in issues) or "(none)"
        analysis_section = ", ".join(f"{k}: {LLMAdvisor._format_value(v)}" for k, v in analysis.items())
        genre_section = ", ".join(
            f"{k}: [{rng[0]:.2f}, {rng[1]:.2f}]" for k, rng in genre_cfg.items()
        )
        return (
            "You are a professional audio-engineering assistant. Based on the "
            "following analysis of a music track, provide concise improvement "
            "suggestions (0-5 items). Keep advice genre-specific and "
            "actionable.\n\n"
            f"Detected issues:{issue_section}\n\n"
            f"Audio features: {analysis_section}\n"
            f"Genre expectations: {genre_section}\n\n"
            "Output requirements:\n"
            "Return a JSON array and only a JSON array. The array must contain zero or more objects; each object must have the keys `title` (short, under 8 words) and `text` (the suggestion body).\n"
            "If no suggestions are necessary, return an empty array: []\n"
            "Do not include any extra prose, bullet markers, or markdown. Example output:\n"
            "[{\"title\": \"Lower Gain\", \"text\": \"Reduce master gain by 2-3 dB.\"}]"
        )

    def generate(
        self,
        issues: List[Issue],
        analysis: Dict[str, float],
        genre_cfg: Dict[str, Tuple[float, float]],
    ) -> List[str]:
        prompt = self._build_prompt(issues, analysis, genre_cfg)
        _logger.debug("LLM prompt constructed: %s", prompt)
        try:
            raw = self.client.complete(prompt)
            _logger.debug("LLM raw response: %s", raw)
            return self._parse_response(raw)
        except Exception as exc:
            _logger.warning("LLM request failed (%s); using fallback suggestions", exc)
            return self._fallback_suggestions(issues)

    @staticmethod
    def _parse_response(response: str) -> List[str]:
        try:
            m = re.search(r"```(?:json)?\s*(\[.*?\])\s*```", response, re.DOTALL | re.IGNORECASE)
            json_text = None
            if m:
                json_text = m.group(1)
            else:
                start = response.find("[")
                if start != -1:
                    depth = 0
                    for i in range(start, len(response)):
                        if response[i] == "[":
                            depth += 1
                        elif response[i] == "]":
                            depth -= 1
                            if depth == 0:
                                json_text = response[start : i + 1]
                                break
            if json_text:
                try:
                    parsed = json.loads(json_text)
                    if isinstance(parsed, list):
                        out: List[Dict[str, str]] = []
                        for item in parsed:
                            if isinstance(item, dict):
                                title = str(item.get("title", "") or "").strip()
                                text = str(item.get("text", "") or "").strip()
                                if not title and text:
                                    title = text.split(".", 1)[0][:80].strip()
                                out.append({"title": title, "text": text})
                        return out
                except Exception:
                    pass

        except Exception:
            pass

        suggestions: List[str] = []
        raw_lines = response.splitlines()
        paragraphs: List[str] = []
        cur: List[str] = []
        for l in raw_lines:
            if l.strip():
                cur.append(l.strip())
            else:
                if cur:
                    paragraphs.append(" ".join(cur))
                    cur = []
        if cur:
            paragraphs.append(" ".join(cur))

        lines = paragraphs
        intro_patterns = (
            "based on",
            "here are",
            "improvement suggestions",
            "suggestions for",
            "based on the analysis",
        )
        i = 0
        while i < len(lines):
            l = lines[i].strip()
            if not l:
                i += 1
                continue
            low = l.lower()
            if any(p in low for p in intro_patterns) or (low.endswith(":") and "suggest" in low):
                i += 1
                while i < len(lines) and not lines[i].strip():
                    i += 1
                continue
            break

        for para in lines[i:]:
            p = para.strip()
            if not p:
                continue

            if "*" in p or "•" in p or re.search(r"^\s*[-\d]+[\.)]", p):
                parts = re.split(r"\s*[\*•]\s*", p)
            else:
                parts = [p]

            for part in parts:
                q = part.strip()
                if not q:
                    continue
                if q.startswith(('- ', '* ', '• ')):
                    q = q[2:].strip()
                mnum = re.match(r"^\s*(\d+)[\.)]\s*(.*)$", q)
                if mnum:
                    q = mnum.group(2).strip()

                low = q.lower()
                if "provider list" in low or low.startswith("provider list:"):
                    continue

                title = None
                body = None
                if " - " in q:
                    left, right = q.split(" - ", 1)
                    if 0 < len(left) <= 80:
                        title = left.strip()
                        body = right.strip()
                if title is None and ":" in q:
                    left, right = q.split(":", 1)
                    if 0 < len(left) <= 80:
                        title = left.strip()
                        body = right.strip()
                if title is None:
                    if "." in q:
                        first, rest = q.split(".", 1)
                        title = first.strip()
                        body = rest.strip()
                    else:
                        title = (q[:60].strip() + ("…" if len(q) > 60 else ""))
                        body = q

                suggestions.append({"title": title, "text": body})
        return suggestions

    @staticmethod
    def _fallback_suggestions(issues: List[Issue]) -> List[str]:
        if not issues:
            return []

        severities = {i.severity for i in issues}
        if severities.issubset({"low", "info"}):
            return []

        base: List[str] = []
        if "critical" in severities or any(i.code == "clipping" for i in issues):
            base.append("Apply a true-peak limiter and ensure the final RMS level stays below -1 dBTP.")
        if "high" in severities or any(i.code == "loudness" for i in issues):
            base.append("Lower overall mix gain and re-balance the most aggressive elements.")
        if "medium" in severities or any(i.code == "dynamic_range" for i in issues):
            base.append("Introduce gentle multiband compression to tighten the low-mid region while preserving transients.")

        return base
