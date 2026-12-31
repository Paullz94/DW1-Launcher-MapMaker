"""Write the reviewed 55-colour scenery palette plus its transparent entry."""
from io import BytesIO


def encode_indexed_finish(colours, alpha):
    import numpy as np
    from PIL import Image

    if np.any((alpha != 0) & (alpha != 255)):
        raise ValueError("Scenery finish requires fully opaque or transparent pixels.")
    transparent = 55
    indexed = Image.fromarray(colours).quantize(colors=transparent, dither=Image.Dither.NONE)
    pixels = np.asarray(indexed).copy()
    pixels[alpha == 0] = transparent
    result = Image.frombytes("P", indexed.size, pixels.tobytes())
    palette = bytes(indexed.getpalette()[:transparent * 3])
    result.putpalette(palette.ljust((transparent + 1) * 3, b"\0"))
    result.info["transparency"] = transparent
    # 56 entries already require eight-bit indices. Forcing bits=8 also
    # pads PLTE to 256 entries, changing the expected PNG by 600 bytes.
    output = BytesIO()
    result.save(output, format="PNG", optimize=True)
    return result.convert("RGBA"), output.getvalue()
