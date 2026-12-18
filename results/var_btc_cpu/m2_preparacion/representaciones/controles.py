"""Ocho contextos. Cada columna contiene dos redacciones del mismo hecho."""
contexts=[
("At the close, Bitcoin ", "fell by 3%|lost 3%", "recovered its earlier loss|regained its previous losses", "finished unchanged|ended flat", "had no quoted price|had no price quote"),
("BTC price in morning trading ", "dropped below $60,000|slipped under $60,000", "rebounded above $60,000|bounced back over $60,000", "held steady at $60,000|remained flat at $60,000", "was not reported|was not disclosed"),
("Weekly Bitcoin update: ", "price declines for a second week|price falls for a second week", "price recovers after last week's fall|price rebounds after last week's decline", "price stays level for the week|price remains unchanged this week", "price data missing this week|price figures unavailable this week"),
("On Monday the price of Bitcoin ", "sank after the announcement|dropped after the announcement", "recovered after the announcement|bounced back after the announcement", "was unchanged after the announcement|held steady after the announcement", "was omitted from the announcement|was left out of the announcement"),
("BTC during the Asian session: ", "a sharp price drop|a steep decline in price", "a strong price rebound|a sharp recovery in price", "no change in price|a flat price", "no price information|no pricing data"),
("Bitcoin market bulletin: ", "BTC trades lower than yesterday|BTC is down from yesterday", "BTC recoups yesterday's losses|BTC reverses yesterday's losses", "BTC trades at yesterday's close|BTC holds steady at yesterday's close", "BTC price comparison unavailable|BTC price comparison missing"),
("In the last hour, Bitcoin ", "declined by two percent|fell two percent", "climbed back to its opening price|recovered to its opening price", "stayed at the same price|remained unchanged in price", "was mentioned without a price|was discussed without a price quote"),
("Exchange report on BTC: ", "price slides as trading resumes|price falls when trading restarts", "price rebounds as trading resumes|price recovers when trading restarts", "price holds steady as trading resumes|price stays flat when trading restarts", "price omitted as trading resumes|price not provided when trading restarts")]
controls=[[[prefix+x for x in pair.split('|')] for pair in pairs] for prefix,*pairs in contexts]
assert len(set(s for g in controls for pair in g for s in pair))==64
