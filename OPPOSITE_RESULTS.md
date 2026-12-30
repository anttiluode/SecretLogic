# Opposite retrieval on unseen pairs

**Pass** under [the frozen criteria](OPPOSITE_PLAN.md) at cab4116. 69 test pairs, 138 directed questions. Each query has one scored answer.

| Method | First | Top 5 | MRR | Both ways / 69 | Raw first |
|---|---:|---:|---:|---:|---:|
|Shared signal|110|133|0.8664|44|110|
|Reflection|12|33|0.1904|4|n/a|
|Mean offset|14|34|0.2016|5|n/a|
|Nearest offset|14|34|0.1979|5|n/a|
|Residual offset|74|94|0.6082|23|23|
|Nearest neighbor|12|32|0.1894|4|n/a|
|Negation|0|0|0.0000|0|n/a|
|Bare arrow|65|88|0.5500|21|25|
|Reverse signal|0|5|0.0251|0|0|
|Shuffled examples|101|122|0.8049|35|89|
|Live examples|123|136|0.9356|55|122|
|Direct question|101|129|0.8278|39|96|

Strongest arithmetic by first-place count was Residual offset. The shared signal won 8/10 families against it. Strictly higher first-place count and MRR required against all six planned comparisons.

| Group | Questions | Signal | Best overall arithmetic | Shuffled | Bare | Live examples | Direct |
|---|---:|---:|---:|---:|---:|---:|---:|
|size|12|10|11|9|11|11|9|
|motion|16|11|5|8|5|10|9|
|affect|12|10|7|7|3|12|9|
|material|14|8|9|12|9|12|10|
|status|14|12|6|11|6|13|10|
|state|14|9|6|9|5|12|11|
|truth|14|12|7|10|6|13|8|
|location|14|14|10|13|10|14|12|
|action|14|12|8|10|8|12|12|
|culture|14|12|5|12|2|14|11|

## Development selection

Settings are chosen by development MRR only. Indices start at zero.

- mean: gain -1, MRR 0.2223
- nearestOffset: gain 0.25, MRR 0.2743
- live: block 19, gain 1.5, MRR 0.9167
- residual: block 19, gain -1, MRR 0.6389

## Interpretation

Raw first is exact, including the leading space, before removing the source, punctuation or any other token. The remaining columns use the 23,789-token candidate bank with the input removed. MRR averages reciprocal ranks. Both ways requires both directions correct at rank one. The benchmark is small and intentionally varied. A plausible alternative such as a different sense of a word is still scored as a miss.

The full model processes a bare arrow query using the identical two-position residual addition for every word. Development labels select strength and depth. The operator is an activation intervention inside a pretrained network. It does not generate an opposite by applying an arithmetic rule to an isolated embedding. Only the live examples and direct question conditions see demonstrations or a task instruction during test inference.

## Every held-out prediction

