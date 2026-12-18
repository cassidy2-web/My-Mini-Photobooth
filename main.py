from cmu_graphics import *
from PIL import Image, ImageDraw, ImageOps, ImageFilter, ImageEnhance
import cv2
import os
from datetime import datetime

#frame colors, matched to the Figma file
SWATCH_COLORS = [
    (250, 221, 234), (235, 176, 204), (254, 0, 137), (211, 229, 243),
    (207, 242, 230), (252, 246, 207), (214, 195, 232), (255, 255, 255),
    (246, 230, 90),  (212, 212, 212), (184, 175, 156), (43, 54, 99),
    (69, 69, 69),    (28, 28, 28),
]

#full size strip dimensions, photo window positions, and preview scales for each layout
frameSizes = {'strip4': (544, 1632), 'tall2': (544, 896), 'grid4': (1024, 896)}
frameWindows = {'strip4': [(48, 48), (48, 416), (48, 784), (48, 1152)],
                'tall2': [(48, 48), (48, 416)],
                'grid4': [(48, 48), (528, 48), (48, 416), (528, 416)]}
previewScales = {'strip4': 0.25, 'tall2': 0.38, 'grid4': 0.2}

pen_colors = [(254, 0, 137), (235, 176, 204), (255, 255, 255), (28, 28, 28),
    (64, 140, 242), (246, 217, 51), (102, 204, 153), (158, 115, 217)]

#the 8 stickers shown on the decorate screen
#to swap one out, add its png to assets/stickers and app.images, then change the name here
page1_stickers = ['sticker_gem_heart', 'sticker_gem_star', 'sticker_gem_flower', 'sticker_star_yellow',
        'sticker_star_teal', 'sticker_heart', 'sticker_stars_bigstar', 'sticker_gem_bow']
formats = {'strip4': (25, 103, 148, 408), 'tall2':  (194, 133, 236, 348), 'grid4':  (451, 178, 324, 254)}

camShots = 6

picNums = {'strip4': 4, 'tall2' : 2, 'grid4': 4}

frameThemes = ['plaid', 'strawberry', 'pals', 'stars']

penSizes = [2, 4, 6]

filterNames = ['bw', 'original', 'glow']

filterCenterX = [184, 391, 598]

