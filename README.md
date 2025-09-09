# Import of an Alto-XML document into LCP

This repository contains scripts to process the Alto-XML file at https://www.e-rara.ch/zut/content/titleinfo/12550756 and import it as a one-document corpus into LCP.

## Alto-XML to prepared files

```python
from alto import Convert
Convert("./input/").convert()
```

Note that this deletes the full output folder, **including the media subfolder**.

## Extract and resize images

```python
from pdf import Extract
Extract("./input/").extract()
```

The images are placed in the media subfolder of the output folder.

## Check corpus validity

```
lcpcli -c ./output/ --check-only
```