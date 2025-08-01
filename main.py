from PIL import Image, ImageFont, ImageDraw
from term_image.image import AutoImage
import textwrap
import art
import os
import configparser as cf
import re
import sys
import base64
import webbrowser
import math

temppath = ''

config = cf.ConfigParser()
is_config_here = os.path.isfile("config.ini")
if not is_config_here:
    config.add_section("Config")
    config.set("Config", "kgp", "False")
    config.set("Config", "lang", "ru")
    with open('config.ini', "w") as cfg:
        config.write(cfg)
config.read("config.ini")

kgp = config.getboolean("Config", "kgp")
lang = config.get("Config", "lang")

translations = {
    "Выбрать предустановленный фон (1) или пользовательский (2)? ": {
        "eng": "Choose preset background (1) or custom (2)? ",
        "ru": "Выбрать предустановленный фон (1) или пользовательский (2)? "
    },
    "Панельки? (1) Лес? (2) Вернуться к польз.? (3) ": {
        "eng": "Panels? (1) Forest? (2) Return to custom? (3) ",
        "ru": "Панельки? (1) Лес? (2) Вернуться к польз.? (3) "
    },
    "Пользовательский путь (0) Фоны (1-8) ": {
        "eng": "Custom path (0) Backgrounds (1-8) ",
        "ru": "Пользовательский путь (0) Фоны (1-8) "
    },
    "Файла нет, путь не абсолютный, или он не является изображением": {
        "eng": "File not found, path not absolute, or not an image",
        "ru": "Файла нет, путь не абсолютный, или он не является изображением"
    },
    "Не число": {
        "eng": "Not a number",
        "ru": "Не число"
    },
    "Число слишком большое!": {
        "eng": "Number too large!",
        "ru": "Число слишком большое!"
    },
    "Уверен? (y/n)": {
        "eng": "Are you sure? (y/n) ",
        "ru": "Уверен? (y/n)"
    },
    "Попробуйте снова": {
        "eng": "Try again",
        "ru": "Попробуйте снова"
    },
    "Пользовательский путь (0) Фоны (1-7) ": {
        "eng": "Custom path (0) Backgrounds (1-7) ",
        "ru": "Пользовательский путь (0) Фоны (1-7) "
    },
    "Введите путь: ": {
        "eng": "Enter path: ",
        "ru": "Введите путь: "
    },
    "Текст снизу: ": {
        "eng": "Bottom text: ",
        "ru": "Текст снизу: "
    },
    "Текст сверху: ": {
        "eng": "Top text: ",
        "ru": "Текст сверху: "
    }
}

def t(text):
    if lang == "eng":
        return translations.get(text, {}).get("eng", text)
    else:
        return translations.get(text, {}).get("ru", text)
def is_valid_image_pillow(file_name):
    if not os.path.isfile(file_name):
        return False
    try:
        with Image.open(file_name) as img:
            img.verify()
            return True
    except (IOError, SyntaxError):
        return False

def displayimg(path):
    chunk_size = 4096  # Typical chunk size for KGP protocol

    with open(path, "rb") as f:
        img_bytes = f.read()

    data = base64.b64encode(img_bytes)

    while data:
        chunk, data = data[:chunk_size], data[chunk_size:]
        more = 1 if data else 0
        # Compose the Kitty graphics protocol escape sequence:
        # ESC _ G <control-data>; <base64-payload> ESC \
        escape_sequence = (
            b"\033_G"
            + b"f=100;"  # f=100 means JPEG format
            + b"m=%d;" % more
            + b"a=T;"    # 'a=T' means transmit and display image
            + chunk
            + b"\033\\"
        )
        sys.stdout.buffer.write(escape_sequence)
        sys.stdout.flush()
    print()  # Optional: print newline after image for clearer prompt

