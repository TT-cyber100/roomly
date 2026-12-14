from cmu_graphics import *
from roomData import *
from PIL import Image, ImageOps
import os
from datetime import date
import math
import random
import time
from handTracker import HandTracker
from photoTools import chooseImageFile, makeItemPhoto, PHOTO_FOLDER
IMAGE_FOLDER = os.path.join(os.path.dirname(__file__), 'images')


#############exempt code#################
def loadImage(fileName, targetWidth=None):
    path = os.path.join(IMAGE_FOLDER, fileName)
    picture = Image.open(path)
    if targetWidth != None:
        scale = targetWidth / picture.width
        newHeight = int(picture.height * scale)
        picture = picture.resize((targetWidth, newHeight))
    return CMUImage(picture)
#############exempt code#################

# ======================================================
# Colors
# ======================================================
BG     = rgb(255, 241, 224)   # cream background
INK    = rgb(74, 53, 80)   #text and outlines
SOFT   = rgb(115, 90, 122)    # secondary text (darker, easier to read)
SHADOW = rgb(110, 84, 118)
PAPER  = rgb(255, 250, 240)
GREY      = rgb(238, 230, 238)    # disabled button
GREY_TEXT = rgb(185, 169, 189)
PINK,  PINK_L  = rgb(255, 143, 177), rgb(255, 208, 223)
MINT,  MINT_L  = rgb(127, 216, 184), rgb(205, 242, 226)
SKY,   SKY_L   = rgb(143, 205, 240), rgb(214, 239, 251)
SUN,   SUN_L   = rgb(255, 211, 107), rgb(255, 241, 189)
LILAC, LILAC_L = rgb(195, 174, 240), rgb(232, 222, 250)
PEACH, PEACH_L = rgb(255, 185, 138), rgb(255, 227, 207)
FLOOR_COLOR = rgb(247, 217, 176)
FLOOR_LINE  = rgb(233, 199, 150)

# ======================================================
# main layout
# ======================================================

# The layout was designed for a 1440 x 820 window. The real window can be any
# size (e.g. full screen): updateLayout(app) moves and scales things to fit.
DESIGN_WIDTH = 1440
DESIGN_HEIGHT = 820
PANEL_WIDTH = 240
PANEL_TOP = 90
LIST_TOP = PANEL_TOP + 50         
ROW_HEIGHT = 40
PANEL_BUTTONS_HEIGHT = 250        # space for the buttons at the bottom of a panel
DETAILS_HEIGHT = 210              # the yellow item details box
# how many rows fit in each list depends on the window height: see updateLayout

# ---- photos  constant----
PHOTO_SIZE = 140 #140 * 140 square
CARD_WIDTH = PHOTO_SIZE + 36
CARD_HEIGHT = PHOTO_SIZE + 50
ITEM_COLORS = [PINK_L, MINT_L, SKY_L, SUN_L, LILAC_L, PEACH_L]

# ---- items shown in the room area ----
# (the right / bottom edges and the number of columns depend on the window
#  size, so they live in app: see updateLayout)
ITEMS_AREA_LEFT = 20 + PANEL_WIDTH + 10
ITEMS_AREA_TOP = 80

CARD_GAP = 16
CARD_GRID_TOP_MARGIN = 80   # empty space between the top of the items area and the first row of cards
CARD_GRID_TOP = ITEMS_AREA_TOP + CARD_GRID_TOP_MARGIN
#############################

def shorten(text, maxLength):
    if len(text) > maxLength:
        return text[:maxLength - 3] + '...'
    return text

def drawPanel(left, top, width, height, title, titleColor):
    drawRect(left + 5, top + 5, width, height, fill=SHADOW)
    drawRect(left, top, width, height, fill=PAPER, border=INK, borderWidth=3)
    drawRect(left, top, width, 40, fill=titleColor, border=INK, borderWidth=3)
    drawLabel(shorten(title, 18), left + 14, top + 20, align='left',
              size=16, bold=True, fill=INK, font='monospace')

def drawFurniturePanel(app):
    left = 20
    drawPanel(left, PANEL_TOP, PANEL_WIDTH, app.height - 100 - PANEL_TOP,
              'My Room', PINK_L)
    furnitureList = app.room.furnitureList
    for index in range(min(len(furnitureList), app.maxFurnitureRows)):
        furniture = furnitureList[index]
        rowTop = LIST_TOP + index * ROW_HEIGHT
        if furniture == app.selectedFurniture:
            drawRect(left + 8, rowTop, PANEL_WIDTH - 16, ROW_HEIGHT - 4,
                     fill=PINK_L)
        drawLabel(shorten(furniture.name, 18), left + 20,
                  rowTop + ROW_HEIGHT / 2 - 2, align='left', size=14,
                  fill=INK, font='monospace', bold=True)

    if app.selectedFurniture != None:
        hasSelection = True
    else:
        hasSelection = False
    app.addFurnitureButton.draw(app.mouseX, app.mouseY)
    app.renameButton.draw(app.mouseX, app.mouseY, hasSelection)
    app.changeKindButton.draw(app.mouseX, app.mouseY, hasSelection)
    app.deleteFurnitureButton.draw(app.mouseX, app.mouseY, hasSelection)


def drawItemPanel(app):
    left = app.width - 20 - PANEL_WIDTH
    if isSearching(app):
        drawSearchResultsPanel(app)
        return
    if app.selectedFurniture == None:
        title = 'Items'
    else:
        title = app.selectedFurniture.name
    drawPanel(left, PANEL_TOP, PANEL_WIDTH, app.height - 100 - PANEL_TOP,
              title, MINT_L)

    if app.selectedFurniture == None:
        drawLabel('Select a furniture', left + PANEL_WIDTH / 2, LIST_TOP + 30,
                  size=13, fill=INK, font='monospace', bold=True)
    else:
        items = app.selectedFurniture.items
        if len(items) == 0:
            drawLabel('No items yet', left + PANEL_WIDTH / 2, LIST_TOP + 30,
                      size=13, fill=INK, font='monospace', bold=True)
        for index in range(min(len(items), app.maxItemRows)):
            item = items[index]
            rowTop = LIST_TOP + index * ROW_HEIGHT
            if item == app.selectedItem:
                drawRect(left + 8, rowTop, PANEL_WIDTH - 16, ROW_HEIGHT - 4,
                         fill=SUN_L)
            rowCenterY = rowTop + ROW_HEIGHT / 2 - 2
            drawLabel(shorten(item.name, 14), left + 20, rowCenterY,
                      align='left', size=14, fill=INK, font='monospace', bold=True)
            drawLabel(f'x{item.quantity}', left + PANEL_WIDTH - 20, rowCenterY,
                      align='right', size=14, bold=True, fill=INK,
                      font='monospace')

    detailsTop = LIST_TOP + app.maxItemRows * ROW_HEIGHT + 10
    drawItemDetails(app, left, detailsTop)
    app.deleteItemButton.draw(app.mouseX, app.mouseY, app.selectedItem != None)
    app.addItemButton.draw(app.mouseX, app.mouseY, app.selectedFurniture != None)
    app.editItemButton.draw(app.mouseX, app.mouseY, app.selectedItem != None)

def drawItemDetails(app, left, top):
    drawRect(left + 10, top, PANEL_WIDTH - 20, DETAILS_HEIGHT, fill=SUN_L,
             border=INK, borderWidth=2)
    if app.selectedItem == None:
        drawLabel('Click an item', left + PANEL_WIDTH / 2, top + 30,
                  size=13, fill=SOFT, font='monospace', bold=True)
        return
    item = app.selectedItem
    lines = [item.name,
             f'Category: {item.category}',
             f'Quantity: {item.quantity}',
             f'Price: {item.price or "unknown"}',
             f'Bought: {item.purchaseDate or "-"}',
             f'Notes: {item.notes or "-"}']
    for index in range(len(lines)):
        drawLabel(shorten(lines[index], 22), left + 22, top + 22 + index * 32,
                  align='left', size=13, bold=True, fill=INK,
                  font='monospace')


def addFurniture(app):
    name = app.getTextInput('Name of the new furniture:')
    if name and name.strip() != '':
        newFurniture = Furniture(name.strip(), 'Storage box', 350, 230)
        app.room.furnitureList.append(newFurniture)
        selectFurniture(app, newFurniture)
        saveRoom(app.room)
        app.statusMessage = f'Added {newFurniture.name}!'

def renameFurniture(app):
    name = app.getTextInput(f'New name for {app.selectedFurniture.name}:')
    if name and name.strip() != '':
        app.selectedFurniture.name = name.strip()
        saveRoom(app.room)
        app.statusMessage = 'Renamed and saved!'

def changeFurnitureKind(app):
    furniture = app.selectedFurniture
    kinds = list(FURNITURE_SIZES)          
    if furniture.kind in kinds:
        nextIndex = (kinds.index(furniture.kind) + 1) % len(kinds)
    else:
        nextIndex = 0                      
    furniture.kind = kinds[nextIndex]
    width, depth = getFurnitureSize(furniture)  
    furniture.x = max(0, min(FLOOR_WIDTH - width, furniture.x))
    furniture.y = max(0, min(FLOOR_DEPTH - depth, furniture.y))
    saveRoom(app.room)
    app.statusMessage = f'{furniture.name} is now a {furniture.kind}'

def deleteFurniture(app):
    deletedName = app.selectedFurniture.name
    app.room.furnitureList.remove(app.selectedFurniture)
    selectFurniture(app, None)
    saveRoom(app.room)
    app.statusMessage = f'Deleted {deletedName}'

def deleteItem(app):
    deletedName = app.selectedItem.name
    app.selectedFurniture.items.remove(app.selectedItem)
    app.selectedItem = None
    saveRoom(app.room)
    app.statusMessage = f'Deleted {deletedName}'

