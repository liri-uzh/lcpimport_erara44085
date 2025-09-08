import os
import shutil
import xml.etree.ElementTree as ET

from lxml import etree
from pypdf import PdfReader


class Extract:
    def __init__(self, input: str, offset: int = 1):
        self.input = input
        self.offset = offset

    def extract_images(self, filename: str, output: str = "./output/media"):

        xmlpath = os.path.join(self.input, filename)
        pdfpath = xmlpath.replace(".xml", ".pdf")
        print(f"Processing {pdfpath}")

        pdf = PdfReader(pdfpath)
        with open(xmlpath, "r") as input:

            parser = etree.XMLParser(recover=True, encoding="utf-8")
            tree = ET.parse(input, parser=parser)  # type: ignore

            pages = tree.findall(".//{*}Page")

            for n, page in enumerate(pages):
                pid = page.get("ID")
                pn = self.offset + int(page.get("PHYSICAL_IMG_NR", n))
                if pn >= len(pdf.pages):
                    continue
                pdf_page = pdf.pages[pn]
                img = next((x for x in pdf_page.images), None)
                if not img:
                    continue
                with open(os.path.join(output, f"{pid}.png"), "wb") as fp:
                    fp.write(img.data)

                # TODO: resize image to make it match the size from the XML

        print(f"Done processing {xmlpath}")

    def extract(self, output: str = "./output/"):

        media_output = os.path.join(output, "media")
        if os.path.exists(media_output):
            shutil.rmtree(media_output)
        os.makedirs(media_output)

        print(f"Extracting images...")
        for f in os.listdir(self.input):
            if not f.endswith(".xml"):
                continue
            self.extract_images(f, media_output)

        print(f"Extraction complete")
