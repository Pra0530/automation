import pytesseract
from PIL import Image

text = pytesseract.image_to_string(Image.open("/Users/praphulragampeta/.gemini/antigravity/brain/f990f4b3-1972-4fd2-bb7e-ea4d2be16168/debug_find-all-duplicates-in-an-array_before_submit.png"))
print("BEFORE SUBMIT TEXT:")
print(text[:500])

text2 = pytesseract.image_to_string(Image.open("/Users/praphulragampeta/.gemini/antigravity/brain/f990f4b3-1972-4fd2-bb7e-ea4d2be16168/debug_find-all-duplicates-in-an-array_after_click.png"))
print("\nAFTER CLICK TEXT:")
print(text2[:500])
