# Kukdeshwar Blog poster

Queued reels are previewed in Telegram. Nothing posts to @kukdeshwar_blog until the owner taps Approve.
This repository is public: never commit tokens. They live in Settings > Secrets and variables > Actions:

`IG_ACCESS_TOKEN`, `IG_USER_ID`, `TELEGRAM_BOT_TOKEN`, `TELEGRAM_CHAT_ID`

Queue a reel (time in IST):

    python add_job.py "Title" --video reel.mp4 --caption-file caption.txt --at "2026-11-29 18:00"

YouTube (optional): add secrets `YT_CLIENT_ID`, `YT_CLIENT_SECRET`, `YT_REFRESH_TOKEN`, then queue with
`--youtube-title "Title"` (public unless you add `--youtube-privacy private`). It uploads after Instagram succeeds.

Everything in `jobs/` and `media/` is publicly visible as soon as it is pushed.
