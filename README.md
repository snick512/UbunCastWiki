# UbunCast Wiki

**Cast your creativity. Free, and open source.**

Plain-English tutorials, production tips, accessibility guidance, and self-hosting documentation for broadcasters of all experience levels.

[Open the Wiki](https://ubuncast.org/wiki/) · [UbunCast website](https://ubuncast.org/) · [UbunCast source](https://github.com/snick512/UbunCast) · [Performance results](https://ubuncast.org/performance/)

The 27 tutorials cover Desktop 0.0.2-alpha and Relay 0.5.1, including voice isolation, audio and video starting settings, captions, recording, playlists, virtual microphone routing, and independent audience delivery. Self-hosting guides include reverse proxies and TLS certificate renewal. Configuration examples are instructional, not guarantees of performance or accessibility compliance.

## Browse or contribute

- [Markdown tutorials](topics/) — the source of each article.
- `catalog.json` — navigation and searchable keywords.
- `wiki.css` and `wiki.js` — responsive reading interface, theme controls, and local search.
- `screenshots/` — application demo screenshots.

Topic and heading links are shareable directly. All articles remain readable without JavaScript. The wiki code does not transmit search queries or include a visitor tracker; appearance preferences are saved locally in the browser.

## Build

Install Python 3 and Pandoc, then run:

```sh
python3 build.py
```

Commit the generated `index.html` with changes to the Markdown, stylesheet, script, or assets. The UbunCast Pages site publishes a static mirror of these files at https://ubuncast.org/wiki/. This repository remains the editable source. After editing the Wiki, refresh the public mirror using the instructions in [UbunCast's Pages deployment guide](https://github.com/snick512/UbunCast/blob/main/docs/PAGES.md). To produce a self-contained offline preview:

```sh
python3 build.py --preview /tmp/UbunCast-Wiki-Preview.html
```

Maintain the articles with each UbunCast release, and test with keyboard navigation, screen readers, and narrow screens.

[MIT License](LICENSE.txt) · Directed by Ty Clifford, built with AI.