# ======================================================
# Item form layout
# ======================================================
FORM_WIDTH = 640
FORM_HEIGHT = 600

FIELD_MARGIN = 20                                
RIGHT_COLUMN_OFFSET = 330                        
HALF_WIDTH = 290
FORM_FIELD_ORDER = ['name', 'category', 'quantity', 'price',
                    'purchaseDate', 'notes']    

def openItemForm(app, item=None):
    app.editingItem = item
    app.formError = ''
    if item == None:
        name, category, quantity = '', 'other', '1'
        price, purchaseDate, notes = '', '', ''
        app.formPhoto = ''
    else:
        name, category, quantity = item.name, item.category, str(item.quantity)
        price, purchaseDate, notes = item.price, item.purchaseDate, item.notes
        app.formPhoto = item.photo

    app.formBoxes = {           
        'name':         TextBox('Item name *', 0, 0, 0, name),
        'category':     TextBox('Category', 0, 0, 0, category),
        'quantity':     TextBox('Quantity *', 0, 0, 0, quantity, maxLength=5),
        'price':        TextBox('Price', 0, 0, 0, price, maxLength=12),
        'purchaseDate': TextBox('Bought (YYYY-MM-DD)', 0, 0, 0, purchaseDate,
                                maxLength=10),
        'notes':        TextBox('Notes', 0, 0, 0, notes, maxLength=80),
    }
    placeFormBoxes(app)
    app.focusedField = 'name'
    app.screen = 'itemForm'


def getFormBoxPlaces(app):
    fieldLeft = app.formLeft + FIELD_MARGIN
    rightColumn = app.formLeft + RIGHT_COLUMN_OFFSET
    top = app.formTop
    return {
        'name':         (fieldLeft, top + 80, 600),
        'category':     (fieldLeft, top + 160, HALF_WIDTH),
        'quantity':     (rightColumn + 50, top + 160, 190),
        'price':        (fieldLeft, top + 240, HALF_WIDTH),
        'purchaseDate': (rightColumn, top + 240, 200),
        'notes':        (fieldLeft, top + 320, HALF_WIDTH),
    }

def placeFormBoxes(app):
    for fieldName, (left, top, width) in getFormBoxPlaces(app).items():
        if fieldName in app.formBoxes:
            box = app.formBoxes[fieldName]
            box.left, box.top, box.width = left, top, width

def makeFormButtons(app):
    formLeft, formTop = app.formLeft, app.formTop
    rightColumn = formLeft + RIGHT_COLUMN_OFFSET
    return {
        'minus': Button('-', rightColumn + 20, formTop + 180, 40, 40,
                        PEACH, PEACH_L, 18),
        'plus':  Button('+', rightColumn + 270, formTop + 180, 40, 40,
                        MINT, MINT_L, 18),
        'today': Button('Today', rightColumn + 250, formTop + 260, 80, 40,
                        SKY, SKY_L, 14),
        'cancel': Button('Cancel', formLeft + 160, formTop + 540, 200, 46,
                         LILAC_L, LILAC, 16),
        'save':   Button('Save item', formLeft + 480, formTop + 540, 200, 46,
                         PINK, PINK_L, 16),
        'choosePhoto': Button('Choose photo', rightColumn + 205, formTop + 340,
                              170, 40, SKY, SKY_L, 14),
        'removePhoto': Button('Remove photo', rightColumn + 205, formTop + 390,
                              170, 40, PEACH, PEACH_L, 14),
    }

def drawItemForm(app):
    drawRect(0, 0, app.width, app.height, fill=INK, opacity=45)   # dim the room
    if app.editingItem == None:
        title, titleColor = 'Add an item', MINT_L
    else:
        title, titleColor = 'Edit item', SUN_L
    formLeft, formTop = app.formLeft, app.formTop
    fieldLeft = formLeft + FIELD_MARGIN
    rightColumn = formLeft + RIGHT_COLUMN_OFFSET
    drawPanel(formLeft, formTop, FORM_WIDTH, FORM_HEIGHT, title, titleColor)

    for fieldName in app.formBoxes:
        app.formBoxes[fieldName].draw(fieldName == app.focusedField)

    furniture = app.selectedFurniture       # the item always goes here
    drawLabel('Location', fieldLeft, formTop + 388, align='left', size=13,
              bold=True, fill=INK, font='monospace')
    drawLabel(shorten(furniture.name, 30), fieldLeft + HALF_WIDTH / 2,
              formTop + 420,
              size=16, bold=True, fill=INK, font='monospace')

    if app.formError != '':
        drawLabel(app.formError, formLeft + FORM_WIDTH / 2, formTop + 475,
                  size=14,
                  bold=True, fill=PINK, font='monospace')

    drawLabel('Photo', rightColumn, formTop + 303, align='left', size=13,
              bold=True, fill=INK, font='monospace')
    drawPhoto(app, app.formPhoto, app.formBoxes['name'].text,
              rightColumn + 55, formTop + 365)

    for button in app.formButtons.values():
        button.draw(app.mouseX, app.mouseY)

def saveItemForm(app):
    boxes = app.formBoxes
    try:
        quantity = int(boxes['quantity'].text)
    except ValueError:
        app.formError = 'Quantity must be a positive whole number!'
        return
    try:
        newItem = Item(name=boxes['name'].text,
                       category=boxes['category'].text.strip() or 'other',
                       quantity=quantity,
                       price=boxes['price'].text.strip(),
                       notes=boxes['notes'].text.strip(),
                       purchaseDate=boxes['purchaseDate'].text.strip(),
                       photo=app.formPhoto)
    except ValueError as error:
        app.formError = str(error)          # show checkValues()'s message
        return

    furniture = app.selectedFurniture
    oldItem = app.editingItem
    if oldItem is None:
        furniture.items.append(newItem)                 # new item: add it
    else:
        index = furniture.items.index(oldItem)
        furniture.items[index] = newItem                # edited item: replace

    selectFurniture(app, furniture)
    app.selectedItem = newItem
    saveRoom(app.room)
    app.statusMessage = f'Saved {newItem.name} in {furniture.name}!'
    app.screen = 'room'

def closeItemForm(app):
    app.screen = 'room'

# ======================================================
# search items
# ======================================================
SEARCH_WIDTH = 320
SEARCH_TOP = 30
SEARCH_ROW_HEIGHT = 50                           

def isSearching(app):
    return app.searchBox.text.strip() != ''

def getSearchResults(app):
    if not isSearching(app):
        return []
    return app.room.search(app.searchBox.text)

def getMatchingFurniture(app):
    matchingFurniture = []
    for furniture, item in getSearchResults(app):
        if furniture not in matchingFurniture:
            matchingFurniture.append(furniture)
    return matchingFurniture

def drawSearchBar(app):
    app.searchBox.draw(app.isSearchFocused)
    if app.searchBox.text == '' and not app.isSearchFocused:
        drawLabel('Type to find an item...', app.searchBox.left + 10,
                  SEARCH_TOP + TEXTBOX_HEIGHT / 2, align='left', size=14,
                  fill=SOFT, font='monospace', bold=True)

def drawSearchResultsPanel(app):
    left = app.width - 20 - PANEL_WIDTH
    results = getSearchResults(app) # result is a list of tuple
    drawPanel(left, PANEL_TOP, PANEL_WIDTH, app.height - 100 - PANEL_TOP,
              f'Results ({len(results)})', SUN_L)

    if len(results) == 0:
        drawLabel('Nothing found', left + PANEL_WIDTH / 2, LIST_TOP + 30,
                  size=13, fill=SOFT, font='monospace', bold=True)
        return

    for index in range(min(len(results), app.maxSearchRows)):
        furniture, item = results[index]
        rowTop = LIST_TOP + index * SEARCH_ROW_HEIGHT
        drawRect(left + 8, rowTop, PANEL_WIDTH - 16, SEARCH_ROW_HEIGHT - 6,
                 fill=PAPER, border=SOFT, borderWidth=1)
        drawLabel(shorten(item.name, 18), left + 18, rowTop + 15,
                  align='left', size=14, bold=True, fill=INK, font='monospace')
        drawLabel(shorten(f'in {furniture.name}', 22), left + 18, rowTop + 32,
                  align='left', size=12, fill=SOFT, font='monospace', bold=True)


# ======================================================
# draw 3D room 
# ======================================================

FLOOR_WIDTH = 900        # room size in world units
FLOOR_DEPTH = 660


FURNITURE_SIZES = {      
    'Bed':         (150, 190),
    'Desk':        (170, 100),
    'Wardrobe':    (170, 100),
    'Bookshelf':   (170, 100),
    'Storage box': (170, 100),
}
def getFurnitureSize(furniture):
    return FURNITURE_SIZES.get(furniture.kind,(170, 100))


DESIGN_ISO_SCALE = 0.78              
HEIGHT_SCALE = 0.86                  
WALL_HEIGHT = 180
ROOM_CENTER_X = FLOOR_WIDTH / 2
ROOM_CENTER_Y = FLOOR_DEPTH / 2

FURNITURE_HEIGHTS = {
    'Bed': 76, 
    'Desk': 118, 
    'Wardrobe': 178,
    'Bookshelf': 160, 
    'Storage box': 86,
}
FURNITURE_COLORS_3D = {     
    'Bed':         (PINK_L,  PINK),
    'Desk':        (SUN_L,   SUN),
    'Wardrobe':    (MINT_L,  MINT),
    'Bookshelf':   (PEACH_L, PEACH),
    'Storage box': (LILAC_L, LILAC),
}
WALLS = [   
    ((0, 0), (FLOOR_WIDTH, 0), (0, 1), rgb(255, 213, 225)),
    ((0, 0), (0, FLOOR_DEPTH), (1, 0), rgb(211, 242, 227)),
    ((0, FLOOR_DEPTH), (FLOOR_WIDTH, FLOOR_DEPTH), (0, -1), rgb(232, 222, 250)),
    ((FLOOR_WIDTH, 0), (FLOOR_WIDTH, FLOOR_DEPTH), (-1, 0), rgb(255, 230, 208)),
]

