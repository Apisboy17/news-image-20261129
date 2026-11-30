import zlib
import struct
import os
import json

def create_png(width, height, pixels):
    """
    Creates a PNG file from a list of pixels (flattened R, G, B values).
    pixels: list of integers [R, G, B, R, G, B, ...]
    """
    # PNG signature
    png_header = b'\x89PNG\r\n\x1a\n'
    
    # IHDR chunk
    # Width (4 bytes), Height (4 bytes), Bit depth (1), Color type (1), 
    # Compression method (1), Filter method (1), Interlace method (1)
    # Color type 2 is RGB
    ihdr_data = struct.pack('>IIBBBBB', width, height, 8, 2, 0, 0, 0)
    ihdr_chunk = make_chunk(b'IHDR', ihdr_data)
    
    # IDAT chunk (pixel data)
    # Each row starts with a filter byte (0 for None)
    idat_raw = b''
    for y in range(height):
        idat_raw += b'\x00' # Filter type 0
        row = pixels[y * width * 3 : (y + 1) * width * 3]
        idat_raw += bytes(row)
    
    idat_compressed = zlib.compress(idat_raw)
    idat_chunk = make_chunk(b'IDAT', idat_compressed)
    
    # IEND chunk
    iend_chunk = make_chunk(b'IEND', b'')
    
    return png_header + ihdr_chunk + idat_chunk + iend_chunk

def make_chunk(type, data):
    length = len(data)
    chunk = struct.pack('>I', length) + type + data
    crc = zlib.crc32(type + data)
    chunk += struct.pack('>I', crc & 0xffffffff)
    return chunk

# Simple 5x7 Font (bitmaps)
# Each character is 5 bits wide, 7 bits high, stored as 7 bytes (one per row)
FONT = {
    'A': [0x04, 0x0a, 0x11, 0x11, 0x1f, 0x11, 0x11],
    'B': [0x1e, 0x11, 0x11, 0x1e, 0x11, 0x11, 0x1e],
    'C': [0x0e, 0x11, 0x10, 0x10, 0x10, 0x11, 0x0e],
    'D': [0x1e, 0x11, 0x11, 0x11, 0x11, 0x11, 0x1e],
    'E': [0x1f, 0x10, 0x10, 0x1e, 0x10, 0x10, 0x1f],
    'F': [0x1f, 0x10, 0x10, 0x1e, 0x10, 0x10, 0x10],
    'G': [0x0e, 0x11, 0x10, 0x17, 0x11, 0x11, 0x0f],
    'H': [0x11, 0x11, 0x11, 0x1f, 0x11, 0x11, 0x11],
    'I': [0x0e, 0x04, 0x04, 0x04, 0x04, 0x04, 0x0e],
    'J': [0x07, 0x02, 0x02, 0x02, 0x02, 0x12, 0x0c],
    'K': [0x11, 0x12, 0x14, 0x18, 0x14, 0x12, 0x11],
    'L': [0x10, 0x10, 0x10, 0x10, 0x10, 0x10, 0x1f],
    'M': [0x11, 0x1b, 0x15, 0x11, 0x11, 0x11, 0x11],
    'N': [0x11, 0x11, 0x19, 0x15, 0x13, 0x11, 0x11],
    'O': [0x0e, 0x11, 0x11, 0x11, 0x11, 0x11, 0x0e],
    'P': [0x1e, 0x11, 0x11, 0x1e, 0x10, 0x10, 0x10],
    'Q': [0x0e, 0x11, 0x11, 0x11, 0x15, 0x12, 0x0d],
    'R': [0x1e, 0x11, 0x11, 0x1e, 0x14, 0x12, 0x11],
    'S': [0x0f, 0x10, 0x10, 0x0e, 0x01, 0x01, 0x1e],
    'T': [0x1f, 0x04, 0x04, 0x04, 0x04, 0x04, 0x04],
    'U': [0x11, 0x11, 0x11, 0x11, 0x11, 0x11, 0x0e],
    'V': [0x11, 0x11, 0x11, 0x11, 0x11, 0x0a, 0x04],
    'W': [0x11, 0x11, 0x11, 0x15, 0x15, 0x1b, 0x11],
    'X': [0x11, 0x11, 0x0a, 0x04, 0x0a, 0x11, 0x11],
    'Y': [0x11, 0x11, 0x0a, 0x04, 0x04, 0x04, 0x04],
    'Z': [0x1f, 0x01, 0x02, 0x04, 0x08, 0x10, 0x1f],
    '0': [0x0e, 0x11, 0x13, 0x15, 0x19, 0x11, 0x0e],
    '1': [0x04, 0x0c, 0x04, 0x04, 0x04, 0x04, 0x0e],
    '2': [0x0e, 0x11, 0x01, 0x02, 0x04, 0x08, 0x1f],
    '3': [0x1f, 0x02, 0x04, 0x02, 0x01, 0x11, 0x0e],
    '4': [0x02, 0x06, 0x0a, 0x12, 0x1f, 0x02, 0x02],
    '5': [0x1f, 0x10, 0x1e, 0x01, 0x01, 0x11, 0x0e],
    '6': [0x06, 0x08, 0x10, 0x1e, 0x11, 0x11, 0x0e],
    '7': [0x1f, 0x01, 0x02, 0x04, 0x08, 0x08, 0x08],
    '8': [0x0e, 0x11, 0x11, 0x0e, 0x11, 0x11, 0x0e],
    '9': [0x0e, 0x11, 0x11, 0x0f, 0x01, 0x02, 0x0c],
    ' ': [0x00, 0x00, 0x00, 0x00, 0x00, 0x00, 0x00],
    '.': [0x00, 0x00, 0x00, 0x00, 0x00, 0x00, 0x04],
    ',': [0x00, 0x00, 0x00, 0x00, 0x00, 0x04, 0x08],
    ';': [0x00, 0x04, 0x00, 0x04, 0x04, 0x08, 0x00],
    ':': [0x00, 0x04, 0x00, 0x00, 0x04, 0x00, 0x00],
    '-': [0x00, 0x00, 0x00, 0x1f, 0x00, 0x00, 0x00],
    '/': [0x01, 0x02, 0x04, 0x08, 0x10, 0x00, 0x00],
    '(': [0x02, 0x04, 0x04, 0x04, 0x04, 0x04, 0x02],
    ')': [0x08, 0x04, 0x04, 0x04, 0x04, 0x04, 0x08],
    '+': [0x00, 0x04, 0x04, 0x1f, 0x04, 0x04, 0x00],
}

