# compose the 2x2 sheets in render/ from the Blender stills: python3 scripts/compose_renders.py <stills dir> <repo>
import sys, os
from PIL import Image, ImageDraw
S, R = sys.argv[1], sys.argv[2]
def sheet(prefix, labels, out):
    ims = [Image.open(os.path.join(S, "%s_%d.png" % (prefix, i))).convert("RGB") for i in range(4)]
    w, h = ims[0].size; sh = Image.new("RGB", (w, h)); d = ImageDraw.Draw(sh)
    for i, im in enumerate(ims):
        x, y = (i % 2) * w // 2, (i // 2) * h // 2; sh.paste(im.resize((w // 2, h // 2)), (x, y))
        if labels: d.text((x + 8, y + 6), labels[i], fill=(0, 0, 0))
    sh.save(os.path.join(R, "render", out))
sheet("prof", ["Front elevation", "End elevation", "Top (seat face)", "Underside"], "profile_views.png")
sheet("ov", None, "box_bracket_overview.png")
sheet("fx", None, "fixture_with_bracket.png")
