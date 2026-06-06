# LinkedIn Showcase Guide

The showcase pipeline generates a LinkedIn article draft and a short voiceover video from your capstone submission. You run it locally with your own API keys — the instructor's infrastructure is not involved.

This is Option G from the course incentive structure: rather than receiving a generated artifact, you *operate* the pipeline. That's a stronger claim than "I completed an AI course" — you can say you ran the AI content generation pipeline that produced the output.

---

## What the pipeline produces

- `linkedin-article-draft.md` — a 750–900 word first-person LinkedIn article about your architectural decisions, ready to edit and post
- `voiceover-script.txt` — a 60–75 second script written to be spoken aloud
- `voiceover.mp3` — synthesised audio of the voiceover script (requires ElevenLabs API key)
- `timing.json` — frame timing for the StudentShowcase Remotion composition (available post-launch)

---

## Cost

| Service | What it's used for | Cost |
|---|---|---|
| Claude API (Haiku) | Article + script generation | ~$0.01–0.03 per run |
| ElevenLabs | Audio synthesis | Free tier (standard voice) or ~$11/month Creator (clone your own voice) |
| Remotion | Video rendering | Free (individual licence, local render) |

Claude API cost is negligible. ElevenLabs free tier uses a standard voice. If you want the video to sound like you, subscribe to Creator for one month (~$11), clone your voice, and use your voice ID.

---

## Setup

### 1. Install dependencies

```bash
pip install anthropic requests
```

### 2. Get your API keys

**Anthropic (required):**
1. Go to [console.anthropic.com](https://console.anthropic.com)
2. Create an account if you don't have one
3. Go to API Keys → Create Key
4. Copy the key

**ElevenLabs (optional — for audio):**
1. Go to [elevenlabs.io](https://elevenlabs.io)
2. Create a free account
3. Go to Profile → API Key → Copy

### 3. Set environment variables

**macOS / Linux:**
```bash
export ANTHROPIC_API_KEY=your-key-here
export ELEVENLABS_API_KEY=your-key-here          # optional
export ELEVENLABS_VOICE_ID=your-voice-id-here    # optional; defaults to standard voice
```

**Windows (PowerShell):**
```powershell
$env:ANTHROPIC_API_KEY = "your-key-here"
$env:ELEVENLABS_API_KEY = "your-key-here"        # optional
$env:ELEVENLABS_VOICE_ID = "your-voice-id-here"  # optional
```

### 4. Add a proposal.md to your submission (recommended)

The pipeline generates richer output when it can read your proposal. If you submitted as PDF, copy the text into `submissions/<your-username>/proposal.md` before running. The script reads the first 8,000 characters — the executive summary and architecture sections are the most useful.

---

## Running the pipeline

From the repo root:

```bash
python generate_showcase.py submissions/<your-github-username>/
```

The script will:
1. Load your `metadata.json` and `proposal.md`
2. Call Claude to generate the article and voiceover script
3. Call ElevenLabs to synthesise audio (if API key is set)
4. Write `timing.json` for the Remotion composition
5. Print a summary of next steps

All output files are written to your submission directory.

---

## Editing the outputs

The article and voiceover script are first drafts. Edit them before posting.

**Common edits for the article:**
- Replace any architectural claims that don't reflect your actual decisions
- Add specific numbers from your scenario (latency targets, cost figures, scale numbers)
- Adjust the tone to match how you write on LinkedIn

**Common edits for the voiceover script:**
- Read it aloud before recording — rewrite any sentence that's hard to say
- Adjust pace markers if you speak faster or slower than 150 wpm
- After editing, re-run the script with ElevenLabs to regenerate the audio

---

## Cloning your voice (optional)

If you want the video to sound like you rather than a standard ElevenLabs voice:

1. Subscribe to ElevenLabs Creator plan (~$11/month — cancel after one month)
2. Go to Voices → Add Voice → Instant Voice Clone
3. Upload 1–5 minutes of clean audio of your own voice
4. Copy the Voice ID from the voice settings
5. Set `ELEVENLABS_VOICE_ID=your-cloned-voice-id` and re-run

---

## Rendering the video

The `StudentShowcase` Remotion composition will be available in this repo post-launch. When it is:

```bash
npm install
npx remotion render StudentShowcase showcase.mp4 --props submissions/<your-username>/timing.json
```

Until then, you can post the LinkedIn article and audio separately — the article is the higher-impact output anyway.

---

## Posting to LinkedIn

**Article:** Post as a LinkedIn article (not a standard post). LinkedIn articles have better SEO reach and are more appropriate for 750+ word content.

Suggested format:
- Headline: something specific — "The hardest architectural decision in my AI Architect capstone: [your decision]"
- Cover image: a screenshot of your architecture diagram
- First line: the hook from the generated article (or your edited version)

**Video:** Post as a native LinkedIn video (under 10 minutes, MP4). Tag it with the presentation rather than the article — they can be separate posts or linked.

---

## Troubleshooting

**`ANTHROPIC_API_KEY not set`** — set the environment variable before running.

**`anthropic not installed`** — run `pip install anthropic`.

**`Claude returned invalid JSON`** — re-run; this is rare but Claude occasionally returns malformed JSON on the first attempt.

**ElevenLabs 401 error** — check that the API key is correct and the account is active.

**ElevenLabs 422 error** — the voice ID is invalid; use the default or check your voice ID in the ElevenLabs dashboard.
