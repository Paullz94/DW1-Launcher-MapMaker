"""Contrast of opaque sRGB text and its immediate background."""
def luminance(rgb):
    def linear(channel):
        c = channel / 255
        return c / 12.92 if c <= .04045 else ((c + .055) / 1.055) ** 2.4
    return sum(weight * linear(value) for weight, value in zip((.2126, .7152, .0722), rgb))


def ratio(ink, surface):
    dark, light = sorted((luminance(ink), luminance(surface)))
    return (light + .05) / (dark + .05)