def onAppStart(app):
    app.cam = cv2.VideoCapture(0)
    app.preview = None
    app.stepsPerSecond = 30
    app.layout = None
    app.photos = []
    app.picks = []
    app.frameChoice = None
    app.counting = False
    app.countdown = 3
    app.stepCount = 0
    app.flash = 0
    app.thumbnails = []
    app.frameTab = 'colors'
    app.placed = []
    app.selected = None
    app.dragging = False
    app.offsetX = 0
    app.offsetY = 0
    app.strokes = []
    app.penColor = pen_colors[0]
    app.penSize = penSizes[1]
    app.drawing = False
    app.filter = 'original'
    app.filterPreviews = {}


    #this dictionary houses all my imported assets
    app.images = {
        'bg_home': CMUImage(Image.open('assets/bg_home.png')),
        'title_shoot': CMUImage(Image.open('assets/title_shoot.png')),
        'title_pick': CMUImage(Image.open('assets/title_pick.png')),
        'title_home': CMUImage(Image.open('assets/title_home.png')),
        'title_frame': CMUImage(Image.open('assets/title_frame.png')),
        'title_format': CMUImage(Image.open('assets/title_format.png')),
        'title_decorate': CMUImage(Image.open('assets/title_decorate.png')),
        'title_done': CMUImage(Image.open('assets/title_done.png')),
        'title_filter': CMUImage(Image.open('assets/title_filter.png')),
        'btn_start_shoot': CMUImage(Image.open('assets/btn_start_shoot.png')),
        'btn_start_home': CMUImage(Image.open('assets/btn_start_home.png')),
        'btn_retake': CMUImage(Image.open('assets/btn_retake.png')),
        'btn_next': CMUImage(Image.open('assets/btn_next.png')),
        'btn_next_filled': CMUImage(Image.open('assets/btn_next_filled.png')),
        'btn_back': CMUImage(Image.open('assets/btn_back.png')),
        'btn_clear': CMUImage(Image.open('assets/btn_clear.png')),
        'btn_save': CMUImage(Image.open('assets/btn_save.png')),
        'btn_undo': CMUImage(Image.open('assets/btn_undo.png')),
        'tab_themes_on': CMUImage(Image.open('assets/tab_themes_on.png')),
        'tab_themes_off': CMUImage(Image.open('assets/tab_themes_off.png')),
        'tab_colors_on': CMUImage(Image.open('assets/tab_colors_on.png')),
        'tab_colors_off': CMUImage(Image.open('assets/tab_colors_off.png')),
        'header_pen': CMUImage(Image.open('assets/header_pen.png')),
        'header_stickers': CMUImage(Image.open('assets/header_stickers.png')),
        'label_bw': CMUImage(Image.open('assets/label_bw.png')),
        'label_color': CMUImage(Image.open('assets/label_color.png')),
        'label_glow': CMUImage(Image.open('assets/label_glow.png')),
        'label_original': CMUImage(Image.open('assets/label_original.png')),
        'label_size': CMUImage(Image.open('assets/label_size.png')),
        'slot_bg': CMUImage(Image.open('assets/slot_bg.png')),
        'sticker_stars_bigstar': CMUImage(Image.open('assets/stickers/sticker_stars_bigstar.png')),
        'sticker_gem_bow': CMUImage(Image.open('assets/stickers/sticker_gem_bow.png')),
        'sticker_gem_flower': CMUImage(Image.open('assets/stickers/sticker_gem_flower.png')),
        'sticker_gem_heart': CMUImage(Image.open('assets/stickers/sticker_gem_heart.png')),
        'sticker_gem_star': CMUImage(Image.open('assets/stickers/sticker_gem_star.png')),
        'sticker_heart': CMUImage(Image.open('assets/stickers/sticker_heart.png')),
        'sticker_star_teal': CMUImage(Image.open('assets/stickers/sticker_star_teal.png')),
        'sticker_star_yellow': CMUImage(Image.open('assets/stickers/sticker_star_yellow.png'))
    }

    #list of button info for each screen
    app.homeButtons = [Button('btn_start_home', 325, 364, 150, 150, 'format')]
    app.formatButtons = [Button('btn_back', 20, 532, 131, 49, 'home'), Button('btn_next', 648, 532, 131, 49, 'shoot')]
    app.shootButtons = [Button('btn_back', 20, 532, 131, 49, 'format'), Button('btn_next', 648, 532, 131, 49, 'pick')]
    app.pickButtons = [Button('btn_next', 648, 532, 131, 49, 'frame')]
    app.frameButtons = [Button('btn_back', 20, 532, 131, 49, 'pick'), Button('btn_next', 648, 532, 131, 49, 'decorate')]
    app.decorateButtons = [Button('btn_back', 20, 532, 131, 49, 'frame'), Button('btn_next', 648, 532, 131, 49, 'filter')]
    app.filterButtons = [Button('btn_back', 20, 532, 131, 49, 'decorate'), Button('btn_next', 648, 532, 131, 49, 'done')]
    app.doneButtons = [Button('btn_back', 20, 532, 131, 49, 'filter'), Button('btn_save', 648, 532, 131, 49, 'home')]

def home_redrawAll(app):
    drawImage(app.images['bg_home'], 0, 0, align='left-top')
    drawImage(app.images['title_home'], 177, 194, align='left-top')
    for button in app.homeButtons:
        button.draw(app)
def home_onMousePress(app, mouseX, mouseY):
    for button in app.homeButtons:
        if button.contains(mouseX, mouseY):
            setActiveScreen(button.target)

