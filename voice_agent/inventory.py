from models import Product


class Inventory:
    def __init__(self):
        self.items = []

    def add_product(self, name, category, base_price, quantity):
        product = Product(name, category, base_price)
        self.items.append((product, quantity))

    def total_value(self):
        total = 0
        for product, quantity in self.items:
            total += product.final_price() * quantity
        return round(total, 2)