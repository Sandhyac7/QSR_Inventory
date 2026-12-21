class Stock:
   def __init__(self, name, starting, physical, daily_use):
       self.name = name
       self.starting = starting
       self.physical = physical
       self.daily_use = daily_use
       self.incoming = 0
       self.outgoing = 0
   def expected_stock(self):
       return self.starting + self.incoming - self.outgoing
   def difference(self):
       return self.physical - self.expected_stock()
   def reason(self):
       diff = self.difference()
       if diff < 0:
           return "Unrecorded usage, damage, or theft."
       if diff > 0:
           return "Delivery arrived on shelf without being entered in system."
       return ""