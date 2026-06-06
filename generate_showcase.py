#!/usr/bin/env python3
"""
generate_showcase.py — AI Architect Course LinkedIn Showcase Generator

Reads your capstone submission, calls Claude to generate a LinkedIn article
draft and voiceover script, calls ElevenLabs to synthesise the audio, and
outputs timing.json for the StudentShowcase Remotion composition.

Usage:
    python generate_showcase.py submissions/<your-github-username>/

Requirements:
    pip install anthropic requests

Environment variables:
    ANTHROPIC_API_KEY   — your Anthropic API key
    ELEVENLABS_API_KEY  — your ElevenLabs API key (optional; skipped if absent)
    ELEVENLABS_VOICE_ID — ElevenLabs voice ID (optional; defaults to standard voice)

See SHOWCASE_GUIDE.md for setup instructions and cost breakdown.
"""

import argparse
import json
import os
import sys
import textwrap
from pathlib import Path


def load_submission(submission_dir: Path) -> dict:
    """Load metadata and proposal from the submission directory."""
    metadata_path = submission_dir / "metadata.json"
    if not metadata_path.exists():
        sys.exit(f"Error: {metadata_path} not found. Is this a valid submission directory?")

    metadata = json.loads(metadata_path.read_text())

    proposal_text = ""
    proposal_path = submission_dir / "proposal.md"
    if proposal_path.exists():
        proposal_text = proposal_path.read_text()
    else:
        print("Note: no proposal.md found. Generating showcase from metadata only.")
        print("For richer output, add a proposal.md to your submission directory.")

    return {
        "scenario": metadata.get("scenario", "unknown"),
        "github_username": metadata.get("github_username", ""),
        "submission_date": metadata.get("submission_date", ""),
        "proposal_text": proposal_text,
    }


SCENARIO_LABELS = {
    "healthbridge": "Scenario A — HealthBridge (Clinical Documentation AI)",
    "lexai": "Scenario B — LexAI (Legal Research & Drafting AI)",
    "retailmind": "Scenario C — RetailMind (Conversational Search & Shopping Assistant)",
}


def generate_article_and_script(submission: dict, client) -> tuple[str, str, list[str]]:
    """Call Claude to generate the LinkedIn article and voiceover script."""

    scenario_label = SCENARIO_LABELS.get(submission["scenario"], submission["scenario"])
    has_proposal = bool(submission["proposal_text"])

    proposal_section = f"""
## Proposal excerpt (first 8,000 characters)
{submission['proposal_text'][:8000]}
""" if has_proposal else "No proposal text available — generate based on the scenario context."

    prompt = f"""You are helping an AI Architect course graduate produce a LinkedIn showcase from their capstone project.

Submission context:
- Scenario: {scenario_label}
- GitHub username: {submission['github_username']}
{proposal_section}

Generate two outputs:

---
OUTPUT 1: LINKEDIN ARTICLE (750–900 words)

Write a first-person LinkedIn article the student can edit and post. The article should:
- Open with the architectural decision that was hardest to make and why (not "I completed a course")
- Walk through 3–4 key architectural decisions from the scenario, with the tradeoffs considered
- Be honest about what they would design differently in hindsight
- Close with one concrete takeaway for other engineers thinking about production AI architecture
- Sound like a practitioner reflecting on real work — not a course testimonial
- Use plain language; avoid jargon that isn't explained inline

Do NOT include: course promotional language, instructor names, generic AI hype, unsupported claims.

---
OUTPUT 2: VOICEOVER SCRIPT (120–150 words, 60–75 seconds at natural pace)

Write a voiceover script for a 60–75 second showcase video. The script should:
- Open with one sentence that states what was built and for whom
- Name 3 key architectural decisions in plain language (one sentence each)
- Close with the single most important thing learned
- Be written to be spoken aloud — short sentences, natural rhythm, no bullet points

---

Format your response as valid JSON with exactly these keys:
{{
  "article": "<full LinkedIn article text>",
  "voiceover_script": "<full voiceover script text>",
  "key_decisions": ["<decision 1>", "<decision 2>", "<decision 3>"]
}}

The key_decisions array is 3 short phrases (5–8 words each) naming the most interesting architectural decisions — used as caption cards in the video."""

    message = client.messages.create(
        model="claude-haiku-4-5-20251001",
        max_tokens=2048,
        messages=[{"role": "user", "content": prompt}],
    )

    raw = message.content[0].text.strip()

    # Strip markdown code fences if present
    if raw.startswith("```"):
        raw = raw.split("```", 2)[1]
        if raw.startswith("json"):
            raw = raw[4:]
        raw = raw.rsplit("```", 1)[0].strip()

    try:
        parsed = json.loads(raw)
    except json.JSONDecodeError as e:
        sys.exit(f"Claude returned invalid JSON: {e}\n\nRaw output:\n{raw[:500]}")

    return parsed["article"], parsed["voiceover_script"], parsed.get("key_decisions", [])