print(art.text2art("shpgen"))
pathchoice = input(t("Выбрать предустановленный фон (1) или пользовательский (2)? "))
path = "/images/"
match pathchoice:
    case "1":
        cath = input(t("Панельки? (1) Лес? (2) Вернуться к польз.? (3) "))
        match cath:
            case "1":
                path += "russiacore/"
                usr = ''
                while usr == '' or usr not in map(str, range(9)):
                    usr = input(t("Пользовательский путь (0) Фоны (1-8) "))
                    if usr == '0':
                        while not is_valid_image_pillow(path):
                            path = input(t("Введите путь: "))
                            if not is_valid_image_pillow(path) or not os.path.isabs(path):
                                print(t("Файла нет, путь не абсолютный, или он не является изображением"))

                    elif not bool(re.fullmatch(r'[+-]?(\d+(\.\d*)?|\.\d+)([eE][+-]?\d+)?', usr)):
                        print(t("Не число"))
                        continue
                    elif int(usr) > 8:
                        print(t("Число слишком большое!"))
                    else:

                        temppath = os.path.join(os.getcwd(), path.lstrip("/"), usr + ".jpg")
                        if kgp:
                            prev = Image.open(temppath)
                            previmg= AutoImage(prev)
                            previmg.draw()
                        else:
                            webbrowser.open(f"file:///{temppath}")
                        sure = ''
                        while sure != 'y' and sure != 'n':
                            sure = input(t("Уверен? (y/n)")).lower()
                            if sure == 'y':
                                path = temppath
                            elif sure == 'n':
                                usr = ''
                                break
                            else:
                                print(t('Попробуйте снова'))
            case "2":
                path += "forest/"
                usr = ''
                while usr == '' or usr not in map(str, range(8)):
                    usr = input(t("Пользовательский путь (0) Фоны (1-7) "))
                    if usr == '0':
                        while not is_valid_image_pillow(path) or not os.path.isabs(path):
                            path = input("Введите путь: ")
                            if not is_valid_image_pillow(path) or not os.path.isabs(path):
                                print(t("Файла нет, путь не абсолютный, или он не является изображением"))

                    elif not bool(re.fullmatch(r'[+-]?(\d+(\.\d*)?|\.\d+)([eE][+-]?\d+)?', usr)):
                        print(t("Не число"))
                        continue
                    elif int(usr) > 7:
                        print(t("Число слишком большое!"))
                    else:
                        temppath = os.getcwd() + path + usr + ".jpg"
                        if kgp:
                            prev = Image.open(temppath)
                            previmg= AutoImage(prev)
                            previmg.draw()

                        else:
                            webbrowser.open(f"file:///{temppath}")
                        sure = ''
                        while sure != 'y' and sure != 'n':
                            sure = input(t("Уверен? (y/n)")).lower()
                            if sure == 'y':
                                path = temppath
                            elif sure == 'n':
                                usr = ''
                                break
                            else:
                                print(t('Попробуйте снова'))
    case '2':
        while not is_valid_image_pillow(path) or not os.path.isabs(path):
            path = input(t("Введите путь: "))
            if not is_valid_image_pillow(path) or not os.path.isabs(path):
                print(t("Файла нет, путь не абсолютный, или он не является изображением"))
img = Image.open(path)
h = img.height
w = img.width
letters_in_a_line = math.floor(w/(h/15))
lower_text = input(t("Текст снизу: "))
higher_text = input(t("Текст сверху: "))
font = ImageFont.truetype("unicode.impact.ttf", size=h/16)
font_width = font.size * 0.6

lower_text = '\n'.join(textwrap.wrap(lower_text, width=letters_in_a_line))
higher_text = '\n'.join(textwrap.wrap(higher_text, width=letters_in_a_line))

draw = ImageDraw.Draw(img)

lower_width = font.getlength(lower_text)
higher_width = font.getlength(higher_text)
lower_x = (img.width - lower_width) / 2
higher_x = (img.width - higher_width) / 2

line_height = font.getbbox("Ay")[3] + math.floor(font.size / 15) * 2
lower_lines = lower_text.count('\n') + 1
higher_lines = higher_text.count('\n') + 1

lower_y = img.height - (lower_lines * line_height) - 10
higher_y = 10


stroke = math.floor(font.size / 15)
line_height = font.getbbox("Ay")[3] + stroke * 2

# --- Top text ---
higher_lines = higher_text.split('\n')
for i, line in enumerate(higher_lines):
    line_width = draw.textlength(line, font=font )
    x = (img.width - line_width) / 2
    y = 10 + i * line_height
    draw.text((x, y), line, fill=(255, 255, 255),
              stroke_width=stroke, stroke_fill=(0, 0, 0), font=font)

# --- Bottom text ---
lower_lines = lower_text.split('\n')
for i, line in enumerate(lower_lines):
    line_width = draw.textlength(line, font=font)
    x = (img.width - line_width) / 2
    y = img.height - (len(lower_lines) - i) * line_height - 10
    draw.text((x, y), line, fill=(255, 255, 255),
              stroke_width=stroke, stroke_fill=(0, 0, 0), font=font)

img.save('shitpost.jpg')
