#import "01-constants.typ": _page, _code, _text, _colors

#let _primary(document) = {
  set page(
    paper: _page.type,
    fill: _page.background,
    margin: _page.margins,
  )

  set par(
    justify: _text.justify,
    spacing: _text.spacing,
  )

  set text(
    fill: _text.color,
    size: _text.size,
    font: _text.font,
    hyphenate: true,
    lang: "de",
  )

  show bibliography: set cite(form: "full")
  show cite: set text(weight: "light")

  set heading(numbering: "1.")

  show outline.entry.where(
    level: 1
  ): set block(above: 1em)

  show heading: set block(below: 1.4em, above: 2.2em)
  show heading: set text(font: _text.titleFont)

  show raw: r => {
    set text(font: "JetBrains Mono", size: _code.size)

    if (r.block) {
      block(pad(r, x: 2pt, y: 2pt), fill: _colors.code.background, outset: 3pt, radius: 1pt, width: 100%, breakable: false)
    } else {
      box(pad(r, 2pt), fill: _colors.code.background, outset: 1pt, radius: 1pt)
    }
  }

  show ref: it => {
    let el = it.element

    if el != none and el.func() == figure and (el.kind == "code" or el.kind == raw or el.kind == image or el.kind == table) {
      set text(fill: _colors.text.link, font: _text.font)
      underline([*#it*], offset: 2pt)
    } else if el != none and el.func() == heading {
      set text(font: _text.font)
      [*#it*]
    } else {
      it
    }
  }

  show link: it => {
    set text(fill: _colors.text.link, font: _text.font)
    [*#it*]
  }

  document
}