def synthesise_audio(voiceover_script: str, output_path: Path) -> bool:
    """Call ElevenLabs to synthesise the voiceover. Returns True if successful."""
    api_key = os.environ.get("ELEVENLABS_API_KEY")
    if not api_key:
        print("ELEVENLABS_API_KEY not set — skipping audio synthesis.")
        print("To generate audio, set the environment variable and re-run.")
        return False

    try:
        import requests
    except ImportError:
        print("requests not installed — skipping audio. Run: pip install requests")
        return False

    voice_id = os.environ.get("ELEVENLABS_VOICE_ID", "21m00Tcm4TlvDq8ikWAM")  # Rachel (standard)

    url = f"https://api.elevenlabs.io/v1/text-to-speech/{voice_id}"
    headers = {
        "xi-api-key": api_key,
        "Content-Type": "application/json",
    }
    payload = {
        "text": voiceover_script,
        "model_id": "eleven_monolingual_v1",
        "voice_settings": {"stability": 0.5, "similarity_boost": 0.75},
    }

    response = requests.post(url, json=payload, headers=headers)
    if response.status_code != 200:
        print(f"ElevenLabs error {response.status_code}: {response.text[:200]}")
        return False

    output_path.write_bytes(response.content)
    print(f"Audio saved: {output_path}")
    return True


def build_timing_json(
    submission: dict,
    voiceover_script: str,
    key_decisions: list[str],
    has_audio: bool,
) -> dict:
    """
    Build timing.json for the StudentShowcase Remotion composition.

    The composition expects:
      - fps: 30
      - sections: [{label, startFrame, durationFrames}, ...]
      - metadata: {scenario, github_username, key_decisions}
    """
    fps = 30

    # Estimate total duration from word count (150 wpm natural speech pace)
    word_count = len(voiceover_script.split())
    estimated_seconds = max(60, int(word_count / 150 * 60))
    total_frames = estimated_seconds * fps

    # Simple section breakdown: intro (3s), 3 decision cards (8s each), outro (5s)
    sections = [
        {"label": "intro", "startFrame": 0, "durationFrames": 3 * fps},
        {"label": "decision_1", "startFrame": 3 * fps, "durationFrames": 8 * fps},
        {"label": "decision_2", "startFrame": 11 * fps, "durationFrames": 8 * fps},
        {"label": "decision_3", "startFrame": 19 * fps, "durationFrames": 8 * fps},
        {"label": "outro", "startFrame": 27 * fps, "durationFrames": 5 * fps},
    ]

    return {
        "fps": fps,
        "totalFrames": total_frames,
        "estimatedDurationSeconds": estimated_seconds,
        "audioSync": has_audio,
        "sections": sections,
        "metadata": {
            "scenario": submission["scenario"],
            "scenarioLabel": SCENARIO_LABELS.get(submission["scenario"], submission["scenario"]),
            "githubUsername": submission["github_username"],
            "keyDecisions": key_decisions,
        },
    }


def main():
    parser = argparse.ArgumentParser(
        description="Generate LinkedIn showcase from capstone submission",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog=textwrap.dedent("""
            Examples:
              python generate_showcase.py submissions/my-username/
              ELEVENLABS_API_KEY=xxx python generate_showcase.py submissions/my-username/

            See SHOWCASE_GUIDE.md for full setup instructions.
        """),
    )
    parser.add_argument(
        "submission_dir",
        type=Path,
        help="Path to your submission directory (e.g. submissions/my-username/)",
    )
    args = parser.parse_args()

    submission_dir = args.submission_dir
    if not submission_dir.is_dir():
        sys.exit(f"Error: {submission_dir} is not a directory.")

    # Check for API key
    if not os.environ.get("ANTHROPIC_API_KEY"):
        sys.exit("Error: ANTHROPIC_API_KEY environment variable not set.")

    try:
        import anthropic
    except ImportError:
        sys.exit("Error: anthropic not installed. Run: pip install anthropic")

    client = anthropic.Anthropic()

    print(f"Loading submission from {submission_dir}...")
    submission = load_submission(submission_dir)
    print(f"Scenario: {SCENARIO_LABELS.get(submission['scenario'], submission['scenario'])}")

    print("Generating LinkedIn article and voiceover script via Claude...")
    article, voiceover_script, key_decisions = generate_article_and_script(submission, client)
    print(f"Generated article ({len(article.split())} words) and voiceover script ({len(voiceover_script.split())} words).")

    # Output directory: same as submission dir
    out = submission_dir

    article_path = out / "linkedin-article-draft.md"
    article_path.write_text(article)
    print(f"Article draft saved: {article_path}")

    script_path = out / "voiceover-script.txt"
    script_path.write_text(voiceover_script)
    print(f"Voiceover script saved: {script_path}")

    audio_path = out / "voiceover.mp3"
    has_audio = synthesise_audio(voiceover_script, audio_path)

    timing = build_timing_json(submission, voiceover_script, key_decisions, has_audio)
    timing_path = out / "timing.json"
    timing_path.write_text(json.dumps(timing, indent=2))
    print(f"timing.json saved: {timing_path}")

    print()
    print("=" * 60)
    print("Done. Next steps:")
    print()
    print("1. Review and edit linkedin-article-draft.md")
    print("2. Review voiceover-script.txt (re-run with ElevenLabs to regenerate audio after edits)")
    if not has_audio:
        print("3. Set ELEVENLABS_API_KEY and re-run to generate audio")
        print("4. When StudentShowcase.tsx is available: npx remotion render StudentShowcase showcase.mp4")
    else:
        print("3. When StudentShowcase.tsx is available: npx remotion render StudentShowcase showcase.mp4")
    print("4. Post the article and video to LinkedIn")
    print("=" * 60)


if __name__ == "__main__":
    main()
