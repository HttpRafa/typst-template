#import "00-data.typ": _fonts

#let _colors = (
  background: rgb(229, 223, 218, 255),

  text: (
    color: rgb(80, 77, 73, 255),
    caption: rgb(118, 113, 108, 255),
    link: rgb(0, 102, 153, 255),
    title: rgb(50, 47, 43, 255),
  ),

  code: (
    background: rgb("#d6cfc852"),
  ),
)

#let _page = (
  type: "a4",
  margins: (x: 2.5cm, y: 2.5cm),

  background: rgb(255, 255, 255),
)

#let _heading = (
  size: 16pt,
  font: _fonts.heading,
)

#let _text = (
  justify: true,
  spacing: 1.5em,

  color: rgb("#292929"),
  size: 12pt,
  font: _fonts.text,
  titleFont: _fonts.heading,
)

#let _code = (
  size: 8pt,
)

#let _cover_layout = (
  spacing: 1fr,
  center_spacing: 4fr,
  primary_size: 11pt,
  title_size: 21pt,
  logo_width: 165pt,
  dhbw_logo: "../20-assets/01-cover/dhbw.svg",
)