def format_redrawAll(app):
    drawImage(app.images['title_format'], 256, 16, align='left-top')
    #strip4 card
    drawRect(25, 103, 148, 408, fill='white', border=rgb(229, 231, 235), borderWidth=2)
    for i in range(4):
        drawRect(43, 121 + i * 96, 112, 84, fill=rgb(208, 213, 220))

    #tall2 card
    drawRect(194, 133, 236, 348, fill='white', border=rgb(229, 231, 235), borderWidth=2)
    for i in range(2):
        drawRect(212, 151 + i * 162, 200, 150, fill=rgb(208, 213, 220))
    #grid4 card
    drawRect(451, 178, 324, 254, fill='white', border=rgb(229, 231, 235), borderWidth=2)
    for row in range(2):
        for col in range(2):
            drawRect(467 + col * 152, 194 + row * 117, 140, 105, fill=rgb(208, 213, 220))
    if app.layout != None:
        x, y, w, h = formats[app.layout]
        drawRect(x, y, w, h, fill=None, border= rgb(254, 0 , 137), borderWidth = 2)
        app.formatButtons[1].name = 'btn_next_filled'
    else:
        app.formatButtons[1].name = 'btn_next'


    for button in app.formatButtons:
        button.draw(app)
def format_onMousePress(app, mouseX, mouseY):
    for layout in formats:
        x, y, w, h = formats[layout]
        if x <= mouseX and mouseX <= x + w and (y <= mouseY and mouseY <= y + h):
            app.layout = layout
    for button in app.formatButtons:
        if button.contains(mouseX, mouseY):
            if button.target == 'shoot' and app.layout == None:
                continue
            setActiveScreen(button.target)


def shoot_redrawAll(app):
    drawImage(app.images['title_shoot'], 300, 16, align='left-top')
    drawLabel(f'{camShots - len(app.photos)} pictures left', 248, 470, size = 24, fill=rgb(254, 0, 137))
    if app.preview != None:
        drawImage(app.preview, 24, 100, align='left-top')
    #ready light signal
    drawCircle(446, 126, 10, fill=rgb(51, 204, 102))

    if len(app.photos) == camShots:
        app.shootButtons[1].name = 'btn_next_filled'
        app.shootButtons[0].name = 'btn_retake'
        app.shootButtons[0].target = None
    else:
        app.shootButtons[1].name = 'btn_next'
        app.shootButtons[0].name = 'btn_back'
        app.shootButtons[0].target = 'format'

    for button in app.shootButtons:
        button.draw(app)

    #countdown button
    if app.counting:

        drawLabel(f'{app.countdown}', 248, 268, size=120, fill='white', bold=True, opacity=85)
    elif len(app.thumbnails) < camShots:
        drawImage(app.images['btn_start_shoot'], 188, 208, align='left-top')

    #flash
    if app.flash > 0:
        drawRect(24, 100, 448, 336, fill='white')
    #photogrid
    for i in range(6):
        row = i // 2
        col = i % 2
        x = 496 + col * 146
        y = 100 + row * 118
        if i < len(app.thumbnails):
            drawImage(app.thumbnails[i], x, y, align='left-top')
        else:
            drawRect(x, y, 134, 100, fill=rgb(208, 213, 220))

def shoot_onStep(app):
    ok, frame = app.cam.read()
    if ok:
        cropped = frame[:, 240:1680]
        mirrored = cv2.flip(cropped, 1)
        fixedColors = cv2.cvtColor(mirrored, cv2.COLOR_BGR2RGB)
        shrinked = cv2.resize(fixedColors, (448, 336))
        app.pilFrame = Image.fromarray(shrinked)
        app.preview = CMUImage(app.pilFrame)
    #countdown
    if app.counting:
        app.stepCount+=1
        if app.stepCount % 30 == 0:
            app.countdown-=1
            if app.countdown == 0:
                app.photos.append(app.pilFrame)
                app.thumbnails.append(CMUImage(app.pilFrame.resize((134, 100))))
                app.flash = 5
                if len(app.thumbnails) < camShots:
                    app.countdown = 3
                else:
                    app.counting = False
    if app.flash > 0:
        app.flash -= 1
