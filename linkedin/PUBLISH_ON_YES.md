# Publishing a draft after Talon says yes

The LinkedIn routine never publishes. This page is for the session where Talon approves one specific draft, by a yes to that exact caption and carousel. Without that yes, do nothing here.

Publish only the exact caption and PDF Talon approved, to Talon's personal profile, through Upload-Post.

1. Stage the PDF with `create_media_upload` (media type document, content type application/pdf, the file's byte size), PUT the file's bytes to the returned `upload_url` with that content type, then call `complete_media_upload` for the `media_url`.
2. Call `upload_document` with user `default`, the `media_url`, the caption from `caption.txt` unchanged as the description, a plain title, `targetLinkedinPageId` set to `personal` and `linkedinVisibility` PUBLIC. Preview it first, then repeat with `confirmed` true. Both Upload-Post profiles have a company Page pinned, so `personal` is required or the post lands on a brand Page.
3. Confirm with `get_status` that LinkedIn reports success and a post URL.
4. Write `posted.json` in the draft folder with `date`, `post_url` and `request_id`, and set `status` in `draft.json` to `posted`. The next run's `sync` records it.

If Talon turns a draft down, set `status` in its `draft.json` to `declined` with Talon's reason in a `note`.