class Canvas:
    def __init__(self, width, height, bg_color=(255, 255, 255)):
        self.width = width
        self.height = height
        self.pixels = [0] * (width * height * 3)
        for i in range(0, len(self.pixels), 3):
            self.pixels[i] = bg_color[0]
            self.pixels[i+1] = bg_color[1]
            self.pixels[i+2] = bg_color[2]

    def set_pixel(self, x, y, color):
        if 0 <= x < self.width and 0 <= y < self.height:
            idx = (y * self.width + x) * 3
            self.pixels[idx] = color[0]
            self.pixels[idx+1] = color[1]
            self.pixels[idx+2] = color[2]

    def draw_rect(self, x, y, w, h, color):
        for i in range(x, x + w):
            for j in range(y, y + h):
                self.set_pixel(i, j, color)

    def draw_text(self, x, y, text, color, scale=1):
        curr_x = x
        for char in text.upper():
            if char in FONT:
                bitmap = FONT[char]
                for r in range(7):
                    for c in range(5):
                        if (bitmap[r] >> (4 - c)) & 1:
                            for sx in range(scale):
                                for sy in range(scale):
                                    self.set_pixel(curr_x + c * scale + sx, y + r * scale + sy, color)
            curr_x += 6 * scale

def main():
    width = 800
    height = 800
    canvas = Canvas(width, height, (240, 240, 240))
    
    # Header
    canvas.draw_rect(0, 0, 800, 80, (40, 40, 40))
    canvas.draw_text(20, 25, "WORLD NEWS - 29 NOVEMBER 2026", (255, 255, 255), scale=4)
    
    # Main Story: Spain Election
    canvas.draw_rect(20, 100, 760, 200, (255, 255, 255))
    canvas.draw_text(40, 120, "SPAIN SNAP ELECTION", (200, 0, 0), scale=3)
    canvas.draw_text(40, 160, "PP + VOX PROJECTED 190 SEATS", (0, 0, 0), scale=2)
    canvas.draw_text(40, 190, "FAR RIGHT MAY ENTER GOVERNMENT", (0, 0, 0), scale=2)
    canvas.draw_text(40, 220, "POLLS: PP 32%, PSOE 31%, VOX 19%", (50, 50, 50), scale=2)
    
    # Spain Flag Decoration
    canvas.draw_rect(600, 120, 140, 30, (200, 0, 0))
    canvas.draw_rect(600, 150, 140, 40, (255, 200, 0))
    canvas.draw_rect(600, 190, 140, 30, (200, 0, 0))

    # Grid Stories
    # 1. Russia/Ukraine
    canvas.draw_rect(20, 320, 370, 150, (255, 255, 255))
    canvas.draw_text(30, 335, "RUSSIA DOWNS DRONES", (0, 0, 150), scale=2)
    canvas.draw_text(30, 365, "1,246 UKRAINIAN DRONES HIT", (0, 0, 0), scale=1)
    canvas.draw_text(30, 385, "STRIKES IN NIZHYN KILL 7", (0, 0, 0), scale=1)
    
    # 2. Hormuz Tankers
    canvas.draw_rect(410, 320, 370, 150, (255, 255, 255))
    canvas.draw_text(420, 335, "STRAIT OF HORMUZ MINES", (150, 0, 0), scale=2)
    canvas.draw_text(420, 365, "TWO OIL TANKERS HIT", (0, 0, 0), scale=1)
    canvas.draw_text(420, 385, "ONE CARRYING 2M BARRELS", (0, 0, 0), scale=1)

    # 3. Ebola DRC
    canvas.draw_rect(20, 490, 370, 150, (255, 255, 255))
    canvas.draw_text(30, 505, "EBOLA DEATHS EXCEED 6,000", (0, 100, 0), scale=2)
    canvas.draw_text(30, 535, "DR CONGO OUTBREAK CONTINUES", (0, 0, 0), scale=1)

    # 4. Bangladesh
    canvas.draw_rect(410, 490, 370, 150, (255, 255, 255))
    canvas.draw_text(420, 505, "BANGLADESH LOCKDOWN", (100, 100, 0), scale=2)
    canvas.draw_text(420, 535, "120 PLATOONS DEPLOYED", (0, 0, 0), scale=1)
    canvas.draw_text(420, 555, "AWAMI LEAGUE TWO-DAY STRIKE", (0, 0, 0), scale=1)

    # 5. Others
    canvas.draw_rect(20, 660, 760, 60, (255, 255, 255))
    canvas.draw_text(30, 675, "ISRAEL: NETANYAHU MEETS EISENKOT; US/MEXICO: DEA HOTLINE ROW", (50, 50, 50), scale=1)
    canvas.draw_text(30, 695, "EUROPE URGES PALESTINE ELECTIONS FOR EARLY 2027", (50, 50, 50), scale=1)

    # Numbers Strip
    canvas.draw_rect(0, 740, 800, 60, (60, 60, 60))
    canvas.draw_text(150, 760, "1,246 / 350 / 6,000 / 120", (255, 255, 0), scale=3)

    # Output Directory
    out_dir = os.environ.get('MAKEFUN_OUTPUT_DIR', '/output')
    if not os.path.exists(out_dir):
        os.makedirs(out_dir, exist_ok=True)
    
    # Write image.png
    png_data = create_png(width, height, canvas.pixels)
    with open(os.path.join(out_dir, 'image.png'), 'wb') as f:
        f.write(png_data)
    
    # Write entry.png (for the bounty)
    with open(os.path.join(out_dir, 'entry.png'), 'wb') as f:
        f.write(png_data)

    # Write image.json
    image_json = {
        "title": "Spain votes in snap election as far right eyes power; Russia downs 1,246 drones",
        "summary": "Spaniards voted on Sunday 29 November in a snap election that could bring the far right into government for the first time since Franco, while Russia said it shot down 1,246 Ukrainian drones overnight.",
        "number": 1246
    }
    with open(os.path.join(out_dir, 'image.json'), 'w') as f:
        json.dump(image_json, f, indent=2)

if __name__ == "__main__":
    main()
