Type@12ms `time ai "/allium:elicit I want an Allium spec for a tiny warehouse, in specs/001-stock.allium. Do not read the Scala code: this is about intent. A product has a stock (a whole number). A delivery adds a quantity to the stock. A shipment takes a quantity from the stock. A quantity must be positive, for both. We never ship more than we have. The stock is never negative. Nothing else: no orders, no users, no surfaces. Name the rules Deliver and Ship, and the invariant NonNegativeStock. Keep it compact: no banner comments. Do not ask questions: write the spec, run allium check on it, and stop."`
Sleep 1s
Enter
Sleep 2s
Hide
Wait@15m /^\$ *$/
Show
Sleep 8s