def rotateAroundCenter(app, worldX, worldY):
    dx = worldX - ROOM_CENTER_X
    dy = worldY - ROOM_CENTER_Y
    cosAngle, sinAngle = math.cos(app.angle), math.sin(app.angle)
    u = cosAngle * dx - sinAngle * dy
    v = sinAngle * dx + cosAngle * dy
    return u, v


def project(app, worldX, worldY, worldZ=0):
    u, v = rotateAroundCenter(app, worldX, worldY)
    cameraX = (u - v) / 2 ** 0.5              
    cameraY = (u + v) / 2 ** 0.5              
    cameraY = cameraY * 0.5
    screenX = app.isoCenterX + cameraX * app.isoScale
    screenY = (app.isoCenterY + cameraY * app.isoScale
               - worldZ * HEIGHT_SCALE * app.isoScale)
    return screenX, screenY

def unproject(app, screenX, screenY):
    cameraX = (screenX - app.isoCenterX) / app.isoScale    
    cameraY = (screenY - app.isoCenterY) / app.isoScale
    cameraY = cameraY / 0.5                             
    u = (cameraX + cameraY) / 2 ** 0.5                        
    v = (cameraY - cameraX) / 2 ** 0.5                        
    cosAngle, sinAngle = math.cos(app.angle), math.sin(app.angle)
    worldX = ROOM_CENTER_X + cosAngle * u + sinAngle * v
    worldY = ROOM_CENTER_Y - sinAngle * u + cosAngle * v
    return worldX, worldY

def isFacingViewer(app, directionX, directionY):
    cosAngle, sinAngle = math.cos(app.angle), math.sin(app.angle)
    directionU = cosAngle * directionX - sinAngle * directionY
    directionV = sinAngle * directionX + cosAngle * directionY
    return directionU + directionV > 0.001

def getBoxFaces(app, furniture):
    x, y = furniture.x, furniture.y
    width, depth = getFurnitureSize(furniture)
    height = FURNITURE_HEIGHTS.get(furniture.kind, 86)
    topColor, sideColor = FURNITURE_COLORS_3D.get(
        furniture.kind, FURNITURE_COLORS_3D['Storage box'])

    sides = [  
        ('front', (0, 1),  (x, y + depth),         (x + width, y + depth)),
        ('back',  (0, -1), (x + width, y),         (x, y)),
        ('right', (1, 0),  (x + width, y + depth), (x + width, y)),
        ('left',  (-1, 0), (x, y),                 (x, y + depth)),
    ]
    faces = []
    for faceName, direction, cornerA, cornerB in sides:
        if isFacingViewer(app, direction[0], direction[1]):
            corners = [project(app, cornerA[0], cornerA[1], 0),
                       project(app, cornerB[0], cornerB[1], 0),
                       project(app, cornerB[0], cornerB[1], height),
                       project(app, cornerA[0], cornerA[1], height)]
            faces.append((corners, sideColor, faceName))

    top = [project(app, x, y, height),
           project(app, x + width, y, height),
           project(app, x + width, y + depth, height),
           project(app, x, y + depth, height)]
    faces.append((top, topColor, 'top'))   # the top is always visible
    return faces

def getDepth(app, furniture):
    width, depth = getFurnitureSize(furniture)
    u, v = rotateAroundCenter(app, furniture.x + width / 2,
                              furniture.y + depth / 2)
    return u + v


def getDrawOrder(app):
    depthAndIndex = []
    for index in range(len(app.room.furnitureList)):
        furniture = app.room.furnitureList[index]
        depthAndIndex.append((getDepth(app, furniture), index))
    depthAndIndex.sort()                     # sorts by depth first
    drawOrder = []
    for depth, index in depthAndIndex:
        drawOrder.append(app.room.furnitureList[index])
    return drawOrder

def drawFace(points, fill, borderColor, borderWidth, opacity=100):
    flatPoints = []
    for x, y in points:
        flatPoints.extend([x, y])        # [(1, 2), (3, 4)] -> [1, 2, 3, 4]
    drawPolygon(*flatPoints, fill=fill, border=borderColor,
                borderWidth=borderWidth, opacity=opacity)


def drawRoom3D(app):
    drawFloor3D(app)
    drawWalls3D(app)
    furnitureFarToNear = getDrawOrder(app)
    for furniture in furnitureFarToNear:
        drawFurniture3D(app, furniture)
    for furniture in furnitureFarToNear:
        drawNameTag3D(app, furniture)

def drawFloor3D(app):
    corners = [project(app, 0, 0), project(app, FLOOR_WIDTH, 0),
               project(app, FLOOR_WIDTH, FLOOR_DEPTH),
               project(app, 0, FLOOR_DEPTH)]
    drawFace(corners, FLOOR_COLOR, INK, 4)
    for worldY in range(55, FLOOR_DEPTH, 55):              # wooden planks
        x1, y1 = project(app, 0, worldY)
        x2, y2 = project(app, FLOOR_WIDTH, worldY)
        drawLine(x1, y1, x2, y2, fill=FLOOR_LINE)

def drawWalls3D(app):
    for start, end, direction, color in WALLS:
        if isFacingViewer(app, direction[0], direction[1]):   # 2 back walls
            corners = [project(app, start[0], start[1], 0),
                       project(app, end[0], end[1], 0),
                       project(app, end[0], end[1], WALL_HEIGHT),
                       project(app, start[0], start[1], WALL_HEIGHT)]
            drawFace(corners, color, INK, 3)

def drawFurniture3D(app, furniture):
    isSearchMatch = furniture in getMatchingFurniture(app)
    isDimmed = isSearching(app) and not isSearchMatch
    if furniture == app.selectedFurniture:
        borderColor, borderWidth = PINK, 4
    elif isSearchMatch:
        borderColor, borderWidth = SUN, 4
    else:
        borderColor, borderWidth = INK, 2
    if isDimmed:
        opacity = 30
    else:
        opacity = 100
    for points, color, faceName in getBoxFaces(app, furniture):
        drawFace(points, color, None, borderWidth, opacity)       # color first
        drawFaceTexture(app, furniture.kind, points, faceName, opacity)
        drawFace(points, None, borderColor, borderWidth, opacity) # border last

def drawNameTag3D(app, furniture):
    width, depth = getFurnitureSize(furniture)
    height = FURNITURE_HEIGHTS.get(furniture.kind, 86)
    tagX, tagY = project(app, furniture.x + width / 2,
                         furniture.y + depth / 2, height)
    tagY -= 25                                  
    text = shorten(furniture.name, 16)
    tagWidth = len(text) * 10 + 20             
    if furniture == app.selectedFurniture:
        fillColor = SUN_L
    else:
        fillColor = PAPER
    drawRect(tagX - tagWidth / 2, tagY - 14, tagWidth, 28, fill=fillColor,
             border=INK, borderWidth=2)
    drawLabel(text, tagX, tagY, size=13, bold=True, fill=INK, font='monospace')
    

def pointInPolygon(x, y, points):
    crossCount = 0
    for i in range(len(points)):
        x1, y1 = points[i]
        x2, y2 = points[i - 1]        
        if (y1 > y) != (y2 > y):       
            crossX = x1 + (y - y1) * (x2 - x1) / (y2 - y1)
            if x < crossX:              
                crossCount += 1
    return crossCount % 2 == 1


def findFurnitureUnderMouse(app, mouseX, mouseY):
    for furniture in reversed(getDrawOrder(app)):     # nearest first
        for points, color, faceName in getBoxFaces(app, furniture):
            if pointInPolygon(mouseX, mouseY, points):
                return furniture
    return None

def mouseToFloor(app, mouseX, mouseY):
    return unproject(app, mouseX, mouseY)



#########################exempt code below(furniture picture)############################

FURNITURE_TEXTURE_FOLDER = os.path.join(IMAGE_FOLDER, 'furniture')
TEXTURE_MAX_SIZE = 400        # big drawings are shrunk so warping stays fast
MAX_WARPED_FACES = 300        # forget old warped pictures after this many

def loadFurnitureTextures():
    # returns {(kind, 'top' / 'front' / 'side'): PIL picture}
    textures = {}
    for kind in FURNITURE_HEIGHTS:
        filePrefix = kind.lower().replace(' ', '_')     # 'Storage box' -> 'storage_box'
        for textureName in ['top', 'front', 'side']:
            path = os.path.join(FURNITURE_TEXTURE_FOLDER,
                                f'{filePrefix}_{textureName}.png')
            if os.path.exists(path):
                picture = Image.open(path).convert('RGBA')
                picture.thumbnail((TEXTURE_MAX_SIZE, TEXTURE_MAX_SIZE))
                textures[(kind, textureName)] = picture
    return textures

def getFaceTexture(app, kind, faceName):
    if faceName == 'top':
        return app.furnitureTextures.get((kind, 'top'))
    if faceName == 'front' and (kind, 'front') in app.furnitureTextures:
        return app.furnitureTextures[(kind, 'front')]
    return app.furnitureTextures.get((kind, 'side'))

