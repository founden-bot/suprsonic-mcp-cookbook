"""Cloud-safe YouTube/TikTok transcript loading & web search with langchain-suprsonic."""

import os
from langchain_suprsonic import YoutubeLoader, VideoTranscriptLoader

def main() -> None:
    if not os.environ.get("SUPRSONIC_API_KEY"):
        raise SystemExit("Set SUPRSONIC_API_KEY (25 free credits at https://suprsonic.ai/get-api-key)")
    docs = YoutubeLoader.from_youtube_url(
        "https://www.youtube.com/watch?v=arj7oStGLkU",
        language=("en",),
        add_video_info=True,
    ).load()
    print(f"Loaded {len(docs)} LangChain Document(s); chars={len(docs[0].page_content) if docs else 0}")

if __name__ == "__main__":
    main()
