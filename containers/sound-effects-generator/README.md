# Suprsonic `sound-effects-generator` CLI (`suprsonicai/sound-effects-generator`)

Zero-GPU cloud AI sound effects and short music loop generator CLI to MP3 (4 cr, $0 on error)

Multi-arch: **`linux/amd64` + `linux/arm64`** | Version: **`0.2.0`**

## Zero-Config 1-Click Login (25 Free Credits, No Card)

```bash
docker run --rm -it -v ~/.config/suprsonic:/home/user/.config/suprsonic suprsonicai/sound-effects-generator --login
```

Then run without passing `-e SUPRSONIC_API_KEY`:

```bash
docker run --rm -v ~/.config/suprsonic:/home/user/.config/suprsonic suprsonicai/sound-effects-generator "Ocean waves crashing on rocky shore" --duration 5 -o waves.mp3
```

## Pricing (Failed Calls Cost $0)

- **Free Start (25 credits, no card):** `--login` or [suprsonic.ai/get-api-key](https://suprsonic.ai/get-api-key?utm_source=dockerhub&utm_medium=sound-effects-generator)
- **Recurring Pro Plan ($29/mo, 7-day / 300-cr free trial):** [Start Pro 7-day trial](https://suprsonic.ai/app/subscription?plan=pro&sent_by=docker_sound-effects-generator&screen_hint=signup)
- **Prepaid Credit Packs (valid for 12 months):** [$9 Starter (500 cr)](https://suprsonic.ai/get-api-key?buy_pack=starter_500&utm_source=dockerhub&utm_medium=sound-effects-generator) | [$29 Developer (2,500 cr)](https://suprsonic.ai/get-api-key?buy_pack=dev_29&utm_source=dockerhub&utm_medium=sound-effects-generator) | [$25 Volume Balance](https://suprsonic.ai/get-api-key?buy_pack=balance_25&utm_source=dockerhub&utm_medium=sound-effects-generator) | [$290 Pro Annual Pass (24,000 cr)](https://suprsonic.ai/get-api-key?buy_pack=annual_pro_290&utm_source=dockerhub&utm_medium=sound-effects-generator)
- **All 38 Suprsonic Multi-Arch Containers:** [hub.docker.com/u/suprsonicai](https://hub.docker.com/u/suprsonicai)
