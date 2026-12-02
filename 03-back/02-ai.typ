#import "../50-configuration/05-primary.typ": _primary
#import "../50-configuration/10-utils.typ": generateTitle

#show: _primary

#set heading(numbering: none)
#generateTitle("Hilfsmittel")
#rect(
  width: 100%,
  inset: 15pt,
  fill: rgb("#f9f9f9"),
  stroke: luma(200),
  radius: 3pt
)[
  *KI-Unterstützung* \
  Im Rahmen der Erstellung dieser Arbeit wurden die folgenden Sprachmodelle als unterstützende Werkzeuge eingesetzt:

  #set enum(numbering: "1.1.", full: true)

  + *Gemini 3.1 Pro/Flash (Google)* (#link("https://gemini.google.com/"))
    + *Korrektorat:* Prüfung von Rechtschreibung, Grammatik und Interpunktion zur Qualitätssicherung.
    + *Stilistik:* Vorschläge zur sprachlichen Glättung sowie zur Präzisierung der Formulierungen.
    + *Inspiration:* Unterstützung bei der Ideenfindung und der strukturellen Gliederung einzelner Abschnitte.

  + *Microsoft Copilot (GPT 5.6, OpenAI) - Fokus: Firmeninterne Inhalte*
    + *Inhaltsaufbereitung:* Strukturierung und Analyse von Informationen aus unternehmensinternen Quellen.
    + *Stilistik:* Sprachliche Überarbeitung und Anpassung von Textteilen mit Bezug zu firmeninternen Daten.
    + *Kontextualisierung:* Unterstützung bei der Integration interner Projektdaten in den wissenschaftlichen Kontext.
]
