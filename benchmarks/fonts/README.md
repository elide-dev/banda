# Chart fonts

Latin subsets of the variable fonts named by Elide’s design tokens (`@elide-dev/tokens`), from Fontsource. The [chart renderer](../evidence.py) checks each file’s SHA-256, subsets it again to the glyphs a chart draws and embeds that subset in the SVG, so a chart renders the same everywhere.

| File | Family | Slot | License |
| --- | --- | --- | --- |
| `instrument-sans-latin-wght-normal.woff2` | Instrument Sans 5.3.0 | Chart titles | [OFL 1.1](OFL-InstrumentSans.txt) |
| `inter-latin-wght-normal.woff2` | Inter 5.3.0 | Labels, captions and hints | [OFL 1.1](OFL-Inter.txt) |
| `geist-latin-wght-normal.woff2` | Geist 6.0.1 | Headline numbers | [OFL 1.1](OFL-Geist.txt) |
| `google-sans-flex-latin-wght-normal.woff2` | Google Sans Flex 6.0.1 | Values and axis ticks | [OFL 1.1](OFL-GoogleSansFlex.txt) |
| `jetbrains-mono-latin-wght-normal.woff2` | JetBrains Mono 5.3.0 | Identifiers | [OFL 1.1](OFL-JetBrainsMono.txt) |
