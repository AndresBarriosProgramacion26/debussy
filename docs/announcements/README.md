# Release announcements

When a final release is published (for example `v2.0.0`), the `announce` job of
[`release.yml`](../../.github/workflows/release.yml) posts it to the Discord
`#announcements` channel.

To write the message yourself, add `docs/announcements/v<version>.md` (for example
`v2.0.0.md`) **before** you push the tag. Its content is posted as is, so write it as a
Discord message: Markdown, emojis, up to 2000 characters (longer text is truncated).

Without that file, the job posts a short list of the first changes in the release notes.
Pre-releases (`dev`, `a`, `b`, `rc`) are never announced.
