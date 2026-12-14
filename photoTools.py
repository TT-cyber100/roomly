
import os
import subprocess
import uuid
from PIL import Image, ImageOps

PHOTO_FOLDER = os.path.join(os.path.dirname(__file__), 'item_photos')
MAX_PHOTO_SIZE = 300


try:
    from rembg import remove, new_session
    REMBG_SESSION = new_session('u2net')
except ImportError:
    REMBG_SESSION = None

def removeBackground(picture):
    if REMBG_SESSION == None:
        return picture.convert('RGBA')
    picture = remove(picture, session=REMBG_SESSION)
    box = picture.getchannel('A').getbbox()
    if box != None:
        picture = picture.crop(box)
    return picture


def chooseImageFile():
    script = ('POSIX path of (choose file of type {"public.jpeg", "public.png"} '
              'with prompt "Choose a photo of your item")')
    try:
        result = subprocess.run(['osascript', '-e', script],
                                capture_output=True, text=True)
    except OSError:                  # osascript only exists on macOS
        return None
    if result.returncode != 0:
        return None
    return result.stdout.strip()


def makeItemPhoto(sourcePath):
    picture = Image.open(sourcePath)
    picture = ImageOps.exif_transpose(picture) 
    picture.thumbnail((MAX_PHOTO_SIZE, MAX_PHOTO_SIZE))
    picture = removeBackground(picture)
    os.makedirs(PHOTO_FOLDER, exist_ok=True)
    fileName = uuid.uuid4().hex + '.png'
    picture.save(os.path.join(PHOTO_FOLDER, fileName))
    return fileName