def warpTexture(picture, topLeft, topRight, bottomLeft):
    # Stretches the picture so its corners land on these screen points.
    # The view has no perspective, so every face is a parallelogram, and
    # an AFFINE transform (stretch + slant) fits it exactly.
    # Returns (image, offsetX, offsetY): draw it at topLeft + offset.
    rightX, rightY = topRight[0] - topLeft[0], topRight[1] - topLeft[1]
    downX, downY = bottomLeft[0] - topLeft[0], bottomLeft[1] - topLeft[1]
    cornerXs = [0, rightX, downX, rightX + downX]
    cornerYs = [0, rightY, downY, rightY + downY]
    offsetX, offsetY = min(cornerXs), min(cornerYs)
    width = math.ceil(max(cornerXs) - offsetX)
    height = math.ceil(max(cornerYs) - offsetY)
    det = rightX * downY - downX * rightY
    if width < 2 or height < 2 or abs(det) < 0.001:
        return None                               # face is seen edge-on
    # PIL asks the opposite question: for each pixel (X, Y) of the result,
    # which pixel (u, v) of the picture goes there?  Solving
    #   X + offsetX = a * rightX + b * downX
    #   Y + offsetY = a * rightY + b * downY
    # for a, b (0 to 1 across the picture) gives u = a * width, v = b * height
    pictureWidth, pictureHeight = picture.size
    scaleU, scaleV = pictureWidth / det, pictureHeight / det
    coefficients = (
        downY * scaleU, -downX * scaleU,
        (downY * offsetX - downX * offsetY) * scaleU,
        -rightY * scaleV, rightX * scaleV,
        (rightX * offsetY - rightY * offsetX) * scaleV)
    warped = picture.transform((width, height), Image.AFFINE, coefficients,
                               resample=Image.BILINEAR)
    return CMUImage(warped), offsetX, offsetY

def getFaceCorners(corners, faceName):
    if faceName == 'top':        
        return corners[0], corners[1], corners[3]
    else:                        
        return corners[3], corners[2], corners[0]

def getWarpedFaceKey(app, kind, faceName):
    return (kind, faceName, int(app.angle * 1000))   # angle to 0.001 precision

def makeWarpedFace(app, kind, corners, faceName):
    texture = getFaceTexture(app, kind, faceName)
    if texture == None:
        return None
    topLeft, topRight, bottomLeft = getFaceCorners(corners, faceName)
    return warpTexture(texture, topLeft, topRight, bottomLeft)

def updateWarpedFaces(app):
    # Called by onStep and onMouseDrag, NOT by redrawAll: cmu_graphics does
    # not allow changing app inside redrawAll. Warps every visible face for
    # the current angle, so redrawAll only has to read app.warpedFaces.
    if len(app.warpedFaces) > MAX_WARPED_FACES:
        app.warpedFaces = {}
    for furniture in app.room.furnitureList:
        for corners, color, faceName in getBoxFaces(app, furniture):
            key = getWarpedFaceKey(app, furniture.kind, faceName)
            if key not in app.warpedFaces:
                app.warpedFaces[key] = makeWarpedFace(app, furniture.kind,
                                                      corners, faceName)

def drawFaceTexture(app, kind, corners, faceName, opacity):
    key = getWarpedFaceKey(app, kind, faceName)
    if key in app.warpedFaces:
        warped = app.warpedFaces[key]
    else:                     # not ready yet: warp it now, but don't store it
        warped = makeWarpedFace(app, kind, corners, faceName)
    if warped != None:
        image, offsetX, offsetY = warped
        topLeft = getFaceCorners(corners, faceName)[0]
        drawImage(image, topLeft[0] + offsetX, topLeft[1] + offsetY,
                  opacity=opacity)
#########################exempt code above############################

# ======================================================
# Button
# ======================================================
class Button:
    def __init__(self, text, centerX, centerY, width, height,
                 color, hoverColor, textSize=16):
        self.text = text
        self.left = centerX - width / 2
        self.top = centerY - height / 2
        self.width = width
        self.height = height
        self.color = color
        self.textSize = textSize
        self.hoverColor = hoverColor

    def contains(self, x, y):
        return (self.left <= x <= self.left + self.width and
                self.top <= y <= self.top + self.height)

    def draw(self, mouseX, mouseY, isEnabled=True):
        if not isEnabled:
            fillColor, textColor, borderColor = GREY, GREY_TEXT, GREY_TEXT
        elif self.contains(mouseX, mouseY):
            fillColor, textColor, borderColor = self.hoverColor, INK, INK
        else:
            fillColor, textColor, borderColor = self.color, INK, INK
        drawRect(self.left, self.top, self.width, self.height,
                 fill=fillColor, border=borderColor, borderWidth=3)
        drawLabel(self.text, self.left + self.width / 2,
                  self.top + self.height / 2, size=self.textSize,
                  bold=True, fill=textColor, font='monospace')

# ======================================================
# TextBox: a box you can click and type into
# ======================================================
INPUT_BG = rgb(255, 253, 247)
TEXTBOX_HEIGHT = 40

class TextBox:
    def __init__(self, label, left, top, width, text='', maxLength=40):
        self.label = label
        self.left = left
        self.top = top
        self.width = width
        self.text = text
        self.maxLength = maxLength

    def contains(self, x, y):
        return (self.left <= x <= self.left + self.width and
                self.top <= y <= self.top + TEXTBOX_HEIGHT)

    def typeKey(self, key):
        if key == 'backspace':
            self.text = self.text[:-1]
        elif len(self.text) >= self.maxLength:
            return
        elif key == 'space':
            self.text += ' '
        elif len(key) == 1:
            self.text += key

    def draw(self, isFocused):
        drawLabel(self.label, self.left, self.top - 12, align='left',
                  size=13, bold=True, fill=INK, font='monospace')
        if isFocused:
            borderColor = PINK
        else:
            borderColor = INK
        drawRect(self.left, self.top, self.width, TEXTBOX_HEIGHT,
                 fill=INPUT_BG, border=borderColor, borderWidth=3)

        shownText = self.text
        if isFocused:
            shownText += '|'                          # the typing cursor
        maxChars = int((self.width - 20) / 9)         # about 9 px per letter
        if len(shownText) > maxChars:
            shownText = shownText[-maxChars:]         # long text: show the end
        drawLabel(shownText, self.left + 10, self.top + TEXTBOX_HEIGHT / 2,
                  align='left', size=15, fill=INK, font='monospace', bold=True)



# ======================================================
# small cat 
# ======================================================


CAT_FOLDER = os.path.join(IMAGE_FOLDER, 'cats')
CAT_MAX_WIDTH = 110              # each cat is shrunk to fit in this box
CAT_MAX_HEIGHT = 80
CAT_SPEED = 1.5                  # pixels per step (60 steps every second)
CAT_TURN_PAUSE = 40              
CAT_WALL_MARGIN = 20             # gap between the cat and the window edge
CAT_REST_CHANCE = 0.002          # chance per step that the cat stops to rest
CAT_REST_MIN_STEPS = 60          # shortest rest (1 second)
CAT_REST_MAX_STEPS = 150         # longest rest (2.5 seconds)
CAT_STEPS_PER_FRAME = 8          # show each walking picture for 8 steps
# the "choose a cat" window
THUMB_SIZE = 64
CAT_MENU_COLUMNS = 4
CAT_MENU_GAP = 10
CAT_MENU_TITLE_HEIGHT = 36


class CatSkin:
    def __init__(self, folder):
        pictures = []
        nextFrameNumber = 1
        while os.path.exists(os.path.join(folder, f'{nextFrameNumber}.png')):
            path = os.path.join(folder, f'{nextFrameNumber}.png')
            pictures.append(Image.open(path).convert('RGBA'))
            nextFrameNumber += 1
        first = pictures[0]
        scale = min(CAT_MAX_WIDTH / first.width, CAT_MAX_HEIGHT / first.height)  # scale to fit 110 * 80
        self.width = int(first.width * scale)
        self.height = int(first.height * scale)
        self.framesRight = []
        self.framesLeft = []
        for picture in pictures:
            small = picture.resize((self.width, self.height))
            self.framesRight.append(CMUImage(small))
            self.framesLeft.append(CMUImage(ImageOps.mirror(small)))
        thumbnailPicture = first.copy()
        thumbnailPicture.thumbnail((THUMB_SIZE - 8, THUMB_SIZE - 8))  # keeps its shape
        self.thumbnail = CMUImage(thumbnailPicture)


def loadWalkingCat(app):
    app.catSkins = []
    if os.path.isdir(CAT_FOLDER):
        for folderName in sorted(os.listdir(CAT_FOLDER)):
            folder = os.path.join(CAT_FOLDER, folderName)
            if os.path.exists(os.path.join(folder, '1.png')):
                app.catSkins.append(CatSkin(folder))
    app.catSkinIndex = 0        
    app.isCatMenuOpen = False   
    app.catX = 60                
    app.catDirection = 1         
    app.catSteps = 0             
    app.catPauseSteps = 0        

def getCatSkin(app):
    if app.catSkins == []:
        return None
    return app.catSkins[app.catSkinIndex]

def updateWalkingCat(app):
    skin = getCatSkin(app)
    if skin == None or app.isCatMenuOpen:     
        return
    app.catSteps += 1
    if app.catPauseSteps > 0:                
        app.catPauseSteps -= 1
        return
    app.catX += CAT_SPEED * app.catDirection
    leftEnd = CAT_WALL_MARGIN
    rightEnd = app.width - CAT_WALL_MARGIN - skin.width
    if app.catX <= leftEnd or app.catX >= rightEnd:
        if app.catX <= leftEnd:                       
            app.catX = leftEnd
        else:                                         
            app.catX = rightEnd
        app.catDirection = -app.catDirection          
        app.catPauseSteps = CAT_TURN_PAUSE
    elif random.random() < CAT_REST_CHANCE:           
        app.catPauseSteps = random.randint(CAT_REST_MIN_STEPS,
                                           CAT_REST_MAX_STEPS)

