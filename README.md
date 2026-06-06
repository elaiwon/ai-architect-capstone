# AI Architect — Capstone Repository

This is the submission repository for the AI Architect course capstone project. Submissions, peer reviews, and the worked example all live here.

---

## What the Capstone Is

The capstone is a complete AI architecture proposal for one of three realistic enterprise scenarios. It synthesises all seven modules: problem framing, system architecture, model strategy, governance, integration, evaluation, and production operations.

You produce:
- A written proposal (PDF, 8–12 pages including diagrams)
- A recorded presentation (10–15 minutes, YouTube unlisted or Loom)

Both are peer-reviewed by other course participants using the rubric in [PEER_REVIEW_GUIDE.md](PEER_REVIEW_GUIDE.md).

---

## Scenarios

Choose one. All three require application of all seven modules' frameworks.

| Scenario | Company | Domain |
|---|---|---|
| A — HealthBridge | Regional hospital network (8 hospitals, 40 clinics) | AI clinical documentation assistant |
| B — LexAI | Meridian & Partners law firm (200 attorneys) | Legal research + drafting AI |
| C — RetailMind | ShopSphere e-commerce (2M DAU) | Personalized recommendations + conversational search |

Full scenario descriptions are in the course materials (Udemy resource: *Capstone Brief*).

---

## How to Submit

### Step 1 — Fork this repository

Click **Fork** at the top right. This creates your own copy of the repo under your GitHub account.

### Step 2 — Add your files

In your fork, create the directory `submissions/<your-github-username>/` and add three files:

```
submissions/<your-github-username>/
  metadata.json          ← scenario, Udemy username
  proposal.pdf           ← your written proposal (PDF)
  presentation-link.md   ← link to your recorded presentation
```

See [`submissions/_EXAMPLE/`](submissions/_EXAMPLE/) for the expected structure and content of each file.

### Step 3 — Open a pull request

Open a PR from your fork to this repository's `main` branch. The PR description will be pre-filled from a template — complete all fields.

A GitHub Action will validate your submission structure and apply a scenario label. If anything is missing, it will post a comment explaining what to fix.

### Step 4 — Complete two peer reviews

Browse [open PRs](../../pulls) and review two other submissions using the rubric in [PEER_REVIEW_GUIDE.md](PEER_REVIEW_GUIDE.md). Leave your review as a PR review comment (structured against the rubric categories).

Complete your reviews within 14 days of opening your own PR.

### Step 5 — Receive reviews

Other participants will review your submission. Engage with their feedback in the PR comments.

---

## Worked Example

[`submissions/_EXAMPLE/`](submissions/_EXAMPLE/) contains a worked example submission for Scenario C (RetailMind). Study it before writing your own — it demonstrates the level of specificity and structure the rubric rewards.

---

## Timeline

There is no fixed deadline. The capstone is designed to be completed after finishing Module 7. Most participants take 2–4 weeks from starting to submitting.

The 14-day peer review window is a guideline, not enforced. Faster reviews benefit everyone.

---

## Peer Review Incentives

Completing two peer reviews unlocks:
- **Peer Reviewer Certificate** (PDF) — a credential distinct from the Udemy completion certificate, suitable for LinkedIn
- **Bonus instructor walkthrough video** — the instructor works through one scenario live, making architectural decisions out loud. Unlocked via a course resource link shared with confirmed reviewers.

The LinkedIn Showcase option (generating an article and video from your submission using the course's production pipeline) is documented in [`SHOWCASE_GUIDE.md`](SHOWCASE_GUIDE.md) — coming post-launch.

---

## Privacy

Submissions are public. Do not include confidential employer information, real client data, or personally identifiable information beyond your GitHub username. The scenarios are fictional — use those.
