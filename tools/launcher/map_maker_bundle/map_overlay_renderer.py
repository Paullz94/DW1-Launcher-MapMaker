"""Draw the editor's two reference layers using bounded texture rows and Pillow."""
from struct import Struct

from PIL import Image, ImageChops

from .base_map_overlay_renderer import *
from . import base_map_overlay_renderer as original
from .psx_tim import VRAM_WIDTH_WORDS

_LOW = bytes(i & 15 for i in range(256))
_HIGH = bytes(i >> 4 for i in range(256))
_QUARTER = [i // 4 for i in range(256)] * 3


def _indices(vram, x, y, width, height, eight_bit):
    """Expand only the visible rectangle. Each 16-bit word stores 2 or 4 indices."""
    count = 2 if eight_bit else 4
    first, skip = divmod(x, count)
    first += 384
    words = (skip + width + count - 1) // count
    # Retain the reader's bounds checks before taking a contiguous slice.
    vram.word(first, y % 256)
    vram.word(first + words - 1, y % 256)
    row = Struct(f"<{words}H")
    packed = bytearray(row.size * height)
    for line in range(height):
        offset = ((y + line) % 256) * VRAM_WIDTH_WORDS + first
        row.pack_into(packed, line * row.size, *vram._words[offset:offset + words])
    if not eight_bit:
        indices = bytearray(len(packed) * 2)
        indices[::2] = packed.translate(_LOW)
        indices[1::2] = packed.translate(_HIGH)
        packed = indices
    result = Image.frombytes("L", (words * count, height), bytes(packed))
    if skip or words * count != width:
        return result.crop((skip, 0, skip + width, height))
    return result


def _palette(vram, clut, eight_bit):
    if eight_bit:
        x, y, size = 0, 480 if clut == -1 else clut + 468, 256
    else:
        x, y, size = clut * 16, 486, 16
    words = [vram.word(x + i, y) for i in range(size)] + [0] * (256 - size)
    channels = tuple(zip(*(decode_psx_bgr555(word) for word in words)))
    visible = [255 if word else 0 for word in words]
    semi = [255 if word & 0x8000 else 0 for word in words]
    return channels, visible, semi


def _blend(back, front, mode):
    if mode == 0:
        return ImageChops.add(back, front, scale=2)
    if mode == 1:
        return ImageChops.add(back, front)
    if mode == 2:
        return ImageChops.subtract(back, front)
    return ImageChops.add(back, front.point(_QUARTER))


def _draw(vram, obj, instance, palettes, over, bare, coverage):
    left, top = max(0, instance.pos_x), max(0, instance.pos_y)
    right = min(over.width, instance.pos_x + obj.width)
    bottom = min(over.height, instance.pos_y + obj.height)
    if left >= right or top >= bottom:
        return
    clut = obj.clut
    eight_bit = clut == -1 or clut >= 16
    indices = _indices(vram, obj.uv_x + left - instance.pos_x, obj.uv_y + top - instance.pos_y,
                       right - left, bottom - top, eight_bit)
    if clut not in palettes:
        palettes[clut] = _palette(vram, clut, eight_bit)
    channels, visible, semi = palettes[clut]
    front = Image.merge("RGB", tuple(indices.point(values) for values in channels))
    mask = indices.point(visible)
    box = left, top, right, bottom
    mode = obj.transparency
    blend_mask = indices.point(semi) if mode in (0, 1, 2, 3) else None
    if blend_mask is not None and blend_mask.getbbox():
        # Blending depends on everything drawn so far, including the floor
        # only in the first view. Use the same order in both views.
        opaque = ImageChops.subtract(mask, blend_mask)
        for dest in (over, bare):
            mixed = _blend(dest.crop(box), front, mode)
            dest.paste(mixed, box, blend_mask)
            dest.paste(front, box, opaque)
    else:
        for dest in (over, bare):
            dest.paste(front, box, mask)
    coverage.paste(255, box, mask)


def render_static_object_layers(background, map_file, tfs, *, palette_index=0, frame_mode="first_drawable"):
    """Build read-only editor previews. Leave compilation and single sprites unchanged."""
    size = background.width, background.height
    if (map_file.objects is None or min(size) <= 0 or size[0] * size[1] > 4_194_304
            or len(background.pixels) != size[0] * size[1] * 3):
        return original.render_static_object_layers(
            background, map_file, tfs, palette_index=palette_index, frame_mode=frame_mode)
    vram = original._load_map_texture_memory(map_file, tfs, palette_index)
    over = Image.frombytes("RGB", size, background.pixels)
    bare = Image.new("RGB", size)
    coverage = Image.new("L", size)
    palettes = {}
    drawn = skipped = hidden = 0
    for instance in map_file.objects.instances:
        if instance.flag == 1:
            hidden += 1
            continue
        if instance.flag & 128:
            skipped += 1
            continue
        index = original._choose_object_id(instance, frame_mode)
        if index is None:
            skipped += 1
            continue
        if not 0 <= index < len(map_file.objects.objects):
            raise ValueError(f"map object instance references invalid object {index}")
        _draw(vram, map_file.objects.objects[index], instance, palettes, over, bare, coverage)
        drawn += 1
    # Transparent pixels in both layers must have zero RGB bytes as well.
    over.paste((0, 0, 0), (0, 0, *size), ImageChops.invert(coverage))
    over.putalpha(coverage)
    bare.putalpha(coverage)
    return ObjectReferenceLayers(RGBAImage(*size, over.tobytes()), RGBAImage(*size, bare.tobytes()),
                                 OverlayRenderStats(drawn, skipped, hidden))
