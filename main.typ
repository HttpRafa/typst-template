// >>> Cover >>>
#include "00-cover/00-cover.typ"
#include "00-cover/01-declaration-of-authorship.typ"
// <<< Cover <<<

// >>> Front >>>
#set page(numbering: "I")
#counter(page).update(1)

#include "01-front/00-table-of-contents.typ"
#include "01-front/01-abbreviations.typ"
// <<< Front <<<

// >>> Content >>>
#set page(numbering: "1")
#counter(page).update(1)

#include "02-content/00-einleitung.typ"
// <<< Content <<<

// >>> Back >>>
#set page(numbering: "I")
#counter(page).update(1)

#include "03-back/00-illustrations.typ" // setup:figures
#include "03-back/01-tables.typ" // setup:tables
#include "03-back/02-ai.typ"
#include "03-back/03-bibliography.typ"
// <<< Back <<<
