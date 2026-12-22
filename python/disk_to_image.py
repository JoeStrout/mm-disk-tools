import sys
from PIL import Image

def embed_data_into_png(binary_path, png_path):
    # Ensure the binary file has the correct extension.
    if not (binary_path.endswith('.minidisk') or binary_path.endswith('.zip')):
        print("Error: Binary file must have a .minidisk or .zip extension.")
        sys.exit(1)

    # Read the binary file.
    with open(binary_path, "rb") as f:
        binary_data = f.read()
    
    # Check if file is too large (limit: 2^32 - 1 bytes)
    if len(binary_data) >= 2**32:
        print("Error: Binary file exceeds maximum allowed size (2^32 - 1 bytes).")
        sys.exit(1)
    
    # Prepend the header "MiniDisk" (8 ASCII bytes) and the 4-byte file length (big-endian).
    header = b"MiniDisk"
    file_length_bytes = len(binary_data).to_bytes(4, byteorder="big")
    data_to_embed = header + file_length_bytes + binary_data

    # Open the PNG file and ensure it is in RGBA mode.
    img = Image.open(png_path)
    if img.mode != "RGBA":
        img = img.convert("RGBA")
    width, height = img.size
    total_pixels = width * height

    # Check if there is enough capacity (one byte per pixel).
    if len(data_to_embed) > total_pixels:
        print("Error: The binary data is too large to embed in the PNG file.")
        sys.exit(1)

    pixels = img.load()

    # Embed each byte into one pixel in row-major order.
    # Each byte is split into 4 parts (2 bits each) and mapped to channels as:
    # A channel (2 most significant bits), then R, then G, then B.
    # Note: Pillow’s RGBA order is (R, G, B, A), so we map accordingly.
    data_index = 0
    for y in range(height):
        for x in range(width):
            if data_index >= len(data_to_embed):
                break
            byte = data_to_embed[data_index]
            # Extract 2-bit segments.
            a_bits = (byte >> 6) & 0x03  # Most significant 2 bits.
            r_bits = (byte >> 4) & 0x03
            g_bits = (byte >> 2) & 0x03
            b_bits = byte & 0x03

            # Get the original pixel (R, G, B, A).
            r, g, b, a = pixels[x, y]
            # Replace the 2 least significant bits of each channel.
            new_r = (r & 0xFC) | r_bits
            new_g = (g & 0xFC) | g_bits
            new_b = (b & 0xFC) | b_bits
            new_a = (a & 0xFC) | a_bits

            pixels[x, y] = (new_r, new_g, new_b, new_a)
            data_index += 1
        if data_index >= len(data_to_embed):
            break

    # Construct the output filename by replacing '.zip' or '.minidisk' with '.png'
    if binary_path.lower().endswith(".zip"):
        output_path = binary_path[:-4] + ".png"
    elif binary_path.lower().endswith(".minidisk"):
    	output_path = binary_path[:-9] + ".png"
    else:
        output_path = binary_path + ".png"

    # Save the new PNG file.
    img.save(output_path)
    print(f"Data successfully embedded into {output_path}")

if __name__ == "__main__":
    if len(sys.argv) != 3:
        print(f"Usage: python {sys.argv[0]} <binary file (.minidisk or .zip)> <PNG file>")
        sys.exit(1)
    binary_path = sys.argv[1]
    png_path = sys.argv[2]
    embed_data_into_png(binary_path, png_path)
