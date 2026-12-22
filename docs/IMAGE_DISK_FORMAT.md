# Mini Micro Image Disk Format

An image disk is an ordinary PNG picture that carries a Mini Micro disk (a
zip file, also called a `.minidisk`) hidden in the low bits of its pixels.
The picture still looks nearly the same, since only the 2 least significant 
bits of each color channel are changed.

## Payload

The bytes hidden in the image are:

| Offset | Size | Contents                                       |
|-------:|-----:|------------------------------------------------|
| 0      | 8    | ASCII `MiniDisk` (the magic header)             |
| 8      | 4    | Length *N* of the disk data, unsigned big-endian |
| 12     | *N*  | The disk data (zip file contents)               |

Anything after byte 12 + *N* is ignored. The length field limits the disk data 
to 2^32 - 1 bytes.  In practice, the disk size is limited by the size of the 
image (see **Capacity** below).

## Bit packing

- The image is in RGBA mode, 8 bits per channel.
- Each pixel holds exactly **one byte** of the payload.
- Pixels are read in row-major order: left to right, then top to bottom,
  starting at the top-left corner.
- The byte is split into four 2-bit pieces, and each piece goes into the 2
  low bits of one channel, in **A, R, G, B** order from most to least
  significant:

  ```
  byte bits:  7 6 | 5 4 | 3 2 | 1 0
  channel:     A  |  R  |  G  |  B     (low 2 bits of each)
  ```

  To decode one byte:
  `byte = (A & 3) << 6 | (R & 3) << 4 | (G & 3) << 2 | (B & 3)`

- Pixels after the end of the payload are left as they were.

## Capacity

An image of *W* x *H* pixels holds up to *W* x *H* - 12 bytes of disk data.
For example, a 256 x 256 image (a commonly used size) can hold a disk of up 
to 65,524 bytes.

## Notes

- The image must be saved as a lossless PNG, and the alpha channel
  must be kept. Any re-encoding, resizing, or color conversion destroys the
  hidden data.
- Because the low 2 bits of alpha are changed, fully opaque pixels (alpha 255)
  can become slightly transparent (alpha as low as 252).
