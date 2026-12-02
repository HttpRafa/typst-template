#import "../50-configuration/05-primary.typ": _primary

#import "@preview/glossarium:0.5.10": gls, glspl

#show: _primary

= Einleitung
#lorem(50)

My company: #gls("company").  
The system uses a modern #gls("api") and is written in #gls("typst") at the #gls("dhbw").

See also the architecture in @fig:architecture and the results in @tab:results.

== Motivation
#lorem(30)

=== Goals <goals>
- Demonstrate all outline types
- Test glossary entries (#gls("company"), #glspl("api"))
- Exercise figures, tables and bibliography
- Show code, math, a heading reference, and a web link

= Company
== Description
#lorem(20)

The #gls("company") develops solutions based on #gls("typst").

== Architecture
#lorem(25)

#figure(
  rect(width: 80%, height: 4cm, fill: luma(230), stroke: 0.5pt)[
    #align(center + horizon)[Architecture Diagram]
  ],
  caption: [High-level architecture of the #gls("company") platform.],
) <fig:architecture>

== Implementation Details
#lorem(40)

A status check calls `greet("api")` before the service accepts traffic.

```python
def greet(name):
    return f"Hello, {name}"
```

For $n$ requests at rate $r$, the duration is $t = n / r$.

$ t = n / r $

The checks are listed in @goals. Markup for this example is documented on #link("https://typst.app/")[typst.app].

=== Components
#lorem(15)

#figure(
  table(
    columns: (1fr, 1fr, auto),
    table.header([Component], [Technology], [Status]),
    [Frontend], [Typst + Web], [Done],
    [Backend], [#gls("api")], [In Progress],
    [Database], [PostgreSQL], [Done],
  ),
  caption: [Main components and their current status.],
) <tab:components>

= Results
#lorem(35)

#figure(
  table(
    columns: 4,
    table.header([Test], [Expected], [Actual], [Result]),
    [Load], [1000 rps], [980 rps], [Pass],
    [Latency], [< 50 ms], [42 ms], [Pass],
    [Errors], [0], [2], [Fail],
  ),
  caption: [Performance test results for the #gls("company") system.],
) <tab:results>

As shown in @tab:results, the system performs well under load.

= Conclusion
#lorem(30)

Further reading can be found in the literature @doe2024.
