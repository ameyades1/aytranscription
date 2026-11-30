# WordPress publication plan: staging first, then blogs.antaryogfoundation.in

Checked 26 Nov 2026 against the Markdown Blog Importer 3.0.0 (`wordpress-plugin/smd-importer/`), the
zips from `tools/make_post_zip.py` and the live site. **Updated 28 Nov 2026 for importer 3.3.0:**
one zip per publishing wave, imported with a single upload, text diagrams, and the PHP upload
limit check (see "Uploading a wave" and "PHP upload limit").

## What the live site has now

- WordPress 7.1.5, Astra theme, Elementor installed.
- **No Polylang and no Hindi**: no hreflang links and no `/hi/` addresses. The site is English only.
- **Yoast SEO and SureRank both active**: every page prints two canonical tags.
- 8 categories: Daan (Donation), Diet, Festivals and Observances, Ganesh Vidya, Guru Gyan,
  Idol Worship, Uncategorized, Women Empowerment.

## Does the importer need changes?

Changes made since 3.0.0:

| Version | Date | Change |
|---|---|---|
| 3.1.0 | 26 Nov 2026 | Links to posts not published yet are hidden when a page is shown (see "Publishing in waves of 5") |
| 3.2.0 | 28 Nov 2026 | **Text diagrams**: 60 talks have a small diagram, imported as native, editable blocks (Group, Columns, Column) with `ay-*` classes; the plugin prints their styles on posts that have one |
| 3.3.0 | 28 Nov 2026 | **Several talks per zip**: one zip per publishing wave, one folder per talk, imported with **one upload**; each talk uses only its own images; a failing talk does not stop the others; a too-large upload says which PHP limit stopped it |

Otherwise it was already built for this:

- Posts are created as **Pending Review**, never published.
- Links between posts are written **site-relative** (`/slug/`, `/hi/slug/`), so they are correct
  on staging and on live.
- It writes SEO fields to every active SEO plugin (Yoast and SureRank both).

Points to settle, none of them code:

