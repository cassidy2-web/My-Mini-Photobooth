# My Mini Photobooth

This is a purikura-inspired photobooth app! You can pick a layout, take six photos, choose your favorites, then decorate and save your strip.

Designed in Figma, built in Python. [Read the case study in my portfolio here](https://cassidycui.framer.website/projects/mini-photobooth) 

## What it does

1. **Pick a format:** 4-photo strip, 2-photo tall strip, or 2x2 grid
2. **Strike a pose:** 6 webcam shots, each on a 3 second countdown, with a retake option
3. **Choose your favorites:** numbered badges show the order while a preview strip fills in
4. **Choose a frame:** 14 solid colors or 4 themed frames
5. **Decorate:** drag stickers onto the strip and draw with a pen (8 colors, 3 sizes, undo and clear)
6. **Pick a filter:** live previews of black and white, original, and glow
7. **Save:** exports a full size PNG to your Downloads folder

To remove a sticker, click it and press the delete key.

## HOW TO RUN

You need Python 3 and a webcam.

```
pip install cmu-graphics opencv-python pillow
python3 main.py
```

The first time you run it, your computer will ask for camera access. Click allow, then fully quit and reopen your terminal or editor and run the app again.

## Credits

- UI designed in Figma by Cassidy Cui
- Inspired by purikura booths, mysketchbooth.com, bearbooth.app, and meibooth.com
- Some frame patterns and sticker images were sourced from Pinterest


Originally made for 15-112 at Carnegie Mellon, Fall 2026.