def shoot_onMousePress(app, mouseX, mouseY):
    if app.counting:
        return
    c, y, w, h = 188, 208, 120, 120
    if c <= mouseX and mouseX <= c + w and (y <= mouseY and mouseY <= y + h):
        if app.counting == False and len(app.thumbnails) < camShots:
            app.counting = True
            app.countdown = 3
            app.stepCount = 0

    for button in app.shootButtons:
        if button.contains(mouseX, mouseY):
            if button.target == 'pick' and len(app.photos) < camShots:
                continue
            elif button.target == None:
                app.photos = []
                app.thumbnails = []
                app.picks = []
            else:
                setActiveScreen(button.target)

def pick_redrawAll(app):
    drawImage(app.images['title_pick'], 234, 16, align='left-top')
    if len(app.picks) == picNums[app.layout]:
        app.pickButtons[0].name = 'btn_next_filled'

    else:
        app.pickButtons[0].name = 'btn_next'

    #photo options
    for i in range(6):
        row = i // 2
        col = i % 2
        x = 146 + col * 146
        y = 132 + row * 118
        drawImage(app.thumbnails[i], x, y, align='left-top')
        if i in app.picks:
            drawRect(x, y, 134, 100, fill=None, border=rgb(254, 0, 137), borderWidth=2)
            drawCircle(x + 14, y +14, 11, fill=rgb(254, 0, 137))
            drawLabel(f'{app.picks.index(i) + 1}', x+14, y+14, size = 12, fill='white')
    #photostrip preview
    drawRect(506, 96, 148, 408, fill='white', border=rgb(229, 231, 235), borderWidth=2)
    for i in range(picNums[app.layout]):
        if i < len(app.picks):
            photoNum = app.picks[i]
            drawImage(app.thumbnails[photoNum], 524, 114 + i * 96, width=112, height=84, align='left-top')
        else:

            drawRect(524, 114 + i * 96, 112, 84, fill=rgb(208, 213, 220))
    for button in app.pickButtons:
        button.draw(app)

def pick_onMousePress(app, mouseX, mouseY):
    for i in range(6):
        row = i // 2
        col = i % 2
        x = 146 + col * 146
        y = 132 + row * 118
        if x <= mouseX and mouseX <= x + 134 and (y <= mouseY and mouseY <= y + 100):
            if i in app.picks:
                app.picks.remove(i)
            elif len(app.picks) < picNums[app.layout]:
                app.picks.append(i)

    for button in app.pickButtons:
        if button.contains(mouseX, mouseY):
            if button.target == 'frame' and len(app.picks) < picNums[app.layout]:
                continue

            setActiveScreen(button.target)

def frame_redrawAll(app):
    drawImage(app.images['title_frame'], 234, 16, align='left-top')
    if app.frameChoice != None:
        app.frameButtons[1].name = 'btn_next_filled'

    else:
        app.frameButtons[1].name = 'btn_next'

    #photostrip preview
    drawPreview(app, 148, 304)
    #frame panel on right
    drawRect(260, 143, 500, 365, fill=rgb(248, 248, 248), border=rgb(153, 153, 153), borderWidth=1)
    #color tabs + frame selection
    if app.frameTab == 'colors':
        drawImage(app.images['tab_colors_on'], 260, 100, align='left-top')
        drawImage(app.images['tab_themes_off'], 390, 100, align='left-top')
    else:
        drawImage(app.images['tab_colors_off'], 260, 100, align='left-top')
        drawImage(app.images['tab_themes_on'], 390, 100, align='left-top')

        for i in range(len(frameThemes)):
            theme = frameThemes[i]
            x = 294 + i * 106
            y = 175
            drawImage(app.themeCards[theme], x + 42, y + 70, align='center')
            drawLabel(theme, x + 42, y + 155, size=12, fill=rgb(115, 115, 115))
            if app.frameChoice == ('theme', theme):
                drawRect(x, y, 84, 140, fill=None, border=rgb(254, 0, 137), borderWidth=3)

    if app.frameTab == 'colors':

        for i in range(len(SWATCH_COLORS)):
            row = i // 6
            col = i % 6
            drawRect(294 + col * 76, 175 + row * 76, 52, 52, fill = rgb(*SWATCH_COLORS[i]), border =rgb(217, 217, 217), borderWidth=1)
            if app.frameChoice == ('color', i):
                drawRect(294 + col * 76, 175 + row * 76, 52, 52, fill=None, border='white', borderWidth=3)

    for button in app.frameButtons:
        button.draw(app)

