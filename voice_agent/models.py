class Product:
    PRICE_TIERS = {"electronics": 1.18, "grocery": 1.05, "clothing": 1.12}

    def __init__(self, name, category, base_price):
        self.name = name
        self.category = category
        self.base_price = base_price

    def final_price(self):
        tax_multiplier = Product.PRICE_TIERS[self.category]
        return round(self.base_price * tax_multiplier, 2)