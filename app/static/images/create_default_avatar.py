"""
Generate a simple default avatar PNG.
Run this once: python app/static/images/create_default_avatar.py
If you don't have Pillow, just place any 200x200 PNG named default_avatar.png
in the app/static/images/ folder.
"""
try:
    from PIL import Image, ImageDraw, ImageFont
    img = Image.new('RGB', (200, 200), '#e2e8f0')
    draw = ImageDraw.Draw(img)
    # Draw a simple user silhouette circle
    draw.ellipse([70, 40, 130, 100], fill='#94a3b8')
    draw.ellipse([50, 110, 150, 200], fill='#94a3b8')
    img.save('default_avatar.png')
    print("✅ default_avatar.png created!")
except ImportError:
    # Fallback: create a minimal 1x1 PNG manually
    import struct, zlib
    def create_minimal_png(filename):
        signature = b'\x89PNG\r\n\x1a\n'
        # IHDR
        ihdr_data = struct.pack('>IIBBBBB', 1, 1, 8, 2, 0, 0, 0)
        ihdr_crc = zlib.crc32(b'IHDR' + ihdr_data) & 0xffffffff
        ihdr = struct.pack('>I', 13) + b'IHDR' + ihdr_data + struct.pack('>I', ihdr_crc)
        # IDAT
        raw = zlib.compress(b'\x00\xc8\xd6\xde')
        idat_crc = zlib.crc32(b'IDAT' + raw) & 0xffffffff
        idat = struct.pack('>I', len(raw)) + b'IDAT' + raw + struct.pack('>I', idat_crc)
        # IEND
        iend_crc = zlib.crc32(b'IEND') & 0xffffffff
        iend = struct.pack('>I', 0) + b'IEND' + struct.pack('>I', iend_crc)
        with open(filename, 'wb') as f:
            f.write(signature + ihdr + idat + iend)
        print(f"✅ Minimal {filename} created!")
    create_minimal_png('default_avatar.png')