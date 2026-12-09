# Publishing a draft after Talon says yes

The LinkedIn routine never publishes. This page is for the session where Talon approves one specific draft, by a yes to that exact caption and carousel. Without that yes, do nothing here.

Publish only the exact caption and PDF Talon approved, to Talon's personal profile, through Upload-Post.

## 0. Get the approved files

A draft made in a session with the shared folder sits in `/mnt/project-files/linkedin/post-N/`. Use its `caption.txt` and the one PDF in `carousel/`.

A draft from a scheduled run lives on its private preview page, whose link is in the routine's message and in `state/linkedin/drafts.json` under the draft's date. Read the page's files with the artifact `read_file` tool, passing `paths` `["draft/draft.json", "draft/caption.txt", "draft/first_comment.txt", "draft/carousel.pdf"]` so they come back as files, copy them into one folder under those names, and run

```
python3 linkedin/scripts/preview.py verify --dir <that folder>
```

If the page has no `draft/` files, read `index.html` the same way and run `python3 linkedin/scripts/preview.py unpack --html <index.html> --out <folder>` first. Go on only when verify prints VERIFIED, which proves the caption and PDF are the ones on the page Talon approved.

## 1. Publish

1. Stage the PDF with `create_media_upload` (media type document, content type application/pdf, the file's byte size), PUT the file's bytes to the returned `upload_url` with that content type, then call `complete_media_upload` for the `media_url`.
2. Call `upload_document` with user `default`, the `media_url`, the caption from `caption.txt` unchanged as the description, a plain title, `targetLinkedinPageId` set to `personal` and `linkedinVisibility` PUBLIC. Preview it first, then repeat with `confirmed` true. Both Upload-Post profiles have a company Page pinned, so `personal` is required or the post lands on a brand Page.
3. Confirm with `get_status` that LinkedIn reports success and a post URL.
4. Post `first_comment.txt` unchanged as the first comment with `create_comment`, platform linkedin, user `default`, `linkedinPageId` `personal` and the post's urn as `postId`, then read the comments back with `get_post_comments` to confirm it is there. Talon's yes to the draft covers this comment, because it was on the page Talon approved.

## 2. Record it

For a shared-folder draft, write `posted.json` in the draft folder with `date`, `post_url` and `request_id`, set `status` in `draft.json` to `posted`, and run `python3 linkedin/scripts/draft.py sync`.

For a recorded draft, run

```
python3 linkedin/scripts/draft.py mark --date <YYYY-MM-DD> --status posted --post-url <url> --request-id <id> --caption-file <caption.txt>
```

Either way commit `state/linkedin/` to main, since the post and its caption are public now.

If Talon turns a draft down, set `status` in its `draft.json` to `declined` with Talon's reason in a `note`, or run `draft.py mark --date <YYYY-MM-DD> --status declined --note "<reason>"` for a recorded draft, and commit `state/linkedin/`.