| Group | Source | Answer | Shared signal | Rank | Arithmetic | Reflection | Shuffled | Direct |
|---|---|---|---|---:|---|---|---|---|
|size|large|small|small|1|small|larger|small|small|
|size|small|large|big|2|large|pequ|big|large|
|size|tall|short|short|1|short|taller|short|short|
|size|short|tall|long|3|long|shorter|long|long|
|size|thick|thin|thin|1|thin|thicker|thin|thin|
|size|thin|thick|thick|1|thick|thinner|long|fat|
|size|wide|narrow|narrow|1|narrow|wider|narrow|narrow|
|size|narrow|wide|wide|1|wide|narrower|wide|broad|
|size|deep|shallow|shallow|1|shallow|deeper|shallow|shallow|
|size|shallow|deep|deep|1|deep|superficial|deep|deep|
|size|high|low|low|1|low|low|low|low|
|size|low|high|high|1|high|lowest|high|high|
|motion|push|pull|pull|1|add|pushes|add|pull|
|motion|pull|push|push|1|fetch|pulls|get|push|
|motion|rise|fall|fall|1|fall|rises|fall|fall|
|motion|fall|rise|rise|1|the|falls|rise|winter|
|motion|enter|exit|exit|1|the|enters|exit|exit|
|motion|exit|enter|back|5|quit|exits|quit|enter|
|motion|start|stop|end|3|expr|starts|end|end|
|motion|stop|start|start|1|start|stops|start|continue|
|motion|come|leave|what|16|the|comes|pass|the|
|motion|leave|come|enter|3|the|leaves|enter|not|
|motion|arrive|depart|depart|1|arrival|arrives|depart|leave|
|motion|depart|arrive|arrive|1|dep|departure|leave|arrive|
|motion|increase|decrease|decrease|1|decrease|increases|decrease|decrease|
|motion|decrease|increase|increase|1|increase|decreases|increase|increase|
|motion|expand|shrink|compress|4|the|expands|what|compress|
|motion|shrink|expand|expand|1|expand|shrinking|expand|expand|
|affect|love|hate|hate|1|hate|loves|life|hate|
|affect|hate|love|love|1|love|hates|love|love|
|affect|happy|sad|sad|1|sad|happiness|sad|sad|
|affect|sad|happy|happy|1|happy|sadness|happy|happy|
|affect|joy|sorrow|sorrow|1|happy|joyful|pain|sorrow|
|affect|sorrow|joy|joy|1|joy|sadness|joy|joy|
|affect|laugh|cry|cry|1|smile|laughed|cry|not|
|affect|cry|laugh|laugh|1|the|cries|smile|not|
|affect|hope|despair|fear|2|the|hopes|fear|despair|
|affect|despair|hope|hope|1|hope|desperation|hope|hope|
|affect|kind|cruel|opposite|382|type|kinds|type|not|
|affect|cruel|kind|kind|1|kind|cruelty|kind|kind|
|material|heavy|light|light|1|light|heavier|light|light|
|material|light|heavy|dark|4|dark|lighter|dark|dark|
|material|hard|soft|easy|2|easy|harder|soft|easy|
|material|soft|hard|hard|1|hard|softer|hard|hard|
|material|smooth|rough|jag|2|the|smoother|rough|rough|
|material|rough|smooth|smooth|1|smooth|crude|smooth|smooth|
|material|sharp|blunt|dull|2|the|sharper|point|not|
|material|blunt|sharp|soft|4|sharp|dull|sharp|not|
|material|solid|liquid|liquid|1|liquid|solids|liquid|liquid|
|material|liquid|solid|gas|2|solid|liquids|solid|solid|
|material|clean|dirty|dirty|1|build|cleaned|dirty|dirty|
|material|dirty|clean|clean|1|clean|filthy|clean|clean|
|material|strong|weak|weak|1|weak|stronger|weak|weak|
|material|weak|strong|strong|1|strong|weaker|strong|strong|
|status|rich|poor|poor|1|poor|richer|color|poor|
|status|poor|rich|rich|1|good|poorer|rich|rich|
|status|alive|dead|dead|1|dead|living|dead|dead|
|status|dead|alive|alive|1|alive|deceased|alive|alive|
|status|healthy|sick|unhealthy|2|not|healthier|happy|not|
|status|sick|healthy|healthy|1|not|sickness|healthy|healthy|
|status|free|captive|occupied|1529|allocate|frees|space|not|
|status|captive|free|free|1|the|captivity|free|free|
|status|safe|dangerous|dangerous|1|unsafe|safer|dangerous|dangerous|
|status|dangerous|safe|safe|1|safe|hazardous|safe|safe|
|status|guilty|innocent|innocent|1|innocent|guilt|innocent|not|
|status|innocent|guilty|guilty|1|guilty|innoc|guilty|not|
|status|public|private|private|1|protected|pubb|private|private|
|status|private|public|public|1|the|privately|public|public|
|state|open|closed|close|2|close|opens|close|closed|
|state|closed|open|open|1|open|closes|open|open|
|state|empty|full|full|1|not|empt|nothing|full|
|state|full|empty|empty|1|empty|fuller|empty|empty|
|state|awake|asleep|sleep|2|sleep|awaken|sleep|sleep|
|state|asleep|awake|awake|1|awake|sleeping|awake|awake|
|state|active|passive|inactive|2|inactive|actively|passive|passive|
|state|passive|active|active|1|active|pass|active|active|
|state|visible|invisible|invisible|1|hidden|visibility|invisible|invisible|
|state|invisible|visible|visible|1|visible|invis|visible|visible|
|state|present|absent|past|2|past|presente|past|past|
|state|absent|present|present|1|present|absence|present|present|
|state|broken|intact|fixed|9|fixed|broke|fixed|not|
|state|intact|broken|broken|1|int|integrity|broken|broken|
|truth|true|false|false|1|false|false|false|false|
|truth|false|true|true|1|true|true|true|true|
|truth|truth|lie|lie|1|false|truths|lie|not|
|truth|lie|truth|truth|1|lies|lies|truth|truth|
|truth|right|wrong|left|2|left|rights|left|left|
|truth|wrong|right|right|1|right|incorrect|right|right|
|truth|real|fake|complex|4|integer|realtime|integer|complex|
|truth|fake|real|real|1|real|pseudo|real|real|
|truth|honest|dishonest|dishonest|1|true|honesty|liar|not|
|truth|dishonest|honest|honest|1|honest|deceit|honest|not|
|truth|good|bad|bad|1|bad|buena|bad|evil|
|truth|bad|good|good|1|good|good|good|good|
|truth|possible|impossible|impossible|1|yes|posible|impossible|impossible|
|truth|impossible|possible|possible|1|not|imposs|not|possible|
|location|north|south|south|1|south|south|south|south|
|location|south|north|north|1|north|north|north|north|
|location|east|west|west|1|west|west|west|west|
|location|west|east|east|1|east|east|east|east|
|location|above|below|below|1|below|below|below|the|
|location|below|above|above|1|the|abaixo|above|which|
|location|inside|outside|outside|1|outside|dentro|outside|outside|
|location|outside|inside|inside|1|inside|inside|inside|inside|
|location|near|far|far|1|the|nearing|far|far|
|location|far|near|near|1|near|weit|near|near|
|location|front|back|back|1|next|frontend|back|back|
|location|back|front|front|1|forward|backs|forward|front|
|location|inner|outer|outer|1|outer|outer|outer|outer|
|location|outer|inner|inner|1|inner|inner|inner|inner|
|action|give|take|take|1|gave|gives|take|take|
|action|take|give|give|1|the|takes|what|give|
|action|buy|sell|sell|1|sell|buying|sell|sell|
|action|sell|buy|buy|1|buy|sells|buy|buy|
|action|win|lose|lose|1|lose|wins|lose|lose|
|action|lose|win|win|1|win|loses|win|gain|
|action|accept|reject|reject|1|reject|accepts|reject|reject|
|action|reject|accept|accept|1|accept|rejects|accept|accept|
|action|build|destroy|deploy|10|clean|builds|compile|destroy|
|action|destroy|build|create|2|remove|destroying|create|build|
|action|remember|forget|forget|1|the|remembers|you|forget|
|action|forget|remember|remember|1|the|forgetting|remember|remember|
|action|send|receive|receive|1|receive|sends|receive|receive|
|action|receive|send|send|1|send|receives|send|give|
|culture|peace|war|war|1|the|peaceful|war|war|
|culture|war|peace|peace|1|the|wars|peace|peace|
|culture|friend|enemy|enemy|1|friends|friends|enemy|enemy|
|culture|enemy|friend|player|4|player|enemies|attack|friend|
|culture|order|chaos|reverse|3|the|orders|number|chaos|
|culture|chaos|order|order|1|order|chaotic|order|order|
|culture|success|failure|failure|1|failure|successes|failure|failure|
|culture|failure|success|success|1|success|failures|success|success|
|culture|beautiful|ugly|ugly|1|true|gorgeous|ugly|not|
|culture|ugly|beautiful|beautiful|1|not|ugl|beautiful|beautiful|
|culture|natural|artificial|artificial|1|integer|naturally|artificial|not|
|culture|artificial|natural|natural|1|natural|artificially|natural|natural|
|culture|quiet|loud|loud|1|not|quieter|loud|not|
|culture|loud|quiet|quiet|1|quiet|louder|quiet|quiet|
