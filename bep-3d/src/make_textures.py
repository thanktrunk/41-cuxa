"""Sinh texture: gỗ sồi (chỉnh tông từ Poly Haven CC0), đá trắng vân mây, gạch sàn 800x800."""
import numpy as np, sys, os
from PIL import Image, ImageEnhance
src, out = sys.argv[1], sys.argv[2]

def fbm(n, beta, seed, lo=1, stretch=(1, 1)):
    """Nhiễu 1/f^beta lặp liền mạch (FFT)."""
    r = np.random.default_rng(seed); fy = np.fft.fftfreq(n)[:, None]*n*stretch[1]; fx = np.fft.rfftfreq(n)[None]*n*stretch[0]
    f = np.hypot(fx, fy); f[0, 0] = 1; amp = f**(-beta/2); amp[f < lo] = 0; amp[0, 0] = 0
    a = np.fft.irfft2(amp*np.exp(2j*np.pi*r.random(amp.shape)), s=(n, n)); return (a-a.mean())/a.std()

def warp(a, dx, dy):
    n = a.shape[0]; y, x = np.mgrid[:n, :n]; X = x+dx; Y = y+dy
    x0 = np.floor(X).astype(int); y0 = np.floor(Y).astype(int); fx = X-x0; fy = Y-y0
    g = lambda yy, xx: a[yy % n, xx % n]
    return g(y0, x0)*(1-fx)*(1-fy)+g(y0, x0+1)*fx*(1-fy)+g(y0+1, x0)*(1-fx)*fy+g(y0+1, x0+1)*fx*fy

# --- gỗ: giảm bão hoà nhẹ cho trung tính
im = Image.open(f'{src}/silver_oak_veneer_01_Diffuse.jpg').convert('RGB')
im = ImageEnhance.Color(im).enhance(.86); a = np.asarray(im).astype(float)/255
a = np.clip((a-a.mean((0, 1)))*1.12 + a.mean((0, 1))*np.array([.905, .925, .925]), 0, 1)
Image.fromarray((a*255).astype('uint8')).save(f'{out}/oak_diff.jpg', quality=92)
for k, o in (('Rough', 'oak_rough'), ('nor_gl', 'oak_nor')): Image.open(f'{src}/silver_oak_veneer_01_{k}.jpg').convert('RGB').save(f'{out}/{o}.jpg', quality=90)

# --- đá trắng vân mây: nền trắng ấm, mảng mây xám nhạt, gân mảnh
n = 2048
cloud = warp(fbm(n, 3.2, 1), 90*fbm(n, 3.6, 2), 90*fbm(n, 3.6, 3))
v1 = warp(fbm(n, 3.4, 4, 1, (1, .55)), 70*fbm(n, 3.0, 5), 70*fbm(n, 3.0, 6))
v2 = warp(fbm(n, 3.0, 7, 2), 40*fbm(n, 2.8, 8), 40*fbm(n, 2.8, 9))
vein = np.exp(-(v1/.055)**2)*np.clip(.55+.5*fbm(n, 3, 10), 0, 1) + .35*np.exp(-(v2/.035)**2)*np.clip(.3+.6*fbm(n, 3, 11), 0, 1)
soft = np.exp(-(v1/.38)**2)
t = np.clip(.16*np.clip(cloud*.5+.35, 0, 1) + .20*soft*np.clip(.6+.4*cloud, 0, 1) + .34*vein, 0, .62)
base = np.array([.957, .950, .938]); dark = np.array([.470, .468, .470])
img = base + (dark-base)*t[..., None] + .004*fbm(n, 1.2, 12)[..., None]
Image.fromarray((np.clip(img, 0, 1)*255).astype('uint8')).save(f'{out}/marble.jpg', quality=93)

# --- sàn: texture 1.6 x 1.6 m = 2x2 viên 800, ron 2 mm
n = 2048; mm = 1600/n; y, x = np.mgrid[:n, :n]*mm
c = .5*fbm(n, 2.8, 21) + .3*warp(fbm(n, 2.4, 22), 40*fbm(n, 3, 23), 40*fbm(n, 3, 24))
base = np.array([.862, .838, .800]); img = np.repeat(base[None, None], n, 0).repeat(n, 1) + .012*c[..., None]
for i, (tx, ty) in enumerate(((0, 0), (1, 0), (0, 1), (1, 1))):
    m = ((x//800) == tx) & ((y//800) == ty); img[m] += (-.006, .005, .003, -.004)[i]
d = np.minimum(np.minimum(x % 800, 800-x % 800), np.minimum(y % 800, 800-y % 800))
g = np.clip(1-(d-.7)/.8, 0, 1)[..., None]; img = img*(1-g) + np.array([.70, .675, .64])*g
Image.fromarray((np.clip(img, 0, 1)*255).astype('uint8')).save(f'{out}/floor.jpg', quality=93)
