#import "../50-configuration/00-data.typ": _cover
#import "../50-configuration/05-primary.typ": _primary
#import "../50-configuration/10-utils.typ": generateTitle

#show: _primary

#generateTitle("Selbstständigkeitserklärung")

#align(left)[
  Hiermit erkläre ich, dass ich die Arbeit mit dem Titel *"#_cover.title"* eigenständig verfasst und ausschließlich die aufgeführten Quellen sowie Hilfsmittel verwendet habe. Ich versichere zudem, dass die elektronische und die gedruckte Fassung der Arbeit identisch sind.
]

#v(1cm)

#grid(
  columns: (1fr, 1.2cm, 0.7fr),
  align: (center, center, center),
  row-gutter: 1em,
  [#text(_cover.place + "\n" + _cover.date, fill: rgb("#000"), baseline: 0.15cm)], [], [],
  [#line(length: 100%)], [], [#line(length: 100%)],
  [#text("Ort und Datum", fill: rgb("#4d4d4d63"))], [], [#text("Unterschrift", fill: rgb("#4d4d4d63"))]
)

#if _cover.confidential [
  #v(1fr)

  #generateTitle("Sperrvermerk")

  #align(left)[Der Inhalt dieser Arbeit darf weder als Ganzes noch in Auszügen Personen außerhalb
  des Prüfungsprozesses und des Evaluationsverfahrens zugänglich gemacht werden,
  sofern keine anders lautende Genehmigung der Ausbildungsstätte vorliegt.]
]
