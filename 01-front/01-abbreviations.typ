#import "../50-configuration/00-data.typ": _cover
#import "../50-configuration/05-primary.typ": _primary
#import "../50-configuration/10-utils.typ": generateTitle

#import "@preview/glossarium:0.5.10": count-refs, make-glossary, register-glossary, print-glossary

#show: _primary
#show: make-glossary

#let _abbreviations = (
  (
    key: "company",
    short: _cover.company.short,
    long: _cover.company.long,
  ),
  (
    key: "dhbw",
    short: "DHBW",
    long: "Duale Hochschule Baden-Württemberg",
    description: "Staatliche Hochschule in Baden-Württemberg.",
  ),
  (
    key: "api",
    short: "API",
    long: "Application Programming Interface",
    description: "Schnittstelle, über die verschiedene Softwarekomponenten miteinander kommunizieren und Daten austauschen können.",
  ),
  (
    key: "typst",
    short: "Typst",
    long: "Typst",
    description: "Modernes, markup-basiertes Satzsystem zur Erstellung von Dokumenten, das als Alternative zu LaTeX entwickelt wurde.",
  ),
)
#register-glossary(_abbreviations)

#let _print-abbreviation(entry, minimum-refs: 1, show-all: false, ..args) = {
  if show-all != true and count-refs(entry.key) < minimum-refs {
    return []
  }
  let term = if entry.short == entry.long {
    strong(entry.short)
  } else {
    [*#entry.short* -- #entry.long]
  }
  let description = entry.at("description", default: none)
  block(below: 1.15em)[
    #term#if description != none [: #description]
  ]
}

#generateTitle("Abkürzungsverzeichnis")
#print-glossary(
  _abbreviations,
  disable-back-references: true,
  user-print-gloss: _print-abbreviation,
)
