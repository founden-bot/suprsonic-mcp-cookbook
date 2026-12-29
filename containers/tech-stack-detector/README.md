# Suprsonic `tech-stack-detector` CLI (`suprsonicai/tech-stack-detector`)

Website tech stack, WHOIS, DNS & security headers detector CLI ($2/1k volume, replaces Wappalyzer/BuiltWith)

Multi-arch: **`linux/amd64` + `linux/arm64`** | Version: **`0.2.0`**

## Zero-Config 1-Click Login (25 Free Credits, No Card)

```bash
docker run --rm -it -v ~/.config/suprsonic:/root/.config/suprsonic suprsonicai/tech-stack-detector --login
```

Then run without passing `-e SUPRSONIC_API_KEY`:

```bash
docker run --rm -v ~/.config/suprsonic:/root/.config/suprsonic suprsonicai/tech-stack-detector stripe.com --mode tech-stack
```

## Pricing (Failed Calls Cost $0)

- **Free Start (25 credits, no card):** `--login` or [suprsonic.ai/get-api-key](https://suprsonic.ai/get-api-key?utm_source=dockerhub&utm_medium=tech-stack-detector)
- **Recurring Pro Plan ($29/mo, 7-day / 300-cr free trial):** [Start Pro 7-day trial](https://suprsonic.ai/app/subscription?plan=pro&sent_by=docker_tech-stack-detector&screen_hint=signup)
- **Prepaid Credit Packs (valid for 12 months):** [$9 Starter (500 cr)](https://suprsonic.ai/get-api-key?buy_pack=starter_500&utm_source=dockerhub&utm_medium=tech-stack-detector) | [$29 Developer (2,500 cr)](https://suprsonic.ai/get-api-key?buy_pack=dev_29&utm_source=dockerhub&utm_medium=tech-stack-detector) | [$25 Volume Balance](https://suprsonic.ai/get-api-key?buy_pack=balance_25&utm_source=dockerhub&utm_medium=tech-stack-detector) | [$290 Pro Annual Pass (24,000 cr)](https://suprsonic.ai/get-api-key?buy_pack=annual_pro_290&utm_source=dockerhub&utm_medium=tech-stack-detector)
- **All 32 Suprsonic Multi-Arch Containers:** [hub.docker.com/u/suprsonicai](https://hub.docker.com/u/suprsonicai)
