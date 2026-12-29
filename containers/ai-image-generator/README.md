# Suprsonic `ai-image-generator` CLI (`suprsonicai/ai-image-generator`)

Zero-GPU cloud AI image generator CLI (512px to 4K, 1:1/16:9/9:16, direct file download)

Multi-arch: **`linux/amd64` + `linux/arm64`** | Version: **`0.2.0`**

## Zero-Config 1-Click Login (25 Free Credits, No Card)

```bash
docker run --rm -it -v ~/.config/suprsonic:/home/user/.config/suprsonic suprsonicai/ai-image-generator --login
```

Then run without passing `-e SUPRSONIC_API_KEY`:

```bash
docker run --rm -v ~/.config/suprsonic:/home/user/.config/suprsonic suprsonicai/ai-image-generator "Minimalist geometric rocket icon on navy background" --aspect-ratio 1:1 -o rocket.png
```

## Pricing (Failed Calls Cost $0)

- **Free Start (25 credits, no card):** `--login` or [suprsonic.ai/get-api-key](https://suprsonic.ai/get-api-key?utm_source=dockerhub&utm_medium=ai-image-generator)
- **Recurring Pro Plan ($29/mo, 7-day / 300-cr free trial):** [Start Pro 7-day trial](https://suprsonic.ai/app/subscription?plan=pro&sent_by=docker_ai-image-generator&screen_hint=signup)
- **Prepaid Credit Packs (valid for 12 months):** [$9 Starter (500 cr)](https://suprsonic.ai/get-api-key?buy_pack=starter_500&utm_source=dockerhub&utm_medium=ai-image-generator) | [$29 Developer (2,500 cr)](https://suprsonic.ai/get-api-key?buy_pack=dev_29&utm_source=dockerhub&utm_medium=ai-image-generator) | [$25 Volume Balance](https://suprsonic.ai/get-api-key?buy_pack=balance_25&utm_source=dockerhub&utm_medium=ai-image-generator) | [$290 Pro Annual Pass (24,000 cr)](https://suprsonic.ai/get-api-key?buy_pack=annual_pro_290&utm_source=dockerhub&utm_medium=ai-image-generator)
- **All 38 Suprsonic Multi-Arch Containers:** [hub.docker.com/u/suprsonicai](https://hub.docker.com/u/suprsonicai)
