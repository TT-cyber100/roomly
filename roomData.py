import json
import math
import os
from datetime import date

SAVE_FILE = os.path.join(os.path.dirname(__file__), 'roomData.json')

class Item:
    def __init__(self, name, category='other', quantity=1,
                 price='',notes='', purchaseDate='', url='',photo=''):
        self.name = name.strip()
        self.price = price
        self.quantity = quantity
        self.category = category
        self.notes = notes
        self.purchaseDate = purchaseDate
        self.url = url
        self.photo = photo
        self.checkValues()
    def toDict(self):
        return {'name': self.name, 'category': self.category,
                'quantity': self.quantity, 'price': self.price,
                'notes': self.notes, 'purchaseDate': self.purchaseDate,
                'url':self.url, 'photo':self.photo}
    
    @staticmethod
    def fromDict(d):
        return Item(d['name'], d.get('category', 'other'),
                    d.get('quantity', 1), d.get('price', ''),
                    d.get('notes', ''), d.get('purchaseDate', ''),
                    d.get('url', ''), d.get('photo', ''))
    
    def checkValues(self):
        if self.name == '':
            raise ValueError('Please enter a name!')
        if type(self.quantity) != int or self.quantity < 1:
            raise ValueError('Quantity must be a positive whole number!')
        if self.purchaseDate != '':
            try:
                date.fromisoformat(self.purchaseDate)
            except ValueError:
                raise ValueError('Date must look like YYYY-MM-DD!')
        if self.price != '': # check if it is a valid price
            try:
                priceValue = float(self.price)
            except ValueError:
                raise ValueError('Price must be a number!')
            if not math.isfinite(priceValue):
                raise ValueError('Price must be a normal number!')
            if priceValue < 0:
                raise ValueError('Price cannot be negative!')
            

class Furniture:
    def __init__(self,name, kind, x, y):
        self.name = name
        self.kind = kind
        self.x = x
        self.y = y
        self.items = []
    
    def toDict(self):
        return {'name': self.name, 'kind': self.kind,
                'x': self.x, 'y': self.y, 
                'items': [item.toDict() for item in self.items]}

    @staticmethod
    def fromDict(d):
        furniture = Furniture(d['name'], d.get('kind', 'other'),
                         d['x'], d['y'])
        furniture.items = [Item.fromDict(i) for i in d['items']]
        return furniture


class Room:
    def __init__(self):
        self.furnitureList = []

    def toDict(self):
        return {'furnitures': [f.toDict() for f in self.furnitureList]}

    @staticmethod
    def fromDict(d):
        room = Room()
        room.furnitureList = [Furniture.fromDict(f) for f in d.get('furnitures',[])]
        return room

    def search(self, query):
        query = query.lower().strip()
        results = []
        for furniture in self.furnitureList:
            for item in furniture.items:
                searchText = ' '.join([item.name, item.category,
                                       item.notes, furniture.name])
                if query in searchText.lower():
                    results.append((furniture, item))
        return results

    def getAllItems(self):
        allItems = []
        for furniture in self.furnitureList:
            allItems.extend(furniture.items)
        return allItems

    def summary(self):
        itemCount = 0
        unknownPriceCount = 0
        categoryValues = {}       
        for item in self.getAllItems():
            itemCount += item.quantity
            if item.price == '':
                unknownPriceCount += item.quantity
            else:
                itemValue = float(item.price) * item.quantity
                oldValue = categoryValues.get(item.category, 0)
                categoryValues[item.category] = oldValue + itemValue

        totalValue = sum(categoryValues.values(), 0)
        return itemCount, totalValue, unknownPriceCount, categoryValues


def makeSampleRoom():
    room = Room()
    bed = Furniture('My Bed', 'Bed', 75, 70)
    bed.items.append(Item('Spare sheets', 'Home', 1, '39.90'))
    desk = Furniture('Study Desk', 'Desk', 550, 65)
    desk.items.append(Item('Notebook', 'Stationery', 3, '4.50'))
    desk.items.append(Item('Headphones', 'Electronics', 1, '79.00'))
    room.furnitureList += [bed, desk]
    return room

def saveRoom(room):
    with open(SAVE_FILE, 'w') as file:
        json.dump(room.toDict(), file, indent=2)

def loadRoom():
    if not os.path.exists(SAVE_FILE):     # first run: no file yet
        return makeSampleRoom()
    with open(SAVE_FILE, 'r') as file:
        return Room.fromDict(json.load(file))





