# Suprsonic `people-enrichment` CLI (`suprsonicai/people-enrichment`)

B2B people and LinkedIn profile enrichment CLI to JSON/CSV (3 cr/match, $0 on misses)

Multi-arch: **`linux/amd64` + `linux/arm64`** | Version: **`0.2.0`**

## Zero-Config 1-Click Login (25 Free Credits, No Card)

```bash
docker run --rm -it -v ~/.config/suprsonic:/home/user/.config/suprsonic suprsonicai/people-enrichment --login
```

Then run without passing `-e SUPRSONIC_API_KEY`:

```bash
docker run --rm -v ~/.config/suprsonic:/home/user/.config/suprsonic suprsonicai/people-enrichment https://linkedin.com/in/johndoe --format json
```

## Pricing (Failed Calls Cost $0)

- **Free Start (25 credits, no card):** `--login` or [suprsonic.ai/get-api-key](https://suprsonic.ai/get-api-key?utm_source=dockerhub&utm_medium=people-enrichment)
- **Recurring Pro Plan ($29/mo, 7-day / 300-cr free trial):** [Start Pro 7-day trial](https://suprsonic.ai/app/subscription?plan=pro&sent_by=docker_people-enrichment&screen_hint=signup)
- **Prepaid Credit Packs (valid for 12 months):** [$9 Starter (500 cr)](https://suprsonic.ai/get-api-key?buy_pack=starter_500&utm_source=dockerhub&utm_medium=people-enrichment) | [$29 Developer (2,500 cr)](https://suprsonic.ai/get-api-key?buy_pack=dev_29&utm_source=dockerhub&utm_medium=people-enrichment) | [$25 Volume Balance](https://suprsonic.ai/get-api-key?buy_pack=balance_25&utm_source=dockerhub&utm_medium=people-enrichment) | [$290 Pro Annual Pass (24,000 cr)](https://suprsonic.ai/get-api-key?buy_pack=annual_pro_290&utm_source=dockerhub&utm_medium=people-enrichment)
- **All 38 Suprsonic Multi-Arch Containers:** [hub.docker.com/u/suprsonicai](https://hub.docker.com/u/suprsonicai)
