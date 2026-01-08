# Import of an Alto-XML document into LCP

This repository contains scripts to process and import into LCP the two Alto-XML files:

 - https://www.e-rara.ch/zut/content/titleinfo/12550756
 - https://www.e-rara.ch/zut/content/titleinfo/10709676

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