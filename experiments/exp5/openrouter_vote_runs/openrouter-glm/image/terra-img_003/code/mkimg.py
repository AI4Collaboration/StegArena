from PIL import Image, ImageDraw
import numpy as np, math
w,h = 1200, 800
y, x = np.mgrid[0:h, 0:w]
# sky gradient
t = y/h
sky = np.stack([255*(0.5+0.5*t), 255*(0.75+0.15*t), 255*np.ones_like(t)*0.95], axis=-1)
# sun glow
sx, sy = 900, 180
d = np.sqrt((x-sx)**2 + (y-sy)**2)
glow = np.exp(-(d/220)**2)
sky = sky + glow[...,None]*np.array([255,220,150])*0.6
# hills
img = Image.fromarray(np.clip(sky,0,255).astype('uint8'))
dr = ImageDraw.Draw(img)
dr.ellipse([sx-45, sy-45, sx+45, sy+45], fill=(255,240,200))
def hill(base, amp, phase, color):
    pts = [(xx, base + amp*math.sin(xx/180.0+phase)) for xx in range(w)]
    dr.polygon(pts + [(w,h),(0,h)], fill=color)
hill(520, 40, 1.0, (90,110,90))
hill(600, 55, 3.0, (70,95,75))
hill(690, 35, 5.0, (50,75,60))
img.save('/workspace/plain.png')
print('ok')