def frame_onMousePress(app, mouseX, mouseY):
    if 260 <= mouseX and mouseX <= 260 + 130 and (100 <= mouseY and mouseY <= 100 + 44):
        app.frameTab = 'colors'
    elif 390 <= mouseX and mouseX <= 390 + 130 and (100 <= mouseY and mouseY <= 100 + 44):
        app.frameTab = 'themes'

    #choosing color frames
    if app.frameTab == 'colors':
         for i in range(len(SWATCH_COLORS)):
                row = i // 6
                col = i % 6
                x = 294 + col * 76
                y = 175 + row * 76
                if x <= mouseX and mouseX <= x + 52 and (y <= mouseY and mouseY <= y + 52):
                    app.frameChoice = ('color', i)
    else:
        for i in range(len(frameThemes)):
            x = 294 + i * 106
            y = 175
            if x <= mouseX and mouseX <= x + 84 and (y <= mouseY and mouseY <= y + 140):
                app.frameChoice = ('theme', frameThemes[i])
    for button in app.frameButtons:
        if button.contains(mouseX, mouseY):
            if button.target == 'decorate' and app.frameChoice == None:
                continue

            setActiveScreen(button.target)

#frame_onScreenActivate makes the frames on the theme tab and preview appear at a correct size since the OG pngs are bigger
def frame_onScreenActivate(app):
    app.themeCards = {}
    for theme in frameThemes:
        img = Image.open(f'assets/frames/frame_{theme}_{app.layout}.png')
        img.thumbnail((84, 140))
        app.themeCards[theme] = CMUImage(img)
    w, h = frameSizes[app.layout]
    scale = previewScales[app.layout]
    app.themeStrips = {}
    for theme in frameThemes:
        img = Image.open(f'assets/frames/frame_{theme}_{app.layout}.png')
        app.themeStrips[theme] = CMUImage(img.resize((int(w * scale), int(h * scale))))

def decorate_redrawAll(app):
    drawImage(app.images['title_decorate'], 322, 27, align='left-top')
    drawImage(app.images['header_stickers'], 75, 68, align='left-top')
    drawImage(app.images['header_pen'], 578, 68, align='left-top')

    #strip preview
    drawPreview(app, 391, 298)

    for row in range(4):
        for col in range(2):
            drawImage(app.images['slot_bg'], (42 + col * 110), (132 + row * 92), width=76, height=76, align='left-top')
            i = row * 2 + col
            drawImage(app.images[page1_stickers[i]], 52 + col * 110, 142 + row * 92, width=56, height=56, align='left-top')
    #the pen side
    drawRect(523, 112, 239, 404, fill=rgb(248, 248, 248), border = rgb(153, 153, 153), borderWidth = 1)
    drawRect(537, 132, 214, 150, fill=rgb(231, 231, 231))
    for i in range(len(pen_colors)):
        row = i // 4
        col = i % 4
        cx = 565 + col * 54
        cy = 197 + row * 38
        drawCircle(cx, cy, 13, fill= rgb(*pen_colors[i]), border =rgb(204, 204, 204), borderWidth=2)
        #current selected color has outline
        if pen_colors[i] == app.penColor:
            drawCircle(cx, cy, 17, fill=None, border =rgb(254, 0, 137), borderWidth=2)

    #select pen size
    sizesDisplayed = [5, 9, 13]
    for i in range(len(penSizes)):
        cx = 571 + i * 72
        drawCircle(cx, 354, sizesDisplayed[i], fill=rgb(64, 64, 64))
        if penSizes[i] == app.penSize:
            drawCircle(cx, 354, 17, fill=None, border=rgb(254, 0, 137), borderWidth=2)


    drawImage(app.images['label_color'], 548, 146, width=44, height=17, align='left-top')
    drawImage(app.images['label_size'], 548, 310, width=33, height=17, align='left-top')
    drawImage(app.images['btn_undo'], 571, 400, align='left-top')
    drawImage(app.images['btn_clear'], 651, 400, align='left-top')

    #pen strokes drawn
    for stroke in app.strokes:
        for i in range(len(stroke)):
            x, y, color, size = stroke[i]
            drawCircle(x,y, size, fill=rgb(*color))
            if i > 0:
                x1, y1, color1, size1 = stroke[i - 1]
                drawLine(x1, y1, x, y, fill=rgb(*color), lineWidth=size * 2)
    #stickers placed
    for sticker in app.placed:
        sticker.draw(app)

    #select sticker
    if app.selected != None:
        sticker = app.placed[app.selected]
        half = sticker.size /2
        drawRect(sticker.x-half, sticker.y-half, sticker.size, sticker.size, fill=None, border=rgb(254, 0 ,137), borderWidth=2)

    for button in app.decorateButtons:
        button.draw(app)

