"""
PHASE 3 - OPTIMIZED DYNAMIC PRICING ENGINE WITH PRODUCT NAMES
"""

import heapq
from datetime import datetime, timedelta
from random import randint, uniform

# AVL Tree for Price History

class PriceNode:
    def __init__(self, price, reason):
        self.price = price
        self.reason = reason
        self.timestamp = datetime.now()
        self.left = None
        self.right = None
        self.height = 1

class AVLTree:
    def insert(self, root, price, reason):
        if not root:
            return PriceNode(price, reason)
        
        if price < root.price:
            root.left = self.insert(root.left, price, reason)
        else:
            root.right = self.insert(root.right, price, reason)
        
        root.height = 1 + max(self.get_height(root.left), self.get_height(root.right))
        balance = self.get_balance(root)
        
        # Left heavy
        if balance > 1 and price < root.left.price:
            return self.rotate_right(root)
        if balance > 1 and price > root.left.price:
            root.left = self.rotate_left(root.left)
            return self.rotate_right(root)
        # Right heavy
        if balance < -1 and price > root.right.price:
            return self.rotate_left(root)
        if balance < -1 and price < root.right.price:
            root.right = self.rotate_right(root.right)
            return self.rotate_left(root)
        return root

    def get_height(self, node):
        return node.height if node else 0

    def get_balance(self, node):
        return self.get_height(node.left) - self.get_height(node.right) if node else 0

    def rotate_left(self, z):
        y = z.right
        T2 = y.left
        y.left = z
        z.right = T2
        z.height = 1 + max(self.get_height(z.left), self.get_height(z.right))
        y.height = 1 + max(self.get_height(y.left), self.get_height(y.right))
        return y

    def rotate_right(self, z):
        y = z.left
        T3 = y.right
        y.right = z
        z.left = T3
        z.height = 1 + max(self.get_height(z.left), self.get_height(z.right))
        y.height = 1 + max(self.get_height(y.left), self.get_height(y.right))
        return y

    def traverse(self, root):
        if not root:
            return []
        return self.traverse(root.left) + [(root.price, root.reason, root.timestamp)] + self.traverse(root.right)


# Event Log

class EventLog:
    def __init__(self):
        self.log = []

    def record(self, message):
        timestamp = datetime.now().strftime("%H:%M:%S")
        self.log.append(f"[{timestamp}] {message}")

    def get_logs(self):
        return self.log[:]


# Product

class Product:
    def __init__(self, pid, name, base_price, stock):
        self.pid = pid
        self.name = name
        self.base_price = base_price
        self.current_price = base_price
        self.stock = stock
        self.market_demand = 0
        self.competitor_price = base_price
        self.history = AVLTree()
        self.root = None

    def __repr__(self):
        return f"{self.pid}-{self.name} | Price: ${self.current_price:.2f} | Stock: {self.stock} | Demand: {self.market_demand}"


# Product Catalog

class ProductCatalog:
    def __init__(self):
        self.products = {}

    def add(self, product):
        self.products[product.pid] = product

    def get(self, pid):
        return self.products.get(pid)

    def all_products(self):
        return list(self.products.values())

# Repricing Manager (Max-Heap)

class RepricingManager:
    def __init__(self):
        self.queue = []

    def push(self, urgency, pid):
        heapq.heappush(self.queue, (-urgency, pid))

    def pop(self):
        if self.queue:
            return heapq.heappop(self.queue)
        return None

# Pricing Engine

class PricingRulesEngine:
    @staticmethod
    def calculate(product):
        # Demand factor with decay over time
        demand_factor = 1 + (product.market_demand * 0.03)
        # Competitor trend (moving average approximation)
        comp_factor = (0.7 * product.competitor_price + 0.3 * product.base_price) / product.base_price
        # Stock scarcity
        stock_factor = 1 + (0.02 * (50 - min(product.stock, 50)))
        return round(product.base_price * demand_factor * comp_factor * stock_factor, 2)


# Dynamic Pricing System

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
        urgency = product.market_demand / max(product.stock, 1)
        self.repricing.push(urgency, pid)
        self.events.record(f"Updated market for {product.name}")

    def run_repricing(self):
        batch = []
        while True:
            item = self.repricing.pop()
            if not item:
                break
            batch.append(item)
        for urgency, pid in batch:
            product = self.catalog.get(pid)
            new_price = PricingRulesEngine.calculate(product)
            product.current_price = new_price
            product.root = product.history.insert(product.root, new_price, "Phase3 Repricing")
            self.events.record(f"Repriced {product.name} to ${new_price}")

    def show_history(self, pid):
        product = self.catalog.get(pid)
        return product.history.traverse(product.root)

# Simulation

if __name__ == "__main__":
    system = DynamicPricingSystem()
    # Specific products
    products = [
        Product(1, "Gaming Mouse", 30, 80),
        Product(2, "LED Monitor", 120, 40),
        Product(3, "Laptop Stand", 20, 150),
        Product(4, "Mechanical Keyboard", 90, 60),
        Product(5, "Webcam HD", 50, 70),
        Product(6, "USB Hub", 25, 100),
        Product(7, "External SSD", 150, 30),
        Product(8, "Wireless Charger", 40, 80),
        Product(9, "Desk Lamp", 35, 90),
        Product(10, "Ergonomic Chair", 200, 15),
    ]

    for p in products:
        system.add_product(p)

    # Simulate 5 cycles
    for cycle in range(1, 6):
        print(f"\n--- Cycle {cycle} ---")
        for product in products:
            demand = randint(0, 10)
            comp = round(uniform(10, 200), 2)
            system.update_market(product.pid, demand, comp)
        system.run_repricing()
        for product in system.catalog.all_products():
            print(product)

    # Display history for Gaming Mouse
    print("\nGAMING MOUSE PRICE HISTORY:")
    for price, reason, timestamp in system.show_history(1):
        print(f"${price} | {reason} | {timestamp.strftime('%H:%M:%S')}")

    print("\nSYSTEM EVENT LOG:")
    for log in system.events.get_logs():
        print(log)