def drawWalkingCat(app):
    skin = getCatSkin(app)
    if skin == None:
        return
    if app.catDirection == 1:
        frames = skin.framesRight
    else:
        frames = skin.framesLeft
    if app.catPauseSteps == 0 and not app.isCatMenuOpen:
        frameIndex = (app.catSteps // CAT_STEPS_PER_FRAME) % len(frames)
    else:
        frameIndex = 0                                    
    drawImage(frames[frameIndex], app.catX + skin.width / 2, app.height,
              align='bottom')

def isOnCat(app, x, y):
    skin = getCatSkin(app)
    if skin == None:
        return False
    return (app.catX <= x <= app.catX + skin.width and
            app.height - skin.height <= y <= app.height)

#########################exempt code below############################
def getCatMenuBounds(app):
    count = len(app.catSkins)
    columns = min(CAT_MENU_COLUMNS, count)
    rows = math.ceil(count / columns)
    width = columns * THUMB_SIZE + (columns + 1) * CAT_MENU_GAP
    height = (CAT_MENU_TITLE_HEIGHT + rows * THUMB_SIZE +
              (rows + 1) * CAT_MENU_GAP)
    skin = getCatSkin(app)
    catCenterX = app.catX + skin.width / 2
    left = max(10, min(app.width - 10 - width, catCenterX - width / 2))
    top = max(10, app.height - skin.height - 16 - height)
    return left, top, width, height

def getThumbBounds(app, index):
    left, top, width, height = getCatMenuBounds(app)
    row, column = index // CAT_MENU_COLUMNS, index % CAT_MENU_COLUMNS
    thumbLeft = left + CAT_MENU_GAP + column * (THUMB_SIZE + CAT_MENU_GAP)
    thumbTop = (top + CAT_MENU_TITLE_HEIGHT + CAT_MENU_GAP +
                row * (THUMB_SIZE + CAT_MENU_GAP))
    return thumbLeft, thumbTop

def getThumbIndexAt(app, x, y):
    for index in range(len(app.catSkins)):
        thumbLeft, thumbTop = getThumbBounds(app, index)
        if (thumbLeft <= x <= thumbLeft + THUMB_SIZE and
            thumbTop <= y <= thumbTop + THUMB_SIZE):
            return index
    return None

def chooseCat(app, index):
    app.catSkinIndex = index
    skin = getCatSkin(app)
    app.catX = max(20, min(app.width - 20 - skin.width, app.catX))  # stay inside
    app.catSteps = 0
    app.isCatMenuOpen = False

def handleCatPress(app, x, y):
    # returns True if this click was for the cat or its window
    if app.isCatMenuOpen:
        index = getThumbIndexAt(app, x, y)
        left, top, width, height = getCatMenuBounds(app)
        if index != None:
            chooseCat(app, index)
        elif not (left <= x <= left + width and top <= y <= top + height):
            app.isCatMenuOpen = False                 # clicked outside: close
        return True
    if isOnCat(app, x, y):
        app.isCatMenuOpen = True
        return True
    return False


def drawCatMenu(app):
    if not app.isCatMenuOpen or getCatSkin(app) == None:
        return
    left, top, width, height = getCatMenuBounds(app)
    skin = getCatSkin(app)
    pointerX = app.catX + skin.width / 2               # little arrow to the cat
    pointerX = max(left + 20, min(left + width - 20, pointerX))
    drawPolygon(pointerX - 12, top + height - 2, pointerX + 12, top + height - 2,
                pointerX, top + height + 12, fill=PAPER, border=INK,
                borderWidth=3)
    drawRect(left, top, width, height, fill=PAPER, border=INK, borderWidth=3)
    drawRect(pointerX - 10, top + height - 4, 20, 5, fill=PAPER)  # hide seam
    drawLabel('Choose a cat', left + width / 2, top + CAT_MENU_TITLE_HEIGHT / 2 + 4,
              size=15, bold=True, fill=INK, font='monospace')
    for index in range(len(app.catSkins)):
        thumbLeft, thumbTop = getThumbBounds(app, index)
        isHovered = (thumbLeft <= app.mouseX <= thumbLeft + THUMB_SIZE and
                     thumbTop <= app.mouseY <= thumbTop + THUMB_SIZE)
        if index == app.catSkinIndex:
            fillColor, borderColor, borderWidth = PINK_L, PINK, 3
        elif isHovered:
            fillColor, borderColor, borderWidth = SUN_L, INK, 2
        else:
            fillColor, borderColor, borderWidth = BG, INK, 2
        drawRect(thumbLeft, thumbTop, THUMB_SIZE, THUMB_SIZE, fill=fillColor,
                 border=borderColor, borderWidth=borderWidth)
        drawImage(app.catSkins[index].thumbnail, thumbLeft + THUMB_SIZE / 2,
                  thumbTop + THUMB_SIZE / 2, align='center')

#########################exempt code above############################

def onAppStart(app):
    app.screen = 'start'
    app.room = loadRoom()
    loadAllPhotos(app)
    app.mouseX  = 0
    app.mouseY = 0
    app.titlePicture = loadPicture('title.png')       # full-size pictures:
    app.catsFramePicture = loadPicture('cats_frame.png')  # updateLayout shrinks them
    app.furnitureTextures = loadFurnitureTextures()   # pictures for the 3D faces
    loadWalkingCat(app)                               # walking cat (exempt)
    app.warpedFaces = {}                              # already-warped pictures

### dragging furniture######
    app.selectedFurniture = None
    app.isDragging = False
    app.hasMoved = False
    app.dragOffsetX = 0
    app.dragOffsetY = 0
    app.statusMessage = 'Welcome home!'

####select Item###############
    app.selectedItem = None

# ---- item form ----
    app.editingItem = None
    app.formBoxes = {}
    app.focusedField = 'name'
    app.formError = ''

# ---- search ----
    app.searchBox = TextBox('Search', 0, SEARCH_TOP, SEARCH_WIDTH,
                            maxLength=30)      # updateLayout sets its left
    app.isSearchFocused = False
# ---- 3D ----
    app.angle = 0
# ---- rotation ----
    app.targetAngle = 0          # the angle we are turning toward
    app.isRotating = False       # True while dragging empty floor
    app.rotateStartX = 0
    app.rotateStartAngle = 0
    app.stepsPerSecond = 60      # onStep runs 60 times per second
    # Reset's left edge lines up with the left panel (left = 20)
    app.resetViewButton = Button('Reset', 20 + 90 / 2, 50, 90, 40,
                                 LILAC, LILAC_L, 14)
    # ---- memory test game (exempt) ----
    app.memoryTestButton = Button('Memory test', 215, 50, 170, 40,
                                  PINK, PINK_L, 14)
    app.gameState = None            # None, 'playing' or 'over'
    app.gameQueue = []
    app.gameIndex = 0
    app.gameScore = 0
    app.gameCorrect = 0
    app.gameWrong = 0
    app.gameEndTime = 0
    app.feedbackEndTime = 0
    app.feedbackImageName = 'check'
    app.isHoldingItem = False
    app.heldX, app.heldY = 0, 0
    app.popStartTime = 0
    app.handTracker = HandTracker()
    app.handCursor = None
    app.wasPinching = False
    app.checkImage = tryLoadImage('check.png', FEEDBACK_SIZE)
    app.crossImage = tryLoadImage('cross.png', FEEDBACK_SIZE)
# ---- photo display ----
    app.formPhoto = ''
    app.isShowingItems = False
    updateLayout(app)            # place everything for the current window size

def loadPicture(fileName):
    # the full-size PIL picture images/<fileName>, or None if it is missing
    path = os.path.join(IMAGE_FOLDER, fileName)
    if os.path.exists(path):
        return Image.open(path)
    return None

def makeImageWithWidth(picture, width):
    # shrinks / grows a PIL picture to this width (keeps its shape)
    if picture == None:
        return None
    width = max(1, int(width))
    height = max(1, int(picture.height * width / picture.width))
    return CMUImage(picture.resize((width, height)))

#########################exempt code below############################
def updateLayout(app):
    app.layoutSize = (app.width, app.height)

    # ---- start screen: scale the pictures, keep them centered ----
    app.startScale = min(app.width / DESIGN_WIDTH, app.height / DESIGN_HEIGHT)
    app.titleImage = makeImageWithWidth(app.titlePicture, 740 * app.startScale)
    app.catsFrame = makeImageWithWidth(app.catsFramePicture,
                                       DESIGN_WIDTH * app.startScale)
    app.startButton = Button('Enter my room >', app.width / 2,
                             app.height / 2 + 45 * app.startScale, 420, 58,
                             MINT, MINT_L, textSize=20)

    # ---- side panels: how many rows fit above the buttons ----
    buttonsTop = app.height - PANEL_BUTTONS_HEIGHT
    app.maxFurnitureRows = max(1, int((buttonsTop - LIST_TOP) // ROW_HEIGHT))
    app.maxItemRows = max(1, int((buttonsTop - DETAILS_HEIGHT - 20 - LIST_TOP)
                                 // ROW_HEIGHT))
    app.maxSearchRows = max(1, int((buttonsTop + 20 - LIST_TOP)
                                   // SEARCH_ROW_HEIGHT))

    # ---- panel buttons stick to the bottom of the window ----
    leftCenterX = 20 + PANEL_WIDTH / 2
    rightCenterX = app.width - 20 - PANEL_WIDTH / 2
    app.addFurnitureButton = Button('+ Add furniture', leftCenterX,
                                    app.height - 230, 210, 40, MINT, MINT_L, 15)
    app.renameButton = Button('Rename', leftCenterX - 53,
                              app.height - 180, 104, 40, SKY, SKY_L, 15)
    app.changeKindButton = Button('Type >', leftCenterX + 53,
                                  app.height - 180, 104, 40, LILAC, LILAC_L, 15)
    app.deleteFurnitureButton = Button('Delete', leftCenterX,
                                       app.height - 130, 210, 40, PEACH, PEACH_L, 15)
    app.addItemButton = Button('+ Add item', rightCenterX,
                               app.height - 230, 210, 40, MINT, MINT_L, 15)
    app.editItemButton = Button('Edit item', rightCenterX,
                                app.height - 180, 210, 40, SUN, SUN_L, 15)
    app.deleteItemButton = Button('Delete item', rightCenterX,
                                  app.height - 130, 210, 40, PEACH, PEACH_L, 15)
    app.playAgainButton = Button('Play again', rightCenterX,
                                 app.height - 180, 200, 44, MINT, MINT_L, 16)
    app.backToRoomButton = Button('Back to room', rightCenterX,
                                  app.height - 125, 200, 44, LILAC, LILAC_L, 16)
    app.searchBox.left = app.width - 10 - SEARCH_WIDTH   # above the right panel

    # ---- 3D room: as big as fits between the two panels ----
    sidesWidth = 2 * (20 + PANEL_WIDTH + 10)
    roomScale = min((app.width - sidesWidth) / (DESIGN_WIDTH - sidesWidth),
                    app.height / DESIGN_HEIGHT)
    app.isoScale = DESIGN_ISO_SCALE * roomScale
    app.isoCenterX = app.width / 2
    app.isoCenterY = app.height / 2 + 60 * roomScale
    app.feedbackX = app.isoCenterX + 325 * roomScale
    app.feedbackY = app.isoCenterY - 275 * roomScale
    app.warpedFaces = {}         # old pictures were warped for the old size

    # ---- item cards on top of the room ----
    app.itemsAreaRight = app.width - 20 - PANEL_WIDTH - 10
    app.itemsAreaBottom = app.height - 60
    areaWidth = app.itemsAreaRight - ITEMS_AREA_LEFT
    app.cardColumns = max(1, int((areaWidth - 40 + CARD_GAP)
                                 // (CARD_WIDTH + CARD_GAP)))
    gridWidth = (app.cardColumns * CARD_WIDTH +
                 (app.cardColumns - 1) * CARD_GAP)
    app.cardGridLeft = ITEMS_AREA_LEFT + areaWidth / 2 - gridWidth / 2

    # ---- item form: always centered ----
    app.formLeft = (app.width - FORM_WIDTH) / 2
    app.formTop = max(10, (app.height - FORM_HEIGHT) / 2)
    app.formButtons = makeFormButtons(app)
    placeFormBoxes(app)

    # ---- the walking cat stays inside the window ----
    skin = getCatSkin(app)
    if skin != None:
        app.catX = max(CAT_WALL_MARGIN,
                       min(app.width - CAT_WALL_MARGIN - skin.width, app.catX))
#########################exempt code above############################

def onResize(app):
    updateLayout(app)

#############exempt above(resize to full screen)##################
def getStartWindowSize():
    # Opens the window as big as the screen (minus the menu bar and dock).
    # cmu_graphics runs on pygame, which can tell us the screen size.
    try:
        import pygame
        pygame.display.init()
        screenWidth, screenHeight = pygame.display.get_desktop_sizes()[0]
    except Exception:
        return DESIGN_WIDTH, DESIGN_HEIGHT     # unknown screen: old size
    return screenWidth - 40, screenHeight - 120
#############exempt above(resize to full screen)##################

def redrawAll(app):
    if app.screen == 'start':
        drawStartScreen(app)
    elif app.screen == 'room':
        drawRoomScreen(app)
    elif app.screen == 'itemForm':
        drawRoomScreen(app)       # the room stays visible behind
        drawItemForm(app)


def drawStartScreen(app):
    drawRect(0, 0, app.width, app.height, fill=BG)
    centerX, centerY = app.width / 2, app.height / 2
    if app.catsFrame != None:              # cats first, so the text is on top
        drawImage(app.catsFrame, centerX, centerY, align='center')
    drawImage(app.titleImage, centerX, centerY - 173 * app.startScale,
              align='center')
    drawLabel('your room your space', centerX, centerY - 15 * app.startScale,
              size=26, bold=True, fill=INK, font='monospace')
    app.startButton.draw(app.mouseX, app.mouseY)


def drawRoomScreen(app):
    drawRect(0, 0, app.width, app.height, fill=BG)
    drawLabel(app.statusMessage, app.width / 2, 50, size=28, bold=True,
              fill=INK, font='monospace')
    drawRoom3D(app)
    if app.isShowingItems and app.selectedFurniture != None:
        drawItemsOverlay(app)
    drawWalkingCat(app)                             # walking cat (exempt)
    if app.gameState != None:                       # memory test (exempt)
        drawGameLeftPanel(app)
        drawScoreboard(app)
        drawGameOverlay(app)
        return
    app.resetViewButton.draw(app.mouseX, app.mouseY)
    app.memoryTestButton.draw(app.mouseX, app.mouseY)

    drawFurniturePanel(app)
    drawItemPanel(app)

    drawSearchBar(app)
    drawCatMenu(app)                               


def handleFormPress(app, mouseX, mouseY):
    buttons = app.formButtons
    furnitureCount = len(app.room.furnitureList)

    if buttons['save'].contains(mouseX, mouseY):
        saveItemForm(app)
    elif buttons['cancel'].contains(mouseX, mouseY):
        closeItemForm(app)
    elif buttons['minus'].contains(mouseX, mouseY):
        changeQuantity(app, -1)
    elif buttons['plus'].contains(mouseX, mouseY):
        changeQuantity(app, +1)
    elif buttons['today'].contains(mouseX, mouseY):
        app.formBoxes['purchaseDate'].text = date.today().isoformat()
    elif buttons['choosePhoto'].contains(mouseX, mouseY):
        choosePhotoForForm(app)
    elif buttons['removePhoto'].contains(mouseX, mouseY):
        app.formPhoto = ''
    else:
        for fieldName in app.formBoxes:
            if app.formBoxes[fieldName].contains(mouseX, mouseY):
                app.focusedField = fieldName

def changeQuantity(app, change):
    box = app.formBoxes['quantity']
    try:
        quantity = int(box.text)
    except ValueError:
        quantity = 1
    box.text = str(max(1, quantity + change))

def handleFormKey(app, key):
    if key == 'escape':
        closeItemForm(app)
    elif key == 'enter':
        saveItemForm(app)
    elif key == 'tab':
        index = FORM_FIELD_ORDER.index(app.focusedField)
        app.focusedField = FORM_FIELD_ORDER[(index + 1) % len(FORM_FIELD_ORDER)]
    else:
        app.formBoxes[app.focusedField].typeKey(key)
        app.formError = ''              

def onMouseMove(app, mouseX, mouseY):
    app.mouseX = mouseX
    app.mouseY = mouseY

def onMousePress(app, mouseX, mouseY):
    if app.screen == 'start':
        if app.startButton.contains(mouseX, mouseY):
            app.screen = 'room'
    elif app.screen == 'room':
        handleRoomPress(app, mouseX, mouseY)
    elif app.screen == 'itemForm':
        handleFormPress(app, mouseX, mouseY)

def handleRoomPress(app, mouseX, mouseY):
     # memory test 
    if app.gameState != None:                      
        handleGamePress(app, mouseX, mouseY)
        return
    if handleCatPress(app, mouseX, mouseY):       
        return
    if app.memoryTestButton.contains(mouseX, mouseY):
        startMemoryTest(app)
        return
    if app.isShowingItems and app.selectedFurniture != None:
        if handleItemsOverlayPress(app, mouseX, mouseY):
            return

    # rotation buttons
    if app.resetViewButton.contains(mouseX, mouseY):
        resetView(app)
        return

    rightPanelLeft = app.width - 20 - PANEL_WIDTH

    # search
    if app.searchBox.contains(mouseX, mouseY):
        app.isSearchFocused = True
        return

    app.isSearchFocused = False

    # buttons
    if app.addFurnitureButton.contains(mouseX, mouseY):
        addFurniture(app)
        return

    if app.renameButton.contains(mouseX, mouseY):
        if app.selectedFurniture != None:
            renameFurniture(app)
        return

    if app.changeKindButton.contains(mouseX, mouseY):
        if app.selectedFurniture != None:
            changeFurnitureKind(app)
        return

    if app.deleteFurnitureButton.contains(mouseX, mouseY):
        if app.selectedFurniture != None:
            deleteFurniture(app)
        return

    if app.deleteItemButton.contains(mouseX, mouseY):
        if app.selectedItem != None:
            deleteItem(app)
        return

    if app.addItemButton.contains(mouseX, mouseY):
        if app.selectedFurniture != None:
            openItemForm(app)
        return

    if app.editItemButton.contains(mouseX, mouseY):
        if app.selectedItem != None:
            openItemForm(app, app.selectedItem)
        return


    #left furniture list
    furnitureList = app.room.furnitureList
    index = getRowIndexAt(mouseX, mouseY, 20,
                          min(len(furnitureList), app.maxFurnitureRows))
    if index != None:
        selectFurniture(app, furnitureList[index])
        app.statusMessage = f'Selected: {furnitureList[index].name}'
        return

    # right item list
    if app.selectedFurniture != None:
        items = app.selectedFurniture.items
        index = getRowIndexAt(mouseX, mouseY, rightPanelLeft,
                              min(len(items), app.maxItemRows))
        if index != None:
            app.selectedItem = items[index]
            return

    # anywhere else on a panel → ignore
    if mouseX < 20 + PANEL_WIDTH or mouseX > rightPanelLeft:
        return

    # the room itself 
    worldX, worldY = mouseToFloor(app, mouseX, mouseY)
    clickedFurniture = findFurnitureUnderMouse(app, mouseX, mouseY)
    selectFurniture(app, clickedFurniture)
    if clickedFurniture == None:
        app.statusMessage = 'Welcome home!'
        app.isRotating = True                 # drag empty floor to rotate
        app.rotateStartX = mouseX
        app.rotateStartAngle = app.angle
        app.targetAngle = app.angle           # stop any animation
    else:
        app.isDragging = True
        app.hasMoved = False
        app.dragOffsetX = worldX - clickedFurniture.x
        app.dragOffsetY = worldY - clickedFurniture.y
        app.statusMessage = f'Selected: {clickedFurniture.name}'


def onMouseDrag(app, mouseX, mouseY):
    if app.screen == 'room' and app.gameState != None:   # memory test: hand only
        return
    if app.screen == 'room' and app.isRotating:
        distance = mouseX - app.rotateStartX
        app.angle = app.rotateStartAngle - distance * 0.008
        app.targetAngle = app.angle           # follow the mouse exactly
    elif app.screen == 'room' and app.isDragging:
        furniture = app.selectedFurniture
        width, depth = getFurnitureSize(furniture)
        worldX, worldY = mouseToFloor(app, mouseX, mouseY)
        newX = worldX - app.dragOffsetX
        newY = worldY - app.dragOffsetY
        furniture.x = max(0, min(FLOOR_WIDTH - width, newX))   # keep inside room
        furniture.y = max(0, min(FLOOR_DEPTH - depth, newY))
        app.hasMoved = True
    if app.screen == 'room':
        updateWarpedFaces(app)                   # furniture pictures (exempt)

def onMouseRelease(app, mouseX, mouseY):
    if app.screen == 'room' and app.gameState != None:   
        return
    if app.isRotating:
        app.isRotating = False
        app.angle %= 2 * math.pi              # keep the angle between 0 and 360°
        app.targetAngle = app.angle
    if app.screen == 'room' and app.isDragging:
        app.isDragging = False
        if app.hasMoved:
            saveRoom(app.room)
            app.statusMessage = 'Welcome home!'
        else:
            openItemsOverlay(app)       # just a click: show its items


def onKeyPress(app, key):
    if app.screen == 'start' and key == 'enter':
        app.screen = 'room'
    elif app.screen == 'room':
        handleRoomKey(app, key)
    elif app.screen == 'itemForm':
        handleFormKey(app, key)

def handleRoomKey(app, key):
    if app.gameState != None:                       # memory test (exempt)
        if key == 'escape':
            quitMemoryTest(app)
        return
    if app.isSearchFocused:
        if key == 'escape':
            app.searchBox.text = ''          # clear and leave the box
            app.isSearchFocused = False
        elif key == 'enter':
            app.isSearchFocused = False      # keep the results, leave the box
        else:
            app.searchBox.typeKey(key)
    elif key == 'escape':
        if app.isShowingItems:
            closeItemsOverlay(app)           # close the items view first
        elif isSearching(app):
            app.searchBox.text = ''          # 1st Esc: clear the search
        else:
            app.screen = 'start'             # 2nd Esc: back to the start screen


def selectFurniture(app, furniture):
    if furniture != app.selectedFurniture:
        app.selectedItem = None          # new furniture → old item no longer valid
    app.selectedFurniture = furniture

def getRowIndexAt(mouseX, mouseY, panelLeft, rowCount):
    # which row did the mouse click? None = no row
    if not (panelLeft <= mouseX <= panelLeft + PANEL_WIDTH):
        return None
    if mouseY < LIST_TOP:
        return None
    index = int((mouseY - LIST_TOP) // ROW_HEIGHT)
    if index < rowCount: # only return index if it's smaller than the row displayed
        return index
    return None


# ======================================================
# Rotation animation and onStep
# ======================================================
def resetView(app):
    app.targetAngle = 0               

def onStep(app): # run 60 times every second
    if (app.width, app.height) != app.layoutSize:   
        updateLayout(app)
    updateWalkingCat(app)                          
    gameStep(app)                                   
    difference = app.targetAngle - app.angle
    if abs(difference) < 0.004:                  
        app.angle = app.targetAngle % (2 * math.pi)
        app.targetAngle = app.angle
    else:
        app.angle += difference * 0.2           
    if app.screen == 'room':
        updateWarpedFaces(app)                   

# ======================================================
# item photo screen 
# ======================================================
def loadPhoto(app, fileName):
    if fileName == '' or fileName in app.photoImages:
        return
    path = os.path.join(PHOTO_FOLDER, fileName)
    if not os.path.exists(path):
        return
    picture = Image.open(path)
    picture.thumbnail((PHOTO_SIZE, PHOTO_SIZE))
    app.photoImages[fileName] = (CMUImage(picture), picture.width, picture.height)

def loadAllPhotos(app):
    app.photoImages = {}
    for item in app.room.getAllItems():
        loadPhoto(app, item.photo)

def drawPhoto(app, fileName, name, centerX, centerY, colorIndex=0):
    if fileName in app.photoImages:
        image, width, height = app.photoImages[fileName]
        drawImage(image, centerX, centerY, align='center',
                  width=width, height=height)
    else:
        drawRect(centerX, centerY, PHOTO_SIZE, PHOTO_SIZE, align='center',
                 fill=ITEM_COLORS[colorIndex % len(ITEM_COLORS)],
                 border=INK, borderWidth=2)
        if name.strip() != '':
            letter = name.strip()[0].upper()
        else:
            letter = '?'
        drawLabel(letter, centerX, centerY, size=40, bold=True,
                  fill=INK, font='monospace')

def choosePhotoForForm(app):
    path = chooseImageFile()
    if path == None:
        return                              
    try:
        fileName = makeItemPhoto(path)
    except Exception:
        app.formError = 'Could not open this photo. Try a JPG or PNG.'
        return
    app.formPhoto = fileName
    loadPhoto(app, fileName)
    app.formError = ''



def isInItemsArea(app, x, y):
    return (ITEMS_AREA_LEFT <= x <= app.itemsAreaRight and
            ITEMS_AREA_TOP <= y <= app.itemsAreaBottom)

def openItemsOverlay(app):
    app.isShowingItems = True

def closeItemsOverlay(app):
    app.isShowingItems = False

def getCardPosition(app, index):
    row = index // app.cardColumns
    column = index % app.cardColumns
    left = app.cardGridLeft + column * (CARD_WIDTH + CARD_GAP)
    top = CARD_GRID_TOP + row * (CARD_HEIGHT + CARD_GAP)
    return left, top

def drawItemsOverlay(app):
    items = app.selectedFurniture.items
    drawRect(ITEMS_AREA_LEFT, ITEMS_AREA_TOP,
             app.itemsAreaRight - ITEMS_AREA_LEFT,
             app.itemsAreaBottom - ITEMS_AREA_TOP, fill=INK, opacity=60)
    for index in range(len(items)):
        drawItemCard(app, items[index], index)

def drawItemCard(app, item, index):
    left, top = getCardPosition(app, index)
    centerX = left + CARD_WIDTH / 2
    drawPhoto(app, item.photo, item.name, centerX,
              top + 8 + PHOTO_SIZE / 2, index)              
    drawLabel(shorten(item.name, 13), centerX, top + PHOTO_SIZE + 20,
              size=13, bold=True, fill=PAPER, font='monospace')   #name
    drawLabel(f'x{item.quantity}', centerX, top + PHOTO_SIZE + 40,
              size=12, bold=True, fill=PAPER, font='monospace')  #quantity

def getCardIndexAt(app, mouseX, mouseY):
    for index in range(len(app.selectedFurniture.items)):
        left, top = getCardPosition(app, index)
        if (left <= mouseX <= left + CARD_WIDTH and
            top <= mouseY <= top + CARD_HEIGHT):
            return index
    return None

def handleItemsOverlayPress(app, mouseX, mouseY):
    
    if not isInItemsArea(app, mouseX, mouseY):
        return False                   
    index = getCardIndexAt(app, mouseX, mouseY)
    if index != None:
        app.selectedItem = app.selectedFurniture.items[index]
    else:
        closeItemsOverlay(app)        
    return True


# ======================================================
# Memory test game
# ======================================================
GAME_SECONDS = 30
GAME_HINT = 'Pinch your hand to grab the item and move it to its location'
FEEDBACK_SECONDS = 0.6        
POINTS_PER_CORRECT = 10
GAME_ITEM_X = 20 + PANEL_WIDTH / 2                 # item waits in the left panel
GAME_ITEM_Y = PANEL_TOP + 280
GAME_ITEM_SCALE = 1.6                              # photo size in the left panel
GRAB_DISTANCE = 110                                # how close a pinch must be

def tryLoadImage(fileName, targetWidth):
    # loads images/<fileName> if it exists, otherwise returns None
    if os.path.exists(os.path.join(IMAGE_FOLDER, fileName)):
        return loadImage(fileName, targetWidth)
    return None

def startMemoryTest(app):
    pairs = []                                     # (furniture, item) for every item
    for furniture in app.room.furnitureList:
        for item in furniture.items:
            pairs.append((furniture, item))
    if len(pairs) == 0:
        app.statusMessage = 'Add some items first!'
        return
    random.shuffle(pairs)
    app.gameState = 'playing'
    app.gameQueue = pairs
    app.gameIndex = 0
    app.gameScore = 0
    app.gameCorrect = 0
    app.gameWrong = 0
    app.gameEndTime = time.time() + GAME_SECONDS
    app.feedbackEndTime = 0
    app.isHoldingItem = False
    app.wasPinching = False
    app.popStartTime = time.time()
    app.isShowingItems = False
    app.isSearchFocused = False
    app.searchBox.text = ''
    app.targetAngle = app.angle                    # the room stops moving
    selectFurniture(app, None)
    app.statusMessage = GAME_HINT                  # big text at the top
    app.handTracker.start()

def quitMemoryTest(app):
    app.gameState = None
    app.isHoldingItem = False
    app.handTracker.stop()
    selectFurniture(app, None)
    app.statusMessage = 'Welcome home!'

def getGameTimeLeft(app):
    return max(0, app.gameEndTime - time.time())

def getCurrentGamePair(app):
    if app.gameIndex < len(app.gameQueue):
        return app.gameQueue[app.gameIndex]
    return None

def nextGameItem(app):
    app.gameIndex += 1
    app.popStartTime = time.time()
    if app.gameIndex >= len(app.gameQueue):
        endMemoryTest(app)

def endMemoryTest(app):
    app.gameState = 'over'
    app.isHoldingItem = False
    selectFurniture(app, None)
    app.statusMessage = 'Game over!'

def checkDrop(app, x, y):
    furniture = findFurnitureUnderMouse(app, x, y)
    if furniture == None:
        return                                     
    correctFurniture, item = getCurrentGamePair(app)
    if furniture == correctFurniture:
        app.gameScore += POINTS_PER_CORRECT
        app.gameCorrect += 1
        app.feedbackImageName = 'check'
    else:
        app.gameWrong += 1                         
        app.feedbackImageName = 'cross'
    app.feedbackEndTime = time.time() + FEEDBACK_SECONDS
    nextGameItem(app)

# ---- grab, move and drop, called by the hand (updateHandControl) ----
def gamePress(app, x, y):
    if app.gameState != 'playing' or getCurrentGamePair(app) == None:
        return
    if math.dist((x, y), (GAME_ITEM_X, GAME_ITEM_Y)) <= GRAB_DISTANCE:
        app.isHoldingItem = True
        app.heldX, app.heldY = x, y

def gameDrag(app, x, y):
    if app.isHoldingItem:
        app.heldX, app.heldY = x, y
        app.selectedFurniture = findFurnitureUnderMouse(app, x, y)  

def gameRelease(app, x, y):
    if app.isHoldingItem:
        app.isHoldingItem = False
        app.selectedFurniture = None
        checkDrop(app, x, y)

def handleGamePress(app, mouseX, mouseY):
    if app.gameState == 'over':
        if app.playAgainButton.contains(mouseX, mouseY):
            startMemoryTest(app)
        elif app.backToRoomButton.contains(mouseX, mouseY):
            quitMemoryTest(app)

def updateHandControl(app):
    tracker = app.handTracker
    isPinching = tracker.isPinching   # read once: the thread may change it
    if tracker.handX == None: 
        app.handCursor = None
        isPinching = False
    else: 
        # the middle 70% of the camera picture covers the whole window
        targetX = (tracker.handX - 0.15) / 0.7 * app.width
        targetY = (tracker.handY - 0.15) / 0.7 * app.height
        targetX = min(app.width, targetX)
        targetX = max(0, targetX)
        targetY = min(app.height, targetY)
        targetY = max(0, targetY)
        if app.handCursor == None: 
            app.handCursor = (targetX, targetY)
        else:   #circle already exists -----> smooth out shaking
            oldX, oldY = app.handCursor
            app.handCursor = (oldX + (targetX - oldX) * 0.3,
                              oldY + (targetY - oldY) * 0.3) # only move 30% of the left distance->smooth out
    if app.handCursor != None:
        cursorX, cursorY = app.handCursor
        if isPinching and not app.wasPinching:
            gamePress(app, cursorX, cursorY)
        elif isPinching and app.wasPinching:
            gameDrag(app, cursorX, cursorY)
        elif not isPinching and app.wasPinching:
            gameRelease(app, cursorX, cursorY)
    elif app.wasPinching and app.isHoldingItem: # hand left the camera
        app.isHoldingItem = False      
        app.selectedFurniture = None            
    app.wasPinching = isPinching

def gameStep(app): # called in onStep
    if app.gameState == 'playing':
        updateHandControl(app)
        if getGameTimeLeft(app) <= 0:
            endMemoryTest(app)

#########################exempt code below############################
def drawGamePhoto(app, item, centerX, centerY, scale):
    if item.photo in app.photoImages:
        image, width, height = app.photoImages[item.photo]
        drawImage(image, centerX, centerY, align='center',
                  width=width * scale, height=height * scale)
    else:
        size = PHOTO_SIZE * scale
        drawRect(centerX, centerY, size, size, align='center',
                 fill=PINK_L, border=INK, borderWidth=3)
        drawLabel(item.name[0].upper(), centerX, centerY, size=int(40 * scale),
                  bold=True, fill=INK, font='monospace')

def drawGameLeftPanel(app):
    left = 20
    height = app.height - 100 - PANEL_TOP
    drawPanel(left, PANEL_TOP, PANEL_WIDTH, height, 'Memory test', PINK_L)
    centerX = left + PANEL_WIDTH / 2
    pair = getCurrentGamePair(app)
    if app.gameState == 'over':
        drawLabel('Game over!', centerX, PANEL_TOP + 120, size=22, bold=True,
                  fill=INK, font='monospace')
        drawLabel(f'{app.gameCorrect} right', centerX, PANEL_TOP + 170,
                  size=16, bold=True, fill=INK, font='monospace')
        drawLabel(f'{app.gameWrong} wrong', centerX, PANEL_TOP + 200,
                  size=16, bold=True, fill=INK, font='monospace')
        return
    drawLabel(f'Item {app.gameIndex + 1} / {len(app.gameQueue)}', centerX,
              PANEL_TOP + 70, size=15, bold=True, fill=SOFT, font='monospace')
    drawLabel('Where does it live?', centerX, PANEL_TOP + 100, size=14,
              bold=True, fill=INK, font='monospace')
    if pair == None or app.isHoldingItem:
        return                                     # the item is in your hand
    furniture, item = pair
    popProgress = min(1, (time.time() - app.popStartTime) / 0.3)
    scale = GAME_ITEM_SCALE * (0.3 + 0.7 * popProgress)   # pops up from small
    drawGamePhoto(app, item, GAME_ITEM_X, GAME_ITEM_Y, scale)
    drawLabel(shorten(item.name, 16), centerX, GAME_ITEM_Y + 120, size=18,
              bold=True, fill=INK, font='monospace')

def drawScoreboard(app):
    left = app.width - 20 - PANEL_WIDTH
    height = app.height - 100 - PANEL_TOP
    centerX = left + PANEL_WIDTH / 2
    drawPanel(left, PANEL_TOP, PANEL_WIDTH, height, 'Score', SUN_L)
    drawLabel(str(app.gameScore), centerX, PANEL_TOP + 130, size=80,
              bold=True, fill=INK, font='monospace')
    drawLabel('points', centerX, PANEL_TOP + 190, size=16, bold=True,
              fill=SOFT, font='monospace')

    timeLeft = getGameTimeLeft(app) if app.gameState == 'playing' else 0
    timerTop = PANEL_TOP + 250
    drawLabel('Time left', centerX, timerTop, size=14, bold=True,
              fill=INK, font='monospace')
    if timeLeft <= 5:
        timeColor = PINK
    else:
        timeColor = INK
    drawLabel(f'{math.ceil(timeLeft)}s', centerX, timerTop + 40, size=36,
              bold=True, fill=timeColor, font='monospace')
    barWidth = PANEL_WIDTH - 40
    drawRect(left + 20, timerTop + 75, barWidth, 18, fill=PAPER,
             border=INK, borderWidth=2)
    if timeLeft > 0:
        drawRect(left + 20, timerTop + 75, barWidth * timeLeft / GAME_SECONDS,
                 18, fill=timeColor)

    if app.gameState == 'over':
        app.playAgainButton.draw(app.mouseX, app.mouseY)
        app.backToRoomButton.draw(app.mouseX, app.mouseY)
    else:
        message = app.handTracker.message or 'Show your hand to the camera'
        drawLabel(shorten(message, 24), centerX, timerTop + 125, size=11,
                  bold=True, fill=SOFT, font='monospace')
        if len(message) > 24:
            drawLabel(shorten(message[24:], 24), centerX, timerTop + 142,
                      size=11, bold=True, fill=SOFT, font='monospace')
        drawLabel('Esc to quit', centerX, timerTop + 175, size=13, bold=True,
                  fill=SOFT, font='monospace')

def drawGameOverlay(app):
    # the item in your hand, the hand cursor, and the big check / cross
    pair = getCurrentGamePair(app)
    if app.isHoldingItem and pair != None:
        furniture, item = pair
        drawGamePhoto(app, item, app.heldX, app.heldY, 1)
    if app.handCursor != None and app.gameState == 'playing':
        cursorX, cursorY = app.handCursor
        if app.wasPinching:
            drawCircle(cursorX, cursorY, 14, fill=PINK, border=INK, borderWidth=3)
        else:
            drawCircle(cursorX, cursorY, 18, fill=None, border=PINK,
                       borderWidth=4)
    if time.time() < app.feedbackEndTime:
        drawFeedback(app, app.feedbackImageName)

FEEDBACK_SIZE = 200         

def drawFeedback(app, name):
    centerX, centerY = app.feedbackX, app.feedbackY
    if name == 'check' and app.checkImage != None:
        drawImage(app.checkImage, centerX, centerY, align='center')
    elif name == 'cross' and app.crossImage != None:
        drawImage(app.crossImage, centerX, centerY, align='center')
    elif name == 'check':                          # no picture: draw one
        drawCircle(centerX, centerY, 90, fill=MINT, border=INK, borderWidth=6)
        drawLine(centerX - 60, centerY, centerX - 15, centerY + 50,
                 fill=PAPER, lineWidth=22)
        drawLine(centerX - 15, centerY + 50, centerX + 65, centerY - 50,
                 fill=PAPER, lineWidth=22)
    else:
        drawCircle(centerX, centerY, 90, fill=PINK, border=INK, borderWidth=6)
        drawLine(centerX - 55, centerY - 55, centerX + 55, centerY + 55,
                 fill=PAPER, lineWidth=22)
        drawLine(centerX + 55, centerY - 55, centerX - 55, centerY + 55,
                 fill=PAPER, lineWidth=22)
#########################exempt code above############################

startWidth, startHeight = getStartWindowSize()
runApp(width=startWidth, height=startHeight)
