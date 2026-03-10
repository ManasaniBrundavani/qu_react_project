
import qrcode
import os

def generate_qr(url, filename):
    os.makedirs("qr_codes", exist_ok=True)
    path = f"qr_codes/{filename}.png"
    img = qrcode.make(url)
    img.save(path)
    return path
