# mm-disk-tools

Information and tools for working with [Mini Micro](https://miniscript.org/MiniMicro)
disks.

Mini Micro can mount three kinds of disks:

- **Real directories** on the host computer
- **Zip files**, with a `.zip` or `.minidisk` extension
- **Image disks**: PNG pictures with a zip file hidden in their pixels

This repo explains how image disks work, and provides tools for making and
extracting them.

## Contents

- `docs/IMAGE_DISK_FORMAT.md`: how the zip data is stored in the image
- `python/`: Python scripts to create and extract image disks
- `examples/`: a sample image disk
- `BlankDisk.png`, `BlankDiskWithLabel.png`: blank (empty) image disks

## Using the scripts

The scripts need Python 3 and [Pillow](https://pypi.org/project/pillow/):

```
pip install pillow
```

### Make an image disk

Start by preparing the image as you want the final product to look.
You can begin with `BlankDisk.png` or `BlankDiskWithLabel.png`, and 
add your own label text/imagery with your favorite paint or drawing 
program.  Save the result as a transparent PNG.

Then, use the python script to combine this picture with your `.minidisk`
or `.zip` file like so:

```
python python/disk_to_image.py mydisk.zip picture.png
```

This embeds the data of `mydisk.zip` in `picture.png` and writes
the result to `mydisk.png`. The original picture is not changed. A picture
`W` pixels wide and `H` pixels high can hold a zip file of up to
`W * H - 12` bytes.

### Extract a disk from an image

```
python python/image_to_disk.py mydisk.png
```

This writes the hidden zip data to `mydisk.minidisk`. (Rename it to
`mydisk.zip` to open it with ordinary zip tools.)

## License

Public domain; see [LICENSE](LICENSE).
