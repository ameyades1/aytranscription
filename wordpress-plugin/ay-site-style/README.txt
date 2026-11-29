AY SITE STYLE — VERSION 1.0.0

Gives the Astra site the GitHub blog's colours, fonts and styling (tools/template/blog.css), for
the whole site. Only colours, fonts and the styling of existing elements change; the logo, header
layout, menus and every other element stay as they are, and nothing from the GitHub site is added.

WHAT IT DOES
- Loads style.css on every front-end page, after Astra's stylesheet: page and box backgrounds,
  text and heading colours, links, buttons (brown pills), header bar (white, thin bottom rule),
  footer (deep brown), post and page text (serif, GitHub sizes), section headings (brown with a
  rule), verses (centred, ruled, warm background), Key Takeaways and Also read boxes, captions,
  images and the language switch.
- Sets Astra's nine palette colours (--ast-global-color-0..8) to the GitHub colours, in the slot
  order this site's Astra version uses, so everything Astra colours from its palette follows.
- Serves the Noto fonts (Noto Serif, Noto Serif Devanagari, Noto Sans, Noto Sans Devanagari;
  latin, latin-ext and devanagari subsets) from the plugin's own fonts/ folder, and stops Astra
  loading its Google fonts, which are no longer used.
- The block editor gets the same fonts and colours.

WHAT IT DOES NOT DO
It writes no setting: Astra's options, the Customizer and Additional CSS are not touched.
Deactivating or deleting the plugin returns the site to exactly how it looked before.
Additional CSS still loads after this plugin, so a rule there overrides it.

INSTALL
Plugins > Add New > Upload Plugin, choose ay-site-style.zip (zip the ay-site-style folder),
Activate. Locally: docker compose cp the folder into wp-content/plugins and wp plugin activate.

CHANGING A COLOUR
The colours are in COLORS in ay-site-style.php, copied from blog.css :root; keep the two the same.

CHANGELOG
1.0.0  First version.
