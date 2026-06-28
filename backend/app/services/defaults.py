"""Default category set seeded for each new user, with keyword hints used by the
auto-categorisation engine. Tailored loosely to South African spending."""

# (name, is_income, icon, [keyword hints for auto-categorisation])
DEFAULT_CATEGORIES: list[tuple[str, bool, str, list[str]]] = [
    ("Income", True, "wallet", ["salary", "wages", "payroll", "deposit", "refund"]),
    ("Groceries", False, "cart", ["woolworths", "checkers", "pick n pay", "spar", "shoprite", "food lover"]),
    ("Eating Out", False, "utensils", ["restaurant", "mcdonald", "kfc", "nando", "uber eats", "mr d", "cafe", "coffee"]),
    ("Transport", False, "car", ["uber", "bolt", "petrol", "engen", "shell", "sasol", "gautrain", "taxi"]),
    ("Bills & Utilities", False, "bolt", ["eskom", "telkom", "vodacom", "mtn", "cell c", "rain", "municipal", "prepaid", "electricity"]),
    ("Housing", False, "home", ["rent", "bond", "levy", "home loan"]),
    ("Health", False, "heart", ["dischem", "clicks", "pharmacy", "discovery", "medical", "doctor", "hospital"]),
    ("Entertainment", False, "film", ["netflix", "showmax", "dstv", "spotify", "youtube", "ster-kinekor", "nu metro"]),
    ("Shopping", False, "bag", ["takealot", "mr price", "edgars", "amazon", "superbalist", "game", "makro"]),
    ("Insurance", False, "shield", ["insurance", "outsurance", "santam", "momentum", "old mutual", "miway"]),
    ("Banking & Fees", False, "bank", ["bank fee", "service fee", "interest", "atm", "monthly fee"]),
    ("Savings & Investments", False, "trending-up", ["easyequities", "satrix", "investment", "tfsa", "unit trust"]),
    ("Transfers", False, "exchange", ["transfer", "payment to", "eft"]),
    ("Other", False, "dots", []),
]