def decorate_onMousePress(app, mouseX, mouseY):
    #click to add sticker from panel
    for i in range(len(page1_stickers)):
        row = i // 2
        col = i % 2
        x = 52 + col * 110
        y = 142 + row * 92
        if x <= mouseX and mouseX <= x + 56 and (y <= mouseY and mouseY <= y + 56):
            app.placed.append(Sticker(page1_stickers[i], 391, 298))
            app.selected = len(app.placed) -1
            return

    #select and grab placed sticker
    for i in range(len(app.placed) - 1, -1, -1):
        sticker = app.placed[i]
        if sticker.contains(mouseX, mouseY):
            app.selected = i
            app.dragging = True
            app.offsetX = mouseX - sticker.x
            app.offsetY = mouseY - sticker.y
            return
    #deselect when mouse hits are not on stickers
    app.selected = None

    #start a pen stroke
    left, top, previewW, previewH, scale = getPreviewBox(app, 391, 298)
    if inBox(mouseX, mouseY, left, top, previewW, previewH):
        app.strokes.append([(mouseX, mouseY, app.penColor, app.penSize)])
        app.drawing = True
        app.selected = None
        return
    #clear button
    x = 651
    y = 400
    w = 64
    h = 40
    if inBox(mouseX, mouseY, x, y, w, h):
        app.placed = []
        app.strokes = []
        app.selected = None
    #pen color
    for i in range(len(pen_colors)):
        cx = 565 + (i % 4) * 54
        cy = 197 + (i // 4) * 38
        if ((mouseX - cx)**2 + (mouseY - cy)**2) ** 0.5 <= 13:
            app.penColor = pen_colors[i]
    #pen size
    for i in range(len(penSizes)):
        cx = 571 + i * 72
        if ((mouseX - cx)**2 + (mouseY - 354)**2) ** 0.5 <= 13:
            app.penSize = penSizes[i]

    #undo stroke
    if inBox(mouseX, mouseY, 571, 400, 64, 40):
        if len(app.strokes) > 0:
            app.strokes.pop()


    for button in app.decorateButtons:
        if button.contains(mouseX, mouseY):
            setActiveScreen(button.target)

def decorate_onMouseDrag(app, mouseX, mouseY):
    if app.dragging:
        sticker = app.placed[app.selected]
        sticker.x = mouseX - app.offsetX
        sticker.y = mouseY - app.offsetY
    elif app.drawing:
        left, top, previewW, previewH, scale = getPreviewBox(app, 391, 298)
        if inBox(mouseX, mouseY, left, top, previewW, previewH):
            app.strokes[-1].append((mouseX, mouseY, app.penColor, app.penSize))


def decorate_onMouseRelease(app, mouseX, mouseY):
    app.dragging = False
    app.drawing = False

def decorate_onKeyPress(app, key):
    if key in ['backspace', 'delete']:
        if app.selected != None:
            app.placed.pop(app.selected)
            app.selected = None

def filter_redrawAll(app):
    drawImage(app.images['title_filter'], 298, 25, align='left-top')
    #filter previews loop
    for i in range(len(filterNames)):
        name = filterNames[i]
        cx = filterCenterX[i]
        drawImage(app.filterPreviews[name], cx, 284, align='center')
        if app.filter == name:
            left, top, previewW, previewH, scale = getPreviewBox(app, cx, 284)
            drawRect(left, top, previewW, previewH, fill=None, border=rgb(254, 0, 137), borderWidth=3)

        drawImage(app.images['label_bw'], 167, 506, align='left-top')
        drawImage(app.images['label_original'], 358, 506, align='left-top')
        drawImage(app.images['label_glow'], 579, 506, align='left-top')
        for button in app.filterButtons:
            button.draw(app)

def filter_onMousePress(app, mouseX, mouseY):
    #filter loop mouse press is same structure as sticker panel mouse press
    for i in range(len(filterNames)):
        left, top, previewW, previewH, scale = getPreviewBox(app, filterCenterX[i], 284)
        if inBox(mouseX, mouseY, left, top, previewW, previewH):
            app.filter = filterNames[i]


    for button in app.filterButtons:
        if button.contains(mouseX, mouseY):
            setActiveScreen(button.target)

#builds all 3 previews at once so you can see them all on the screen
def filter_onScreenActivate(app):
    w, h = frameSizes[app.layout]
    scale = previewScales[app.layout]
    app.filterPreviews = {}
    for name in filterNames:
        img = makeFinalImage(app, name)
        app.filterPreviews[name] = CMUImage(img.resize((int(w * scale), int(h * scale))))

def done_redrawAll(app):
    drawImage(app.images['title_done'], 354, 25, align='left-top')
    drawImage(app.finalPreview, 400, 290, align='center')

    for button in app.doneButtons:
        button.draw(app)

def done_onMousePress(app, mouseX, mouseY):

    for button in app.doneButtons:
        if button.contains(mouseX, mouseY):
            if button.target == 'home':

                #save to downloads interaction
                stamp = datetime.now().strftime('%Y%m%d_%H%M%S')
                path = os.path.expanduser(f'~/Downloads/photobooth_{stamp}.png')
                app.finalImage.save(path)

                #done and reset for next user
                app.photos = []
                app.thumbnails = []
                app.picks = []
                app.frameChoice = None
                app.layout = None
                app.placed = []
                app.selected = None
                app.strokes = []
                app.filter = 'original'

            setActiveScreen(button.target)
def done_onScreenActivate(app):

    w, h = frameSizes[app.layout]
    scale = previewScales[app.layout]
    app.finalImage = makeFinalImage(app, app.filter)
    app.finalPreview = CMUImage(app.finalImage.resize((int(w * scale), int(h * scale))))

#helper functions
#getPreviewBox returns the position, size, and scale of the strip preview
def getPreviewBox(app, centerX, centerY):
    w, h = frameSizes[app.layout]
    scale = previewScales[app.layout]
    previewW = w * scale
    previewH = h * scale
    left = centerX - previewW / 2
    top = centerY - previewH / 2
    return left, top, previewW, previewH, scale

#drawPreview draws the strip preview with its frame and picked photos
def drawPreview(app, centerX, centerY):
    left, top, previewW, previewH, scale = getPreviewBox(app, centerX, centerY)

    #color frame chosen
    currBG= 'white'
    if app.frameChoice != None and app.frameChoice[0] == 'color':
        currBG = rgb(*SWATCH_COLORS[app.frameChoice[1]])
    drawRect(left, top, previewW, previewH, fill=currBG, border=rgb(229, 231, 235), borderWidth=2)
    #selected photos in preview strip
    windows = frameWindows[app.layout]

    for i in range(len(app.picks)):
        photoNum = app.picks[i]
        wx, wy = windows[i]
        drawImage(app.thumbnails[photoNum], left + wx * scale, top + wy * scale, width=448 * scale, height=336 * scale, align='left-top')

    #themed frame chosen
    if app.frameChoice != None and app.frameChoice[0] == 'theme':
        drawImage(app.themeStrips[app.frameChoice[1]], left, top, align='left-top')

#inBox returns the true/false for if the mouse clicks in the button region
def inBox(mouseX, mouseY, x, y, w, h):
    return x <= mouseX and mouseX <= x + w and (y <= mouseY and mouseY <= y + h)

#applyFilter returns a filtered copy of the photo
def applyFilter(img, filterName):
    if filterName == 'bw':
        return ImageOps.grayscale(img).convert('RGB')
    elif filterName == 'glow':
        blurred = img.filter(ImageFilter.GaussianBlur(8))
        soft = Image.blend(img, blurred, 0.4)
        return ImageEnhance.Brightness(soft).enhance(1.15)
    return img


#makeFinalImage builds the full size strip that gets saved
def makeFinalImage(app, filterName):
    w, h = frameSizes[app.layout]

    #if color frame chosen:
    if app.frameChoice[0] == 'color':
        color = SWATCH_COLORS[app.frameChoice[1]]
    else:
        color = 'white'
    final = Image.new('RGB', (w, h), color)
    #picked photos here
    for i in range(len(app.picks)):
        photoNum = app.picks[i]
        final.paste(applyFilter(app.photos[photoNum], filterName), frameWindows[app.layout][i])

    #add theme frame (if chosen)
    if app.frameChoice != None and app.frameChoice[0] == 'theme':
        theme = app.frameChoice[1]
        frame = Image.open(f'assets/frames/frame_{theme}_{app.layout}.png').convert('RGBA')
        final.paste(frame, (0, 0), frame)

    #preview box info, used to convert pen and stickers to their full size
    left, top, previewW, previewH, scale = getPreviewBox(app, 391, 298)

    #pen strokes in final image
    draw = ImageDraw.Draw(final)
    for stroke in app.strokes:
        for i in range(len(stroke)):
            x, y, color, size = stroke[i]
            fullX = (x - left) / scale
            fullY = (y - top) / scale
            fullR = size / scale
            draw.ellipse((fullX - fullR, fullY - fullR, fullX + fullR, fullY + fullR), fill=color)
            if i > 0:
                x1, y1, color1, size1 = stroke[i - 1]
                prevX = (x1 - left) / scale
                prevY = (y1 - top) / scale
                draw.line((prevX, prevY, fullX, fullY), fill=color, width=int(fullR * 2))


    for sticker in app.placed:
        #convert center size back
        fullX = (sticker.x - left) / scale
        fullY = (sticker.y - top) / scale
        #convert sticker back to size
        fullSize = int(sticker.size / scale)
        #open and resize sticker png
        finalSticker = Image.open(f'assets/stickers/{sticker.name}.png').convert('RGBA')
        finalSticker = finalSticker.resize((fullSize, fullSize))
        final.paste(finalSticker, (int(fullX-fullSize / 2), int(fullY - fullSize / 2)), finalSticker)

    return final


class Button:
    def __init__(self, name, x, y, width, height, target):
        self.name = name
        self.x = x
        self.y = y
        self.width = width
        self.height = height
        self.target = target
    def draw(self, app):
        drawImage(app.images[self.name], self.x, self.y, align='left-top' )

    def contains(self, mouseX, mouseY):
        return ((self.x <= mouseX and mouseX <= self.x + self.width) and (self.y <= mouseY and mouseY <= self.y + self.height))

class Sticker:
    def __init__(self, name, x, y):
        self.name = name
        self.x = x
        self.y = y
        self.size = 40

    def draw(self, app):
        drawImage(app.images[self.name], self.x, self.y, width=self.size, height=self.size, align='center' )

    def contains(self, mouseX, mouseY):
        halved = self.size/2
        return ((self.x - halved <= mouseX and mouseX <= self.x + halved) and (self.y - halved<= mouseY and mouseY <= self.y + halved))


runAppWithScreens(initialScreen='home', width=800, height=600)
