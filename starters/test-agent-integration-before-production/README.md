# Test Your Suprsonic Integration Before Spending Credits

Verify your agent worker's HTTP flow (start, polling, `Idempotency-Key` retries, 402/422 error handling, and unauthenticated file download) locally against a loopback test server, then validate exact production payloads and spending caps against `POST https://suprsonic.ai/v1/agent/validate` for **0 credits** before running a bounded live job.

## Python (`suprsonic >= 0.3.29`)

```bash
python -m pip install --upgrade suprsonic

# 1. Local simulated MP4 download (0 credits, no account)
python -m suprsonic.testing video --output sample.mp4

# 2. Run the full test suite (done, video_private 422, insufficient_credits 402)
python test_integration.py

# 3. Validate a real request + spending cap online for free (0 credits)
uvx suprsonic login
SUPRSONIC_API_KEY="$(cat ~/.config/suprsonic/key)" python test_integration.py

# 4. Run one bounded live download only when ready
python -m suprsonic.testing video --live \
  --url "https://www.youtube.com/watch?v=jNQXAC9IVRw" \
  --max-credits 3 \
  --start-key import-001 \
  --output first.mp4
```

## Node.js / TypeScript (`suprsonic >= 0.3.19`, Node 20+)

```bash
npm install suprsonic

# 1. Local simulated MP4 download (0 credits, no account)
npx suprsonic test-video --output sample.mp4

# 2. Run the full test suite (done, video_private 422, insufficient_credits 402)
node test_integration.mjs

# 3. Validate any capability online for free (0 credits)
npx suprsonic login
npx suprsonic validate search '{"query":"best agent apis","mode":"serp"}' --max-credits 2

# 4. Run one bounded live download only when ready
npx suprsonic test-video --live \
  --url "https://www.youtube.com/watch?v=jNQXAC9IVRw" \
  --max-credits 3 \
  --start-key import-001 \
  --output first.mp4
```

## Guide & API Reference

- Full guide: https://suprsonic.ai/articles/test-ai-agent-api-integration-before-spending-credits
- API reference & OpenAPI 3.1: https://suprsonic.ai/apis
- Get 25 free credits (no card): https://suprsonic.ai/get-api-key
