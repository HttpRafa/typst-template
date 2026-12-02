#import "../50-configuration/05-primary.typ": _primary
#import "../50-configuration/10-utils.typ": generateTitle

#show: _primary

#generateTitle("Literatur")
#bibliography("../20-assets/02-sources/sources.yml", title: none, style: "ieee")
