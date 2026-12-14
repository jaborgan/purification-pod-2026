#!/usr/bin/env python3
"""Crude wireframe rasterizer for layout QA of the generated SVG.
Not a browser: ignores animation timing except scene grouping (renders all),
flattens paths (M/L/H/V/C/Q/T/A), translates groups, draws fills light."""
import re, math
import xml.etree.ElementTree as ET
from PIL import Image, ImageDraw

SVG = "purification_pod_day.svg"
NS = "{http://www.w3.org/2000/svg}"

def parse_transform(tr):
    tx = ty = 0.0
    if not tr:
        return tx, ty
    for m in re.finditer(r'(translate|matrix)\(([^)]*)\)', tr):
        args = [float(v) for v in re.split(r'[ ,]+', m.group(2).strip()) if v]
        if m.group(1) == 'translate':
            tx += args[0]; ty += args[1] if len(args) > 1 else 0
        else:
            tx += args[4]; ty += args[5]
    return tx, ty

def sample_path(d, ox=0.0, oy=0.0):
    toks = re.findall(r'([MLHVQCTSAZmlhvcqtsaz])([^MLHVQCTSAZmlhvcqtsaz]*)', d)
    pts, cur = [], (0.0, 0.0)
    start = (0.0, 0.0)
    cx = cy = None
    for cmd, args_s in toks:
        args = [float(v) for v in re.findall(r'-?\d*\.?\d+(?:e-?\d+)?', args_s)]
        C = cmd.upper()
        rel = cmd.islower()
        if C == 'M':
            for i in range(0, len(args), 2):
                x, y = args[i], args[i+1]
                if rel: x += cur[0]; y += cur[1]
                if i == 0:
                    cur = (x, y); start = (x, y)
                pts.append((x, y))
                cur = (x, y)
        elif C in 'L':
            for i in range(0, len(args), 2):
                x, y = args[i], args[i+1]
                if rel: x += cur[0]; y += cur[1]
                pts.append((x, y)); cur = (x, y)
        elif C == 'H':
            for a in args:
                x = a + cur[0] if rel else a
                pts.append((x, cur[1])); cur = (x, cur[1])
        elif C == 'V':
            for a in args:
                y = a + cur[1] if rel else a
                pts.append((cur[0], y)); cur = (cur[0], y)
        elif C == 'Z':
            if pts: pts.append(start)
            cur = start
        elif C in ('Q', 'T'):
            n = max(2, len(args) // 4)
            if C == 'Q':
                for i in range(0, len(args), 4):
                    x1, y1, x2, y2 = args[i:i+4]
                    if rel:
                        x1 += cur[0]; y1 += cur[1]; x2 += cur[0]; y2 += cur[1]
                    for k in range(1, n + 1):
                        t = k / n
                        bx = (1-t)**2*cur[0] + 2*(1-t)*t*x1 + t**2*x2
                        by = (1-t)**2*cur[1] + 2*(1-t)*t*y1 + t**2*y2
                        pts.append((bx, by))
                    cx, cy = x1, y1
                    cur = (x2, y2)
            else:
                for i in range(0, len(args), 2):
                    x2, y2 = args[i], args[i+1]
                    if rel: x2 += cur[0]; y2 += cur[1]
                    x1, y1 = 2*cur[0]-cx, 2*cur[1]-cy
                    for k in range(1, 9):
                        t = k / 8
                        bx = (1-t)**2*cur[0] + 2*(1-t)*t*x1 + t**2*x2
                        by = (1-t)**2*cur[1] + 2*(1-t)*t*y1 + t**2*y2
                        pts.append((bx, by))
                    cx, cy = x1, y1
                    cur = (x2, y2)
        elif C in ('C',):
            for i in range(0, len(args), 6):
                x1, y1, x2, y2, x3, y3 = args[i:i+6]
                if rel:
                    x1 += cur[0]; y1 += cur[1]; x2 += cur[0]; y2 += cur[1]; x3 += cur[0]; y3 += cur[1]
                for k in range(1, 13):
                    t = k / 12
                    bx = (1-t)**3*cur[0] + 3*(1-t)**2*t*x1 + 3*(1-t)*t**2*x2 + t**3*x3
                    by = (1-t)**3*cur[1] + 3*(1-t)**2*t*y1 + 3*(1-t)*t**2*y2 + t**3*y3
                    pts.append((bx, by))
                cx, cy = x2, y2
                cur = (x3, y3)
        elif C == 'A':
            for i in range(0, len(args), 7):
                rx, ry, rot, laf, sf, x2, y2 = args[i:i+7]
                if rel: x2 += cur[0]; y2 += cur[1]
                x1, y1 = cur
                # endpoint -> center parametrization
                dx, dy = (x1-x2)/2, (y1-y2)/2
                phi = math.radians(rot)
                x1p = math.cos(phi)*dx + math.sin(phi)*dy
                y1p = -math.sin(phi)*dx + math.cos(phi)*dy
                denom = rx*rx*ry*ry - rx*rx*y1p*y1p - ry*ry*x1p*x1p
                if denom == 0: denom = 1e-6
                co = math.sqrt(max(0.0, (rx*rx*ry*ry)/(denom))) if denom > 0 else -math.sqrt(max(0.0, -(rx*rx*ry*ry)/denom))
                if laf == sf: co = -co
                cxp, cyp = co*rx*y1p/ry, -co*ry*x1p/rx
                ccx = math.cos(phi)*cxp - math.sin(phi)*cyp + (x1+x2)/2
                ccy = math.sin(phi)*cxp + math.cos(phi)*cyp + (y1+y2)/2
                th1 = math.atan2((y1p-cyp)/ry, (x1p-cxp)/rx)
                th2 = math.atan2((-y1p-cyp)/ry, (-x1p-cxp)/rx)
                dth = th2 - th1
                if sf == 0 and dth > 0: dth -= 2*math.pi
                if sf == 1 and dth < 0: dth += 2*math.pi
                for k in range(1, 25):
                    t = th1 + dth*k/24
                    px = ccx + rx*math.cos(t)*math.cos(phi) - ry*math.sin(t)*math.sin(phi)
                    py = ccy + rx*math.cos(t)*math.sin(phi) + ry*math.sin(t)*math.cos(phi)
                    pts.append((px, py))
                cur = (x2, y2)
    return [(x + ox, y + oy) for x, y in pts]

def get(e, a, default=None):
    return e.get(a, default)

def render_group(g, draw, ox, oy):
    for el in g:
        tag = el.tag.replace(NS, '')
        trx, try_ = parse_transform(get(el, 'transform'))
        ox2, oy2 = ox + trx, oy + try_
        if tag in ('g',):
            render_group(el, draw, ox2, oy2)
            continue
        style = get(el, 'style', '') or ''
        fill = get(el, 'fill', 'none')
        stroke = get(el, 'stroke', 'none')
        sw = float(get(el, 'stroke-width', '1') or 1)
        if 'display:none' in style:
            continue
        def col(c):
            if c in ('none', None): return None
            m = re.match(r'#(\w\w)(\w\w)(\w\w)', c)
            if m: return tuple(int(m.group(i), 16) for i in (1, 2, 3))
            return (20, 20, 20)
        fc = col(fill)
        sc = col(stroke)
        if 'url(#' in str(fill): fc = (225, 225, 225)
        if fill == '#141414' and 'fill-opacity:0.06' in style: fc = (235, 235, 235)
        if tag == 'path':
            pts = sample_path(get(el, 'd', ''), ox2, oy2)
            if len(pts) > 1:
                if fc: draw.polygon(pts, fill=fc)
                if sc: draw.line(pts, fill=sc, width=max(1, int(sw)), joint='curve')
        elif tag == 'line':
            x1, y1, x2, y2 = (float(get(el, a)) for a in ('x1', 'y1', 'x2', 'y2'))
            if sc: draw.line([x1+ox2, y1+oy2, x2+ox2, y2+oy2], fill=sc, width=max(1, int(sw)))
        elif tag == 'rect':
            x, y = float(get(el, 'x')), float(get(el, 'y'))
            w, h = float(get(el, 'width')), float(get(el, 'height'))
            if fc: draw.rectangle([x+ox2, y+oy2, x+w+ox2, y+h+oy2], fill=fc)
            if sc: draw.rectangle([x+ox2, y+oy2, x+w+ox2, y+h+oy2], outline=sc, width=max(1, int(sw)))
        elif tag in ('circle', 'ellipse'):
            cx, cy = float(get(el, 'cx')), float(get(el, 'cy'))
            rx = float(get(el, 'r')) if tag == 'circle' else float(get(el, 'rx'))
            ry = rx if tag == 'circle' else float(get(el, 'ry'))
            box = [cx-rx+ox2, cy-ry+oy2, cx+rx+ox2, cy+ry+oy2]
            if fc: draw.ellipse(box, fill=fc)
            if sc: draw.ellipse(box, outline=sc, width=max(1, int(sw)))
        elif tag == 'text':
            x, y = float(get(el, 'x')), float(get(el, 'y'))
            txt = ''.join(el.itertext())
            size = int(float(get(el, 'font-size', '16')))
            anchor = get(el, 'text-anchor', 'start')
            fcol = col(get(el, 'fill', '#141414')) or (20, 20, 20)
            try:
                from PIL import ImageFont
                font = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf", size)
            except Exception:
                font = None
            if anchor == 'middle': ax = 'm'
            elif anchor == 'end': ax = 'r'
            else: ax = 'l'
            draw.text((x+ox2, y+oy2 - size), txt, fill=fcol, font=font, anchor=f'{ax}s')

tree = ET.parse(SVG)
root = tree.getroot()
W = int(float(root.get('width'))); H = int(float(root.get('height')))

# top-level timed groups = scenes (in order) then subtitle group
kids = list(root)
texts = [c for c in kids if c.tag == f'{NS}text' and c.get('font-size') == '25']
bar = [c for c in kids if c.tag in (f'{NS}rect', f'{NS}line') and c.get('x') is not None and float(c.get('y', 0)) > 600][:2]
import os
os.makedirs('qa', exist_ok=True)
names = ['s1_dawn', 's2_homecoming', 's3_compost', 's4_settle', 's5_night',
         's6_morning', 's7_chores', 's8_tea']
scenes = [c for c in kids if c.tag == f'{NS}g']
assert len(scenes) == 8, len(scenes)
for i, (name, g) in enumerate(zip(names, scenes)):
    img = Image.new('RGB', (W, H), 'white')
    d = ImageDraw.Draw(img)
    render_group(bar, d, 0, 0)
    render_group(g, d, 0, 0)
    if i < len(texts):
        d.text((30, 690), f"[{name}] {''.join(texts[i].itertext())[:100]}", fill=(150, 30, 30))
    img.save(f'qa/{name}.png')
    print('saved', name)
