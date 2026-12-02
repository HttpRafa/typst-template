# DHBW Stuttgart Typst template

A starting point for a Praxisarbeit at the DHBW Stuttgart. Create your own repository from this GitHub template, then run the setup once.

## Requirements

Debian or Ubuntu, with `sudo` available for package installs. The setup installs:

- Typst and cargo-make
- Python 3, plus a temporary virtual environment used only for the questions
- the fonts Liberation, Carlito, Caladea, DejaVu, and JetBrains Mono

## Setup

From the repository root:

```bash
./setup.sh
```

The questions cover the cover page, the fonts, the figure and table lists, and the AI tools. Enter accepts the suggested value. When the PDF builds, the script deletes `setup.sh` and `setup/`. That is intentional: the setup is the starting step for a new repository, not part of the finished project.

The PDF is written to `build/main.pdf`.

## Fonts

Text and headings use Liberation Sans. Code uses JetBrains Mono.

The font question lists every family in `20-assets/00-fonts` and every family installed on this computer. Typst's own fonts are included as well.

To use another font, copy its files into `20-assets/00-fonts` before you run `./setup.sh`. Those families are shown first.

Check the license before you choose a font. The Debian packages installed here can be used with this document. Any other font, already installed or copied into that folder, is your responsibility. That includes the right to share the project or the PDF.

## Build again

```bash
cargo make
cargo make watch
```

`cargo make` compiles the PDF. `cargo make watch` recompiles it when a file changes.

## AI tools

The model list is only a starting point. Edit the names in `setup/wizard.py` before you run `./setup.sh`. The script removes the wizard after a successful setup.

## Where to write

- `00-cover/` holds the cover and the declaration.
- `01-front/` holds the table of contents and the abbreviations.
- `02-content/` holds the chapters. `00-einleitung.typ` is an example.
- `03-back/` holds the lists, the AI-tools page, and the bibliography.
- `04-appendix/` is empty until you include it from `main.typ`.
- `20-assets/` holds optional fonts, the logos, and the sources.
- `50-configuration/` holds the values written by the setup, and the layout.