| # | Point | Why it matters | Decision needed |
|---|---|---|---|
| 1 | **Hindi** | Our zips hold English and Hindi. Without Polylang, the Hindi post is still created, but there are no `/hi/` URLs, no per-language categories, and both posts sit in one mixed list. | Install and set up Polylang on staging (and later live), or import English only (`--lang en`). |
| 2 | **Categories** | Our posts use their own categories (for example "Deities & Worship"); the importer creates any that are missing, alongside the 8 live ones. | **Decided:** keep the 8 site categories and add 7 (`category_mapping.xlsx`). `make_post_zip.py` must then write the site category, not ours. |
| 3 | **Image addresses** | Images in the post body are saved with full staging addresses (`https://staging.../wp-content/uploads/...`), as WordPress always does. | Push staging to live with a tool that rewrites the domain (the host's "push to live" usually does). Copying posts by hand would break the images. |
| 4 | **Duplicate SEO plugins** | Two canonical tags on every page. | Deactivate one (Yoast or SureRank) on staging first, and on live at go-live. |
| 5 | **SureRank image titles** | SureRank renames every uploaded image's title (see the plugin README). | Turn off "auto set image title" on staging if SureRank stays. |
| 6 | **Links to posts not yet imported** | A link to a talk that is not on the site yet is kept as `/slug/`, and its Also read box gets no thumbnail. | **Import all 146 talks before publishing any**, so every link and thumbnail resolves; publishing then happens in waves. |
| 7 | **Updates after publishing** | `--update` only changes Pending or Draft posts. | Finish all fixes on staging before publishing. |

## Using the importer

**What it does with each talk** (in a wave zip from `tools/make_wave_zips.py`, or one talk's zip
from `tools/make_post_zip.py`: `en.md`, `hi.md` and the images in `assets/`):

1. Checks everything first (front matter, slugs, images, languages); if anything is wrong, nothing
   is created and the message says why.
2. Creates each language's post as **Pending Review**: title, slug, excerpt, category and tags
   (created if missing), the text as ordinary blocks, the hero as featured image, the inline image,
   Also read boxes, the YouTube video under "Watch the Discourse", and the SEO title, meta
   description, focus keyword and robots in every active SEO plugin.
3. Links the two languages through Polylang (if installed); Hindi links point to `/hi/<slug>-hi/`.
4. Hides, on the public pages, links to posts not published yet (3.1.0).

**One-time setup on each site (staging, later live):**

1. Plugins > Add New > Upload Plugin: `markdown-blog-importer-3.3.0.zip`
   (`wordpress-plugin/build_zip.sh`), and activate it. Over an older version, choose "Replace current
   with uploaded".
2. Check the PHP upload limit (next section): it must allow at least 5 MB.
3. Polylang with English and Hindi, for Hindi posts (as `~/wordpress/setup_polylang.sh` did locally).
4. One SEO plugin active (Yoast or SureRank).
5. If SureRank stays: turn off its automatic image titles (one `wp eval` line in the plugin README).
6. Language switch position: bottom of Tools > Markdown Blog Importer.

## PHP upload limit

Many hosts allow uploads of only **2 MB** (PHP's default). A wave zip is 2.6 to 3.8 MB, so with a
2 MB limit the upload fails. Importer 3.3.0 then says: *"The file is larger than this server accepts
(PHP upload_max_filesize 2M, post_max_size 8M) ..."*. Two PHP settings matter:

| Setting | What it limits | Needed |
|---|---|---|
| `upload_max_filesize` | one uploaded file | at least **8M** (5M is the minimum) |
| `post_max_size` | the whole form, file included | at least **8M**, and not smaller than `upload_max_filesize` |

**1. Check the current limits** (needs an administrator):

- **Tools > Site Health > Info > Server**: read "Upload max filesize" and "PHP post max size".
- Or **Media > Add New Media File**: the page shows "Maximum upload file size: N MB" (the smaller
  of the two).

If both are 8 MB or more, nothing needs to change.

**2. Raise them**, using the first way that the host supports. After each attempt, check again as in
step 1; the change can take a few minutes, and some hosts need PHP restarted from the control panel.

| # | Where | What to set |
|---|---|---|
| a | **Host control panel** (cPanel "MultiPHP INI Editor" or "Select PHP Version > Options"; Hostinger "PHP Configuration"; Plesk "PHP Settings") | `upload_max_filesize` 16M and `post_max_size` 16M. Easiest and safest; use this when it exists. |
| b | **`.user.ini`** in the WordPress folder (beside `wp-config.php`), via the host's File Manager or SFTP; for PHP run as FPM or CGI | two lines: `upload_max_filesize = 16M` and `post_max_size = 16M`. Takes effect within about 5 minutes. |
| c | **`.htaccess`** in the WordPress folder, only on Apache with mod_php (if the site shows an error 500 afterwards, remove the lines at once) | `php_value upload_max_filesize 16M` and `php_value post_max_size 16M` |
| d | **Ask the host's support** | "Please set upload_max_filesize and post_max_size to 16M for this site." |

Setting them in `wp-config.php` with `ini_set` does **not** work: PHP reads upload limits before
WordPress starts.

**3. Test** with the smallest zip, `wave-30.zip` (0.5 MB, one talk), then `wave-01.zip`. If the limit
cannot be raised, the zips can be built smaller (fewer talks each); ask for that.

**On staging and live both:** staging is a separate site with its own PHP settings; check and
raise the limit on each.

## Uploading a wave

**Build the zips** (already built 28 Nov 2026, in `Downloads\wave_zips\`):

```
python3 tools/make_wave_zips.py                 # all 30 waves
python3 tools/make_wave_zips.py --waves 3-5     # some waves
```

This writes `wave-01.zip` to `wave-30.zip` (146 talks, 5 per wave, 2.6 to 3.8 MB each) and, beside
each, `wave-NN.txt` listing its talk folders with their English and Hindi slugs and the talk's
YouTube video (used after publishing; see "After publishing a wave"). Inside a zip, each
talk has its own folder in publishing order (`011_gita_escape_cycle_of_rebirth/en.md`, `hi.md`,
`assets/...`). A talk that fails `tools/verify_seo_fix.py` is left out and listed; on 28 Nov none was.

**Upload one wave:**

1. **Tools > Markdown Blog Importer**.
2. In the **Markdown** field choose `wave-NN.zip`. Leave Images and "Translation of" empty (they
   apply to single-talk uploads only).
3. Leave **update** unticked for a first import. Click **Import**. A wave takes about 20 seconds.
4. The result lists every talk with its post IDs, and **Edit post / Preview** links for each of
   the 10 posts (English and Hindi). All are **Pending Review**.

**If a talk fails**, it is shown as `FAILED <folder>: <reason>` and the other talks are still
imported. Fix the cause, tick **update** and upload the same zip again: the talks already imported
are updated (only while Pending or Draft), not duplicated, and their images are reused.

**Order:** upload all 30 waves in order before publishing any (step 6 of Steps below); publishing
then happens wave by wave.

**Tested on the local WordPress (28 Nov 2026):**

| Test | Result |
|---|---|
| Wave 3 by WP-CLI | 5 talks, 10 posts, translations linked, about 13 seconds |
| Wave 4 through the **upload page** in wp-admin | Imported in about 18 seconds; Edit / Preview links for every post |
| Each talk's own images | Every hero checked byte for byte against the repo: all match |
| Same zip again, update not ticked | Every talk refused with its reason; no duplicate posts |
| Same zip again, update ticked | Same post IDs updated; no duplicate images |
| A zip with one broken talk | That talk reported FAILED with its reason; the other imported |
| Single-talk zips (the old way) | Still import as before |
| Upload larger than the PHP limit (2 MB) | Clear message naming both limits |
| Diagram in the block editor | All 60 blocks of the post valid; a diagram word edited and saved |
| All four diagram types (compare, combine, triad, steps) | Native blocks, rendered as on the GitHub pages, on desktop and mobile |

**WP-CLI** (only with SSH access; not available on our host): `wp smd import wave-NN.zip --user=<admin>`
imports the same zips.

**Good to know:**

- `--update` (or the upload page's update box) replaces a post with the same slug only while it is
  Pending or Draft; published posts are never overwritten.
- Re-importing reuses the post's images instead of duplicating them.
- `./publish_wordpress.sh` is for the local test site only: it publishes posts straight away.

## Steps

1. **Back up live** (database and uploads).
2. **Refresh staging** from live, so slugs and media match.
3. **On staging**: decide points 1, 2 and 4; set up Polylang if chosen; turn off SureRank image titles if needed.
4. **Install** importer 3.3.0 on staging, and **check the PHP upload limit** (raise it to 16 MB if
   it is below 8 MB; see "PHP upload limit").
5. **Pilot**: upload `wave-01.zip` (5 talks); check layout, the diagrams, images, video, Also read boxes, language switch,
   SEO panel, categories and links, on desktop and mobile.
6. **Import all the rest** as Pending: upload `wave-02.zip` to `wave-30.zip` in order on the upload
   page (about 30 uploads), before anything is published. Reviewers then review and edit them on staging; posts are never
   re-imported after that.
7. **Push staging to live** with the domain rewrite, with all posts still Pending; check a few posts'
   image and link addresses on live.
8. **Publish on live in waves of 5**, in the order of the "Publishing waves" sheet of
   `category_mapping.xlsx` (English and Hindi of a talk together). Links to talks of later waves
   stay hidden until those are published.
9. **After each wave and after the last**: follow "After publishing a wave" below (sitemap, Search
   Console, YouTube descriptions); check that the GitHub Pages copy stays noindex, and spot-check
   pages for one canonical tag.

## After publishing a wave

### Sitemap: nothing to edit by hand

SureRank builds the sitemap itself: every **published** post is added automatically, in both
languages (checked on the local site 29 Nov 2026: the post sitemap listed all 29 published posts,
English and Hindi). Pending, Draft and scheduled posts are not in it until they go live.

1. Open `https://blogs.antaryogfoundation.in/sitemap_index.xml` and check that the wave's 10 posts
   (English and Hindi) are listed.
2. Keep only one SEO plugin active (SureRank). A second one (Yoast) would publish a second sitemap.

### Google Search Console

**Set up once** (search.google.com/search-console): add a **Domain** property for
`antaryogfoundation.in`, verified by a DNS TXT record at the domain registrar. Then under
**Sitemaps** submit `https://blogs.antaryogfoundation.in/sitemap_index.xml`.

**After each wave:**

1. Resubmit the sitemap (optional; it makes Google look again sooner).
2. **Ask Google to crawl key pages**: paste a post's address in the **URL Inspection** bar at the
   top, then **Request indexing**. About 10 to 12 requests a day are allowed, so use them for the
   most important posts; the sitemap brings the rest. **Test live URL** shows what Google sees
   (title, canonical, whether it can be indexed).
3. For a few weeks, watch the **Pages** report for 404s, "Duplicate" and "Alternate page"
   warnings.

**Checking rankings:** **Performance > Search results**, filtered by page: the searches each post
appears for, clicks, impressions, click rate and average position (2 to 3 days behind). Compare 28
days before and after a change. A quick check: search `site:blogs.antaryogfoundation.in <topic>` in
a private window. Paid tools (Ahrefs, Semrush, SE Ranking) can track chosen keywords daily.
Bing Webmaster Tools can import the Search Console setup.

**The 37 FPJ posts are different**: they keep FPJ's canonical on purpose (decided 29 Nov 2026,
for those 37 only), so Google indexes FPJ's article and shows little or no data for the AY copy;
requesting indexing for them does little. Every other post, including all 146 talks, must have its
own address as canonical.

### YouTube: link each video to its blog

Each blog cites its talk's YouTube video (under "Watch the Discourse" / "प्रवचन देखें"). Adding
the blog's link to the video's description makes the link go both ways: the video then points
to the written version, which tells Google the two belong together (the same author, the same
teaching), and sends viewers to the blog.

When a wave is published, for each talk in `wave-NN.txt` (its last column is the video), in
**YouTube Studio > Content** open the video, then **Details**, and add these lines near the top of
the description (above "Show more"), with the slugs from the manifest:

```
Read this discourse as an article:
English: https://blogs.antaryogfoundation.in/<english-slug>/
हिंदी: https://blogs.antaryogfoundation.in/hi/<english-slug>-hi/
```

- Open both links once to check them before saving.
- Keep the rest of the description as it is.
- Add the links only once the posts are published (a link to a Pending post gives a 404).
- Optionally, pin a comment on the video with the same links.

The manifests are rewritten without rebuilding the zips by
`python3 tools/make_wave_zips.py --manifests-only`.

## Hindi URLs: /hi/<english-slug>-hi/

**Decision (26 Nov 2026): free Polylang, not Polylang Pro.** The English post is at
`/<english-slug>/` and its Hindi translation at `/hi/<english-slug>-hi/`. For example:

- English: `https://blogs.antaryogfoundation.in/balance-the-three-gunas/`
- Hindi: `https://blogs.antaryogfoundation.in/hi/balance-the-three-gunas-hi/`

**Why the `-hi` suffix:**

- **WordPress needs a unique slug for each post**, even across languages. With free Polylang, two
  posts can't share a slug; WordPress would rename the second one `<english-slug>-2`.
- Only **Polylang Pro** (paid, "Share slugs") allows the same slug in each language, which would
  give `/hi/<english-slug>/`.
- We chose free Polylang, so the Hindi slug is the English slug plus `-hi`. It stays unique, is
  predictable, and is clearly the Hindi version of the English post.

**Done:**

- `seo.json` of all 146 talks: the Hindi slug is the English slug with `-hi`. The JSON copies in
  `seo_report.md` and `seo_fix.md` match.
- `tools/make_post_zip.py` always builds the Hindi slug from the English one, so Hindi in-text links
  and "Also read" links point to `/hi/<english-slug>-hi/`.
- `tools/check_seo.py` fails a talk whose Hindi slug isn't the English slug with `-hi`.
- The `/seo_blog` and `/seo_blog_fix` skills and `tools/prompts/seo_blog_specialist.txt` state the rule.
- The wave manifests (`wave-NN.txt`) list each talk's English and Hindi slugs.

**If we move to Polylang Pro later** (not planned), dropping the suffix would need changes:

- `make_post_zip.py`: give the Hindi post the English slug.
- The importer: allow the same slug across languages and check existing posts per language.
- Every published Hindi URL would change, so each old `-hi` address would need a 301 redirect.

**Local test site:** its Hindi posts still have the old slugs. Remove them before re-importing
there, or the importer will refuse the new ones as a second Hindi post for the same talk.

## Publishing order: links between posts

Measured from the 146 talks' seo.json (26 Nov 2026):

- The WordPress posts carry **830 links to other talks** (in-text links and Also read boxes), about 6
  per post. "Related" cards exist only on the GitHub pages.
- **136 of the 146 talks form one linked cluster**: each can be reached from every other by
  following links, with links going both ways. So **there is no order** in which posts can be
  published one by one or in batches without some links pointing to posts that are not live yet
  (a 404 for readers and Google).
- 9 talks get no links from any other talk.

Options:

| Option | How | Broken links | Effort |
|---|---|---|---|
| **A. Launch all at once (recommended)** | Import all 146 talks (both languages) on staging as Pending, review them all, push to live, publish them together | None | Most review before anything goes live |
| B. Waves, links held back | Change the importer to write plain text instead of a link when the target post is not published, and add a "relink" command that restores links in published posts after each wave | None, but early posts have fewer links until relinked | Importer changes; a re-link after every wave |
| C. Waves as they are | Publish in batches and accept 404s until the targets are published | Many, for weeks | None |

A scheduled post (WordPress "Scheduled") is not public until its date, so scheduling does not
avoid the problem; it is the same as C.

## Publishing in waves of 5 (decided 26 Nov 2026)

Decision: publish **5 talks at a time**, starting with one talk and the talks it links to, then the
next. This is option B, done without any re-import:

**1. Import everything first.** All 146 talks are imported as Pending before any is published, so
every link already has its final address and every Also read box its thumbnail. Reviewers review
and edit on staging; nothing is re-imported later.

**2. The importer hides links to unpublished posts (version 3.1.0).**

- When a post is shown, a link to another post of the site that is not published yet (pending,
  draft, scheduled or missing) is shown as plain text, and an Also read box pointing to one is
  left out. Readers and Google never meet a 404.
- The saved post is never changed. When a wave is published, every link and box pointing to it
  appears on all posts at once.
- Not applied in the admin, the block editor or post previews, so reviewers always see every link.
  Links to pages, categories, other sites and files are never touched.
- Tested on the local WordPress: switching a linked post to Draft hid the link and its Also read
  box on the posts linking to it; publishing it again brought both back. Hindi text and pages are
  unaffected, and the saved post content stayed identical.

**How the link hiding works** (`hide_unpublished_links()` and `link_is_live()` in
`wordpress-plugin/smd-importer/surerank-markdown-importer.php`):

1. **When it runs.** WordPress passes every post's text through the `the_content` filter just before
   showing it; the importer hooks in at priority 20 (after the blocks are built). It works on the
   text on its way to the screen; the post saved in the database is never changed. It returns the
   text untouched in the admin and block editor (`is_admin()`, REST requests), in post previews
   (`is_preview()`, how reviewers see Pending posts), and when the text has no `href=`.
2. **Finding the links.** It loads the post's HTML into PHP's HTML parser (`DOMDocument`), wrapped in
   a temporary `<div id="smd-root">` and marked UTF-8 so Hindi text survives, and goes through every
   `<a>`. A link already removed with its box (a box can hold two links) is skipped.
3. **Is the link live?** For each link:
   - another site, email or other scheme: live, left alone;
   - a path not starting with `/` (such as `#section`): left alone;
   - the language prefix (`/hi/slug/`, from Polylang's language list) and the site's own sub-folder,
     if any, are removed;
   - only a single-segment address (`/slug/`) counts as a post link; longer paths (`/category/x/`)
     and files (`.jpg`, `.pdf`) are left alone;
   - the slug is looked up (`get_posts`, any status, any language). If a post has it, the link is
     live only when that post is **published**; pending, draft, scheduled and private hide it. If
     no post has it, the link stays when a page, attachment or category has that slug, or it is a
     WordPress address such as `/blog/` or `/feed/`; otherwise the target does not exist and the
     link is hidden;
   - each slug's answer is remembered for the rest of the page view (one lookup per slug), and
     forgotten whenever any post changes status, so publishing a wave takes effect at once.
4. **What happens to a hidden link.** Inside an Also read box (class `also-read`): the whole box,
   thumbnail included, is removed. Anywhere else: only the `<a>` tag is removed and its words stay as
   plain text. If nothing was hidden, the original text is returned exactly as it was.
5. **Cost.** One database lookup per distinct linked slug (about 6 per post), on post pages only.
   With a page-cache plugin, clear the cache after publishing each wave.

**Test results on the local WordPress (26 Nov 2026):**

| Test | Result |
|---|---|
| Post with an Also read box to a published post | Box and links shown |
| Target set to Draft | Box and links hidden |
| Target published again | Box and links shown again |
| Text link whose target is set to Pending | Link removed, words kept |
| Saved content of the linking post | Unchanged throughout |
| Real English and Hindi pages | Load normally, Hindi intact, no PHP errors |

All test posts were restored to Published.

**3. The wave order.** The "Publishing waves" sheet in `category_mapping.xlsx` lists 30 waves of 5.
Each wave starts with the unpublished talk most linked from the talks already live (so it reveals
the most hidden links), followed by the talks it links to. Share of links on live posts that are
still hidden (shown as plain text) after each wave:

| After wave | Talks live | Links hidden |
|---|---|---|
| 1 | 5 | 79% |
| 5 | 25 | 31% |
| 10 | 50 | 25% |
| 15 | 75 | 13% |
| 20 | 100 | 8% |
| 25 | 125 | 1% |
| 26 to 30 | 130 to 146 | 0% |

Early posts read fine without those links; they gain them as later waves go live.

**After all waves**, new talks only link to talks already live (`/seo_blog` chooses links from
existing talks), so they can be published one at a time.

## Other SEO points found

| # | Issue | What to do |
|---|---|---|
| 1 | **Two SEO plugins** (Yoast and SureRank): two canonical tags, two sets of schema and sitemaps | Keep one; deactivate the other before the launch |
| 2 | **Topic overlap with the 39 posts already live**, which can make our new posts compete with them in Google: 33 crore gods / "Do Hindus really have 33 koti devatas?"; our murti talks / the 7 Idol Worship posts; our meat talks / "Do saints commit sin if they consume meat?" and "Veg v/s Non-Veg"; pind daan, Mahalaya and Pitru Rin / "Pitru Paksha: Real Secret..."; What is a Guru / "Who is a real Guru?"; What to ask God in prayer / "True purpose of prayer"; Ganesh Chaturthi 10 days / "Ganesh Chaturthi: Celebrate The Festival In The Right Way"; The Future of Bharat / "Bharat's future and your big role in it" | Keep their focus keywords different (they mostly are), and link each pair to each other so Google sees them as related, not duplicates |
| 3 | **No links between our talks and the 39 live posts**, either way | Add the live posts as link targets in seo.json (links / also_read), and add links from the live posts to ours (FPJ SEO Sync or by hand) |
| 4 | **9 talks with no incoming links** | Give each at least one link from a related talk; category pages also help |
| 5 | **GitHub Pages copy** of the same text | Already noindex. Once live, also add a canonical link on each GitHub page to its WordPress post |
| 6 | **Staging search setting** ("Discourage search engines", noindex) can be copied to live by the push | After the push, check live robots.txt, a post's robots meta, and Settings > Reading |
| 7 | **Newsletter plugin is active on live**: publishing 146 posts may send 146 emails if it mails new posts | Check its automatic new-post emails; turn them off for the launch, send one announcement instead. Same for any auto-share to social media |
| 8 | **Hindi and English versions** | Polylang adds hreflang links between them; check one pair, and that the sitemap lists both languages |
| 9 | **Image sizes**: hero and inline images are about 250 KB each | Let WordPress make smaller sizes (it does); consider WebP or compression for page speed |
| 10 | **Sitemap and Search Console** | The sitemap updates itself; submit it once and watch the Pages report (see "After publishing a wave") |
| 11 | **New category pages** with only a few posts | Fine to start; add a short description to each category |

## Site look: save the current theme, then add the GitHub blog style

Done by hand in WordPress, with no style plugin: first on staging, checked, then repeated on
live. No theme file is edited; the look lives in the database. The AY Site Style plugin is not
used on live: it styles every page's content, and the live home page and other designed pages
(DesignSetGo, Spectra, Elementor) sit inside that content.

### Part A: save the current look (on live, before anything else)

1. **Full backup.** Hosting panel: a full backup of live (files and database). Note its date.
   This undoes anything, including what the steps below do not cover.
2. **Refresh staging from live,** so staging matches live exactly.
3. **Astra and Customizer settings.** Install the free plugin "Customizer Export/Import" (by
   the Beaver Builder team). Appearance > Customize > Export/Import > Export, and keep the
   `.dat` file: Astra's settings, the palette, fonts, buttons, header and footer builder, logo,
   and the Additional CSS.
4. **Additional CSS as text.** Appearance > Customize > Additional CSS: select all, copy into
   `additional-css-<date>.css`. It is also in the `.dat`, but a plain copy is easy to read and
   paste back.
5. **Elementor site settings.** Elementor > Tools > Import/Export Kit > Export, with only
   "Site Settings" ticked (global colours, fonts, theme style). Keep the `.zip`.
6. **Before screenshots,** desktop and phone: home page, Authors page, an English post, a Hindi
   post, a category page, the footer, an open dropdown menu.
7. Keep items 3 to 6 together, for example in `site-look-original-<date>/`, outside WordPress.

DesignSetGo, Spectra and WordPress's global styles (fonts Inter and Cardo) are not changed in
Part B, so they need no export of their own; the full backup covers them.

### Part B: add the GitHub style (on staging)

8. **Colours.** Customize > Global > Colors > Global Palette. This site uses Astra's older
   colour order, so set each colour by its label, not its position:

   | Label | Colour | Used for |
   |---|---|---|
   | Brand | `#7A4A1C` | links, buttons, accents |
   | Alternate Brand | `#6B3D22` | hover |
   | Headings | `#3A2A1A` | headings |
   | Text | `#2B2520` | body text |
   | Primary Background | `#FFFDF9` | page and content background |
   | Secondary Background | `#FAF5EC` | boxes, panels |
   | Subtle Background | `#E9DCC8` | borders, rules |
   | Alternate Background | `#2E2118` | dark areas |
   | Other Supporting | `#6F6253` | muted text |

   This turns the orange buttons brown across the whole site, designed pages included. If
   designed pages should stay orange, leave the palette as it is and put the colours only in the
   post CSS of step 11.
9. **Fonts.** Customize > Global > Typography: body Noto Sans 400; headings Noto Serif
   Devanagari 600 (covers Hindi and English). If Customize > Performance shows "Load Google
   Fonts locally", turn it on.
10. **Buttons.** Customize > Global > Buttons: border radius 999 (pill). Decide whether to keep
    today's uppercase, letter-spaced button text.
11. **Post styling.** Customize > Additional CSS: paste the whole of
    `wordpress-plugin/github-post-style.css` below the existing CSS, removing nothing. It is the
    look of `tools/template/blog.css` rewritten for the HTML WordPress produces (a direct copy
    would match almost nothing: `blog.css` styles the GitHub pages' own markup, such as
    `.article`, `blockquote.verse` and `ol.takeaways`, and their header, table of contents and
    footer). Every rule starts with `.single`, so only single posts change and designed pages keep
    their layout: post title and meta, serif article text at the GitHub sizes, brown section
    headings with a thin rule, verses, Key Takeaways, Also read, captions, rounded images, the
    language switch. Its colours are written out, so posts look the same whether or not step 8
    changes the palette. Diagrams are styled by the importer and are not in this file. Tested on
    the local site (Hindi post with verse, headings and Key Takeaways); two Astra rules needed
    more specific selectors (post title, meta links), which the file already has.
12. **Publish** in the Customizer.
13. **Purge caches:** the host's cache (hosting panel) and Cloudflare (Caching > Configuration >
    Purge Everything). Pages are cached for 31 days, so without this visitors keep the old look.

### Part C: check on staging, then go live

14. Take the same screenshots as step 6 and compare: on the home and Authors pages only colours
    and fonts should change, not layout; check footer contrast (dark icons, subscribe box),
    dropdown menus, Hindi headings and text, phone width.
15. Fix anything on staging, usually a line of the Additional CSS.
16. On live: repeat Part A (a fresh backup and exports, since live may have changed), then
    import the finished Customizer `.dat` from staging, or repeat steps 8 to 12 by hand. Do not
    push staging to live: that also overwrites posts published since staging was refreshed.
17. Purge both caches on live and spot-check the same pages.

### Undoing it at any point

Undo the styling with the saved files, smallest step first, and keep the full backup for when
those do not bring the old look back. Before undoing on live, try the same undo on staging.

1. **Save the current state first.** Even when undoing, export the Customizer (`.dat`) and copy
   the Additional CSS as they are now, named `site-look-github-<date>`. Then the GitHub look can
   be brought back later without redoing Part B.
2. **Restore the Customizer settings.** Appearance > Customize > Export/Import > Import, choose
   the original `.dat` from step 3, leave "Download and import image files?" unticked (the logo
   and images are already on the site), and click Import. The Customizer reloads with the old
   palette, fonts, buttons, header and footer, and Additional CSS. Click Publish if it shows
   unsaved changes.
3. **Check the Additional CSS.** Open Customize > Additional CSS and compare it with
   `additional-css-<date>.css`. If anything differs (the GitHub post rules are still there, or
   lines are missing), select all, paste the saved file, and Publish.
4. **Restore Elementor, only if its settings were changed.** Part B does not touch Elementor,
   so normally skip this. If they were changed: Elementor > Tools > Import/Export Kit > Import,
   choose the `.zip` from step 5, import only "Site Settings". Then Elementor > Tools > General >
   Regenerate Files & Data, so its CSS files are rebuilt.
5. **Purge both caches,** host and Cloudflare, as in step 13. Until then, visitors may still see
   the GitHub look, and a logged-out browser may too.
6. **Check against the before screenshots** of step 6, in a private window: the same pages,
   desktop and phone. Fonts are the quickest tell (Plus Jakarta Sans body, Crimson Text
   headings), then the orange buttons.
7. **If it still does not match,** restore the full backup from step 1, on staging first. This
   rolls back the whole site to that date, including posts published since, so note any posts
   published after the backup and upload them again afterwards, as in "Uploading a wave". Purge
   both caches again.

## Open questions

- What are the upload limits on staging and live (Tools > Site Health > Info > Server), and can
  they be raised to 16 MB?
- Is Hindi going on the live site now (Polylang), or English first?
- Which SEO plugin stays: Yoast or SureRank? (On 29 Nov 2026 live runs SureRank only; Yoast is inactive.)
- How is staging pushed to live (host tool, migration plugin, other)?
