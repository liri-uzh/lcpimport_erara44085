import json
import math
import os
import shutil
import xml.etree.ElementTree as ET

from lxml import etree
from lcpcli.builder import Corpus


class Convert:
    def __init__(self, input: str):
        self.input = input
        self.c = Corpus(
            "Two historical scientific books from the ETH library",
            document="Book",
            description="Retrieved from https://www.e-rara.ch/nav/classification/2089482",
            url="https://www.e-rara.ch/nav/classification/2089482",
        )
        self.x = 0
        self.y = 0
        self.page_w = 0
        self.page_h = 0
        self.n_page = 0
        self.per_line = 0

    def get_xy(self, node):
        x, y, w, h = (int(node.get(a, 0)) for a in ("HPOS", "VPOS", "WIDTH", "HEIGHT"))
        x, y = (max(0, n) for n in (x + self.x, y + self.y))
        w, h = x + max(1, w), y + max(h, 1)
        return (x, y, w, h)

    def handle_empty_segment(self):
        if not self.segment._contains:
            self.segment.add(
                self.c.Token(" ").set_xy(self.x, self.y, self.x + 1, self.y + 1)
            )

    def process_line(self, line):
        tokens = []
        for s in line.findall(".//{*}String"):
            form = s.get("CONTENT")
            if not form:
                continue
            t = self.segment.Token(form).set_xy(*self.get_xy(s))
            tokens.append(t)
            if form in (".", "!", "?", "..."):
                self.handle_empty_segment()
                self.segment.make()
                self.segment = self.book.Segment()
        return self.c.Line(*tokens).set_xy(*self.get_xy(line))

    def process_page(self, page):
        lines = page.findall(".//{*}TextLine")
        if not page.get("ID"):
            print(f"Page has not ID, skipping it")
            return
        page_file = page.get("ID") + ".png"
        p = self.c.Page(
            *[self.process_line(line) for line in lines], page=page_file
        ).set_xy(*self.get_xy(page))
        p._attributes["page"]._type = "image"  # hack
        self.n_page += 1
        if self.n_page % self.per_line == 0:
            self.x += -1 * (self.per_line - 1) * self.page_w
            self.y += self.page_h
        else:
            self.x += self.page_w
        p.make()

    def process_book(self, filename: str):

        filepath = os.path.join(self.input, filename)
        print(f"Processing {filepath}")

        with open(filepath, "r") as input:

            parser = etree.XMLParser(recover=True, encoding="utf-8")
            tree = ET.parse(input, parser=parser)  # type: ignore
            # namespace = "{http://www.w3.org/XML/1998/namespace}"

            pages = tree.findall(".//{*}Page")
            n_pages = len(pages)
            self.per_line = int(n_pages**0.5)

            pwhs = [(int(p.get("WIDTH", 0)), int(p.get("HEIGHT", 0))) for p in pages]
            self.page_w = max(w for w, _ in pwhs) + 1
            self.page_h = max(h for _, h in pwhs) + 1

            x = self.x
            y = self.y
            w = self.per_line * self.page_w
            h = math.ceil(n_pages / self.per_line) * self.page_h

            title = filename[:-4]
            self.book = self.c.Book(name=title).set_xy(x, y, x + w, y + h)
            self.segment = self.book.Segment()
            self.n_page = 0
            for page in pages:
                self.process_page(page)
            self.handle_empty_segment()
            self.book.make()

            self.x = x + w + 1
            self.y = 0

        print(f"Done processing {filepath}")

    def convert(self, output: str = "./output/"):

        if os.path.exists(output):
            shutil.rmtree(output)
        os.makedirs(output)

        print(f"Converting files in {self.input} and placing the output in {output}")
        for f in os.listdir(self.input):
            if not f.endswith(".xml"):
                continue
            self.process_book(f)

        self.c.make(output)

        # Update some fields in the config
        config_path = os.path.join(output, "config.json")
        config = json.loads(open(config_path, "r").read())
        with open(config_path, "w") as config_output:
            config_output.write(json.dumps(config, indent=4))
        print(f"Conversion complete")
