/** Remotion programmatic video pipeline: parallel SRT subtitles, voiceover, and sound effects on one key. */
const SUPRSONIC_KEY = process.env.SUPRSONIC_API_KEY!;
const headers = {
  Authorization: `Bearer ${SUPRSONIC_KEY}`,
  "Content-Type": "application/json",
};

export async function prepareRemotionAssets(sourceUrl: string, narrationScript: string) {
  const [subtitles, voiceover, sfx] = await Promise.all([
    fetch("https://suprsonic.ai/v1/subtitles/generate", {
      method: "POST",
      headers,
      body: JSON.stringify({ audio_url: sourceUrl, format: "srt" }),
    }).then((r) => r.json()),
    fetch("https://suprsonic.ai/v1/speech/synthesize", {
      method: "POST",
      headers,
      body: JSON.stringify({ text: narrationScript, encoding: "mp3" }),
    }).then((r) => r.json()),
    fetch("https://suprsonic.ai/v1/sounds/generate", {
      method: "POST",
      headers,
      body: JSON.stringify({
        prompt: "Subtle studio transition whoosh",
        duration_seconds: 3,
        output_format: "mp3_44100_128",
      }),
    }).then((r) => r.json()),
  ]);

  return {
    srt: subtitles?.data?.subtitle_content ?? null,
    voiceBase64: voiceover?.data?.audio_base64 ?? null,
    sfxBase64: sfx?.data?.audio_base64 ?? null,
  };
}
