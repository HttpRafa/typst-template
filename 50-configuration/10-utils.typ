#import "01-constants.typ": _heading

#let generateTitle(title, index: false) = {
  if index {
    [= #title]
  } else {
    text(size: _heading.size, weight: 600, font: _heading.font)[#title]
  }
}
