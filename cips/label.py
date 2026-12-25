from PIL import Image, ImageDraw, ImageFont, ImageFilter
import math, random
def make(path):
    W, H = 1500, 2100; S = 1
    im = Image.new('RGB', (W, H), (214, 28, 32)); d = ImageDraw.Draw(im)
    cx, cy = W / 2, 820
    for i in range(36):
        a = i * math.pi / 18
        d.polygon([(cx, cy), (cx + 2600 * math.cos(a), cy + 2600 * math.sin(a)), (cx + 2600 * math.cos(a + .087), cy + 2600 * math.sin(a + .087))], fill=(232, 52, 36))
    d.rectangle([0, 0, W, 150], fill=(250, 190, 20)); d.rectangle([0, H - 150, W, H], fill=(250, 190, 20))
    d.ellipse([130, 330, W - 130, 1130], fill=(255, 205, 40)); d.ellipse([165, 362, W - 165, 1098], fill=(255, 248, 225))
    F = lambda s, b='Black': ImageFont.truetype(f'/usr/share/fonts/opentype/inter/InterDisplay-{b}.otf', s)
    def t(y, s, f, c, st=0, sc=None): d.text((cx, y), s, font=f, fill=c, anchor='mm', stroke_width=st, stroke_fill=sc)
    t(690, 'ÇITIR', F(400), (206, 22, 28), 0); t(960, 'PATATES CİPSİ', F(104), (40, 40, 45))
    rnd = random.Random(4)
    for x, y, r, a in [(420, 1480, 235, 10), (760, 1400, 260, -20), (1085, 1500, 240, 25), (600, 1690, 225, 40), (930, 1710, 235, -10)]:
        c = Image.new('RGBA', (r * 3, r * 3)); cd = ImageDraw.Draw(c); b = [r * .5, r * .65, r * 2.5, r * 2.35]
        cd.ellipse(b, fill=(196, 110, 20)); cd.ellipse([b[0] + 14, b[1] + 12, b[2] - 14, b[3] - 12], fill=(250, 190, 62))
        for _ in range(26):
            q, k, z = rnd.uniform(0, 6.28), rnd.uniform(0, .78) * r, rnd.uniform(6, 24)
            X, Y = r * 1.5 + k * math.cos(q), r * 1.5 + k * .8 * math.sin(q); cd.ellipse([X - z, Y - z, X + z, Y + z], fill=rnd.choice([(255, 214, 110), (228, 150, 38)]))
        c = c.rotate(a, resample=Image.BICUBIC); im.paste(c, (int(x - r * 1.5), int(y - r * 1.5)), c)
    d = ImageDraw.Draw(im); t(1240, 'KLASİK • TUZLU', F(82, 'Bold'), (255, 240, 200))
    im.save(path)
if __name__ == '__main__':
    import os; os.makedirs('build', exist_ok=True); make('build/label.png')
