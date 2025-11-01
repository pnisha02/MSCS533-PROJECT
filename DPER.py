import heapq
from datetime import datetime
from random import randint, uniform

# Binary Search Tree for price history

class PriceNode:
    def __init__(self, price, timestamp=None):
        self.price = price
        self.timestamp = timestamp or datetime.now()
        self.left = None
        self.right = None

class PriceHistoryBST:
    def __init__(self):
        self.root = None

    def insert(self, root, price):
        """Insert a new price into the BST."""
        if root is None:
            return PriceNode(price)
        if price < root.price:
            root.left = self.insert(root.left, price)
        else:
            root.right = self.insert(root.right, price)
        return root

    def inorder(self, root):
        """Return sorted prices (low to high)."""
        if not root:
            return []
        return self.inorder(root.left) + [(root.price, root.timestamp)] + self.inorder(root.right)


# Product class

class Product:
    def __init__(self, product_id, name, base_price, inventory, competitor_price):
        self.product_id = product_id
        self.name = name
        self.base_price = base_price
        self.inventory = inventory
        self.competitor_price = competitor_price
        self.demand = 0
        self.new_price = base_price
        self.price_history = PriceHistoryBST()

    def __repr__(self):
        return f"{self.name}: ${self.new_price:.2f} (Inv: {self.inventory}, Demand: {self.demand})"


# Dynamic Pricing Engine

class DynamicPricingEngine:
    def __init__(self):
        self.products = {}               # Hash table for product data
        self.reprice_queue = []          # Min-heap for urgency scoring (urgency, product_id)

    def add_product(self, product):
        self.products[product.product_id] = product

    def update_market_data(self, product_id, demand_change, competitor_price):
        """Simulate new market conditions."""
        if product_id not in self.products:
            return
        product = self.products[product_id]
        product.demand += demand_change
        product.competitor_price = competitor_price
        urgency = product.demand / max(product.inventory, 1)
        heapq.heappush(self.reprice_queue, (urgency, product_id))

    def calculate_dynamic_price(self, product):
        """Compute new price based on demand and competition."""
        demand_factor = 1 + (0.05 * min(product.demand / max(product.inventory, 1), 5))
        competitor_factor = product.competitor_price / product.base_price
        return round(product.base_price * demand_factor * competitor_factor, 2)

    def reprice_products(self):
        """Process products from heap (highest urgency first)."""
        while self.reprice_queue:
            urgency, pid = heapq.heappop(self.reprice_queue)
            product = self.products[pid]
            new_price = self.calculate_dynamic_price(product)
            product.new_price = new_price
            product.price_history.root = product.price_history.insert(product.price_history.root, new_price)

    def show_price_history(self, product_id):
        """Display all past prices for a given product."""
        product = self.products.get(product_id)
        if not product:
            return []
        history = product.price_history.inorder(product.price_history.root)
        return [f"${p:.2f} on {t.strftime('%H:%M:%S')}" for p, t in history]


# Example Simulation

if __name__ == "__main__":
    engine = DynamicPricingEngine()

    # Add sample products
    p1 = Product(1, "Wireless Mouse", 25.00, 100, 24.50)
    p2 = Product(2, "Mechanical Keyboard", 85.00, 60, 82.00)
    p3 = Product(3, "USB-C Charger", 18.00, 150, 17.80)

    engine.add_product(p1)
    engine.add_product(p2)
    engine.add_product(p3)

    # Simulate 5 pricing cycles
    for i in range(5):
        print(f"\n-- Cycle {i+1} --")
        for pid in [1, 2, 3]:
            demand_change = randint(1, 20)
            competitor_price = round(uniform(15, 90), 2)
            engine.update_market_data(pid, demand_change, competitor_price)

        engine.reprice_products()

        # Display updated prices
        for product in engine.products.values():
            print(product)

    # Show price history for one product
    print("\n Price history for Wireless Mouse:")
    for record in engine.show_price_history(1):
        print(record)
