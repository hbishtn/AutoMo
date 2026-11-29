from inventory import Inventory

store = Inventory()
store.add_product("Laptop", "electronics", 50000, 2)
store.add_product("Rice Bag", "grocery", 500, 10)
store.add_product("T-Shirt", "clothing", 300, 5)

print(f"Total inventory value: Rs {store.total_value()}")