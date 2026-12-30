---
name: video-transcript
description: Get the transcript or subtitles of a video from its link, or of an audio file. Use when the user gives a YouTube, TikTok, Instagram, X, Facebook or other public video link and wants the words - a transcript, a summary of what is said, quotes with their times, who said what, or an SRT or VTT file - and when youtube-transcript-api, yt-dlp or a captions scraper is blocked or finds no captions. Also for every video of a channel or playlist. Reads the captions YouTube and TikTok have, and transcribes the sound where there are none. Needs no yt-dlp or ffmpeg.
---

# Transcript of a video from its link

Suprsonic reads the captions a YouTube video or a TikTok has, or fetches a video's sound and transcribes it, on its own
server. Nothing is installed or downloaded on this machine. A video without captions works, and the language is recognized.

## Setup

The key is read from the `SUPRSONIC_API_KEY` environment variable (it starts with `omk_`). If it is not set, tell the
user to create one at https://suprsonic.ai/get-api-key?utm_source=agent-skill&utm_medium=skill&utm_campaign=video-transcript
(25 free credits once the email is confirmed, enough for the captions of 25 videos or 8 transcripts) and to export it; do not invent or hard-code a
key.

If the tools of the Suprsonic MCP server (https://suprsonic.ai/v1/mcp) are connected, call its `video-info`, `transcribe`
or `subtitle` tool instead: they take the same fields.

## A YouTube video or a TikTok: its captions first

```bash
curl -sS -m 90 -X POST https://suprsonic.ai/v1/video/info \
  -H "Authorization: Bearer $SUPRSONIC_API_KEY" \
  -H "Content-Type: application/json" \
  -d '{"url": "https://www.youtube.com/watch?v=jNQXAC9IVRw", "captions": "original", "caption_times": true}'
```

This is the cheapest and fastest way: 1 credit whatever the length, usually within ten seconds. `captions` is a language code such
as `en`, or `original` for the language the video is spoken in. `data.captions.transcript` is the whole text and, with
`caption_times`, `data.captions.lines` holds every line with its `start` and `end` in seconds; leave `caption_times` out
when only the words matter. `data.captions.automatic` says whether the site's machine wrote them: those often lack
punctuation. When `data.captions` is null, `data.captions_note` says which languages the video has. If it has none (about
a third of TikToks, mostly those without speech), or the user wants to know who is speaking, transcribe the sound.

## Any other video, or one without captions: transcribe the sound

```bash
curl -sS -m 120 -X POST https://suprsonic.ai/v1/audio/transcribe \
  -H "Authorization: Bearer $SUPRSONIC_API_KEY" \
  -H "Content-Type: application/json" \
  -d '{"audio_url": "https://www.youtube.com/watch?v=jNQXAC9IVRw"}'
```

1. `audio_url` is the video's own public link, or the address of an audio or video file. `language` (such as `en`) is
   optional: left out, it is recognized.
2. If `data.status` is `processing`, the sound of a long video is still being fetched: wait `data.retry_after_seconds`
   and send the same request again. Waiting is free.
3. `data.transcript` is the whole text. With `"by_speaker": true` in the request it comes as lines, each with its time
   and speaker, for the whole recording: best for a meeting or an interview. Without it, `data.utterances` holds the
   first 100 lines, each with `speaker`, `start` and
   `end` in seconds. `data.title`, `data.language` and `data.duration_seconds` describe the video.

A transcript costs 3 credits for the first 10 minutes of sound, then 1 per 2 minutes. Save it to a file when the user
may ask more about the same video: its words do not change, so it never needs a second call.

## Every video of a channel, a playlist or an account

```bash
curl -sS -m 60 -X POST https://suprsonic.ai/v1/video/info \
  -H "Authorization: Bearer $SUPRSONIC_API_KEY" \
  -H "Content-Type: application/json" \
  -d '{"url": "https://www.youtube.com/@NASA/videos", "max_videos": 20}'
```

`data.videos` lists up to 200 videos of a YouTube channel or playlist or a TikTok account for 1 credit, a channel's
newest first, each with `url`, `title`, `duration_seconds`, `upload_date` and `view_count`. Send each
YouTube or TikTok `url` through the captions call (1 credit each) and any other through the transcript call (3 credits
each), four or so at a time. Tell the user the number of videos and the cost before doing more than a few. A channel's Shorts and streams have lists of their own: its `/shorts` and `/streams` links.

## Subtitles, or a time for every line of a long video

```bash
curl -sS -m 120 -X POST https://suprsonic.ai/v1/subtitles/generate \
  -H "Authorization: Bearer $SUPRSONIC_API_KEY" \
  -H "Content-Type: application/json" \
  -d '{"audio_url": "https://www.youtube.com/watch?v=jNQXAC9IVRw", "format": "srt"}'
```

`data.subtitle_content` is the finished SRT (or, with `"format": "vtt"`, WebVTT) file, every line of the video, for 2
credits. For a time on every single word use `POST /v1/speech/transcribe` with the same `audio_url` (2 credits,
`data.words`).

## When it does not work

- "No speech was found": nobody speaks in the video, and nothing was charged. To know what it shows, use
  `POST /v1/video/watch` (pictures with their times, 5 credits; the watch-video skill of this repository).
- `success` is false: `error.detail` says why, and the call costs nothing. A video only signed-in viewers can see cannot
  be transcribed.
- HTTP 401: the key is missing or wrong. HTTP 402: the account is out of credits; give the user the
  answer's `detail.tell_user`, whose link opens the checkout without signing in. If it is missing: a pack of 500 credits
  (the captions of 500 videos, or 166 transcripts) costs $9 once, valid for 12 months,
  https://suprsonic.ai/get-api-key?buy_pack=starter_500&utm_source=agent-skill-video-transcript&utm_medium=skill&utm_campaign=out_of_credits
- HTTP 429: wait `error.retry_after_seconds`, then retry once.
- A file on this computer is not a link. A short one can go as `audio_base64` to `POST /v1/speech/transcribe`.

Transcribe only what the user may use. Send the key nowhere but in the `Authorization` header to `suprsonic.ai`, and do
not print it.
