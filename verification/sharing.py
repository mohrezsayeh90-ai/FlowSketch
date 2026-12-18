import argparse
import hashlib
from pathlib import Path
from urllib.parse import urlparse
from urllib.request import urlopen

import cairosvg
from PIL import Image, ImageDraw, ImageFont
import qrcode
from qrcode.image.svg import SvgPathFillImage
import zxingcpp

parser = argparse.ArgumentParser(description='Create FlowSketch sharing files from a verified GitHub Pages deployment.')
parser.add_argument('url')
parser.add_argument('directory',type=Path)
parser.add_argument('--sha256',required=True)
args = parser.parse_args()
parsed = urlparse(args.url)
if (parsed.scheme, parsed.hostname, parsed.path, parsed.query, parsed.fragment) != (
    'https','mohrezsayeh90-ai.github.io','/FlowSketch/','',''
):
    parser.error('Use the canonical HTTPS FlowSketch project URL.')

with urlopen(args.url, timeout=30) as response:
    if response.status != 200 or response.geturl() != args.url:
        raise RuntimeError(f'Unexpected HTTP result {response.status} for the canonical URL.')
    if hashlib.sha256(response.read()).hexdigest() != args.sha256:
        raise RuntimeError('The public HTML differs from the verified release.')

args.directory.mkdir(parents=True, exist_ok=True)
qr = qrcode.QRCode(error_correction=qrcode.constants.ERROR_CORRECT_M, border=4, box_size=32)
qr.add_data(args.url)
qr.make(fit=True)
png = args.directory / 'FlowSketch-QR.png'
svg = args.directory / 'FlowSketch-QR.svg'
card = args.directory / 'FlowSketch-Sharing-Card.png'
qr.make_image(fill_color='black',back_color='white').convert('RGB').save(png,dpi=(300,300))
qr.make_image(image_factory=SvgPathFillImage).save(svg)

card_image = Image.new('RGB',(1800,1020),'#f5f7f6')
draw = ImageDraw.Draw(card_image)
font_dir = Path('/usr/share/fonts/truetype/dejavu')
regular_path = font_dir / 'DejaVuSans.ttf'
bold_path = font_dir / 'DejaVuSans-Bold.ttf'
serif_path = font_dir / 'DejaVuSerif-Bold.ttf'

def font(path, size):
    return ImageFont.truetype(str(path), size)

draw.rectangle((0,0,1800,22),fill='#244f49')
draw.line((95,192,1030,192),fill='#a5b8b2',width=3)
draw.text((95,264),'FlowSketch',font=font(serif_path,124),fill='#17332e')
draw.text((96,424),'Master’s thesis research software',font=font(regular_path,43),fill='#32443e')
draw.text((96,575),'Mohammad Reza Sayah',font=font(bold_path,49),fill='#17332e')
draw.text((96,652),'Sharif University of Technology',font=font(regular_path,39),fill='#32443e')
draw.text((96,812),args.url,font=font(regular_path,34),fill='#244f49')
draw.rounded_rectangle((1095,196,1711,814),radius=29,fill='white',outline='#d1dad5',width=3)
module_count = qr.modules_count + 2 * qr.border
code_size = module_count * (520 // module_count)
small_code = Image.open(png).resize((code_size,code_size),Image.Resampling.NEAREST)
card_image.paste(small_code,(1403-code_size//2,505-code_size//2))
card_image.save(card,dpi=(300,300))

svg_preview = Image.open(
    __import__('io').BytesIO(cairosvg.svg2png(url=str(svg),output_width=1024,output_height=1024))
).convert('RGB')
for name, image in [(png.name,Image.open(png)),(svg.name,svg_preview),(card.name,Image.open(card))]:
    result = zxingcpp.read_barcode(image)
    if result is None or result.text != args.url:
        raise RuntimeError(f'{name} does not decode to the canonical FlowSketch URL.')
    print(name, image.size, result.text)
