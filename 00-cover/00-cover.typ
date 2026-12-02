#import "../50-configuration/00-data.typ": _cover
#import "../50-configuration/01-constants.typ": _heading, _cover_layout
#import "../50-configuration/05-primary.typ": _primary

#show: _primary

#grid(
  columns: 3,
  rows: 1,
  gutter: 2pt,

  move(dx: 0pt, dy: -3%)[#image(_cover_layout.dhbw_logo, width: _cover_layout.logo_width)],
  h(100%),
  move(dx: 0pt, dy: -3%)[#image(_cover.logo, width: _cover_layout.logo_width)]
)

#v(_cover_layout.center_spacing)

#align(center)[
  #text(size: _cover_layout.primary_size + 3pt, weight: 200)[#_cover.type]
  #v(_cover_layout.spacing)
  #text(size: _cover_layout.title_size, weight: 400, font: _heading.font)[*#_cover.title*]
  #v(_cover_layout.center_spacing)
  #text(size: _cover_layout.primary_size, weight: 200)[Studiengang *#_cover.course*] \
  #text(size: _cover_layout.primary_size, weight: 700)[*Duale Hochschule Baden-Württemberg Stuttgart*]
  #v(_cover_layout.spacing)
  #text(size: _cover_layout.primary_size + 2.5pt, weight: 800)[#_cover.people.author.name #_cover.people.author.lastname]
  #v(_cover_layout.spacing)
  #text(weight: 400)[
    Eingereicht am: #h(_cover_layout.spacing) *#_cover.date* \
    Matrikelnummer: #h(_cover_layout.spacing) *#_cover.people.author.number* \
    Kurs: #h(_cover_layout.spacing) *#_cover.people.author.course* \
    Unternehmen: #h(_cover_layout.spacing) *#_cover.company.name* \
    Betreuer im Unternehmen: #h(_cover_layout.spacing) *#_cover.people.company*
  ]
]
