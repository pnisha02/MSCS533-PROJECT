"""
PHASE 2 – PROOF OF CONCEPT IMPLEMENTATION
Dynamic Pricing Engine 
"""

import heapq
from datetime import datetime
from random import randint, uniform

# NEW BST IMPLEMENTATION: stores (price, reason)

class PriceNode:
    def __init__(self, price, reason):
        self.price = price
        self.reason = reason
        self.timestamp = datetime.now()
        self.left = None
        self.right = None


class PriceHistoryTree:
    """Binary Search Tree storing price + reason."""
    
    def __init__(self):
        self.root = None

    def insert(self, root, price, reason):
        if root is None:
            return PriceNode(price, reason)

        if price < root.price:
            root.left = self.insert(root.left, price, reason)
        else:
            root.right = self.insert(root.right, price, reason)

        return root

    def traverse(self, root):
        """In-order traversal returning sorted history."""
        if not root:
            return []
        return (
            self.traverse(root.left)
            + [(root.price, root.reason, root.timestamp)]
            + self.traverse(root.right)
        )

# NEW DATA STRUCTURE: FIFO Queue for Event Logs

class EventLog:
    """Simple event queue storing system actions."""
    
    def __init__(self):
        self.log = []

    def record(self, message):
        timestamp = datetime.now().strftime("%H:%M:%S")
        self.log.append(f"[{timestamp}] {message}")

    def get_logs(self):
        return self.log[:]

# PRODUCT CLASS (Redesigned)

class Product:
    def __init__(self, pid, name, base_price, stock):
        self.pid = pid
        self.name = name
        self.base_price = base_price
        self.current_price = base_price
        self.stock = stock
        self.market_demand = 0
        self.competitor_price = base_price

        # NEW: BST storing price + reason
        self.history = PriceHistoryTree()

    def __repr__(self):
        return (
            f"{self.pid} - {self.name} | "
            f"Price: ${self.current_price:.2f} | "
            f"Stock: {self.stock} | Demand: {self.market_demand}"
        )

# HASH TABLE PRODUCT CATALOG (NEW)

class ProductCatalog:
    def __init__(self):
        self.products = {}       # dict = hash table

    def add(self, product):
        self.products[product.pid] = product

    def get(self, pid):
        return self.products.get(pid)

    def all_products(self):
        return list(self.products.values())


# REPRICING MANAGER USING PRIORITY QUEUE (NEW)

class RepricingManager:
    def __init__(self):
        self.queue = []   # heap

    def push(self, urgency, pid):
        heapq.heappush(self.queue, (-urgency, pid))  # max-heap behavior

    def pop(self):
        if self.queue:
            return heapq.heappop(self.queue)
        return None

# NEW PRICING RULE ENGINE

class PricingRulesEngine:
    """New pricing logic, different from Phase-1 version."""

    @staticmethod
    def calculate(product):
        # Demand influence
        demand_factor = 1 + (product.market_demand * 0.03)

        # Competitor influence (new formula)
        comp_factor = (product.competitor_price / product.base_price)

        # Stock penalty (lower stock raises urgency)
        stock_factor = 1 + (0.02 * (50 - min(product.stock, 50)))

        final_price = product.base_price * demand_factor * comp_factor * stock_factor

        return round(final_price, 2)

# COMPLETE NEW ENGINE (Phase-2 PoC)

class DynamicPricingSystem:
    def __init__(self):
        self.catalog = ProductCatalog()
        self.repricing = RepricingManager()
        self.events = EventLog()

    def add_product(self, product):
        self.catalog.add(product)
        self.events.record(f"Added product {product.name}")

    def update_market(self, pid, demand, comp_price):
        product = self.catalog.get(pid)
        if not product:
            return

        product.market_demand += demand
        product.competitor_price = comp_price

        urgency = (product.market_demand / max(product.stock, 1))

        self.repricing.push(urgency, pid)
        self.events.record(f"Updated market data for {product.name}")

    def run_repricing(self):
        item = self.repricing.pop()
        while item:
            urgency, pid = item
            product = self.catalog.get(pid)

            new_price = PricingRulesEngine.calculate(product)

            product.current_price = new_price
            product.history.root = product.history.insert(
                product.history.root,
                new_price,
                reason="Auto-repricing cycle"
            )

            self.events.record(f"Repriced {product.name} to ${new_price}")

            item = self.repricing.pop()

    def show_history(self, pid):
        product = self.catalog.get(pid)
        return product.history.traverse(product.history.root)

# PROOF OF CONCEPT DEMO


if __name__ == "__main__":

    system = DynamicPricingSystem()

    # Create NEW products
    p1 = Product(1, "Gaming Mouse", 30.00, 80)
    p2 = Product(2, "LED Monitor", 120.00, 40)
    p3 = Product(3, "Laptop Stand", 20.00, 150)

    system.add_product(p1)
    system.add_product(p2)
    system.add_product(p3)

    # Simulate 5 cycles of market input
    for cycle in range(1, 6):
        print(f"\n--- Cycle {cycle} ---")

        for pid in [1, 2, 3]:
            demand = randint(0, 10)
            comp = round(uniform(10, 200), 2)

            system.update_market(pid, demand, comp)

        system.run_repricing()

        for product in system.catalog.all_products():
            print(product)

    # Show price history
    print("\nGAMING MOUSE PRICE HISTORY:")
    for price, reason, time in system.show_history(1):
        print(f"${price} | {reason} | {time.strftime('%H:%M:%S')}")

    print("\nSYSTEM EVENT LOG:")
    for entry in system.events.get_logs():
        print(entry)

