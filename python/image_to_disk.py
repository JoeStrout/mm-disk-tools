import sys
from PIL import Image

def extract_data_from_png(png_path):
    # Open the PNG image and ensure it's in RGBA mode.
    img = Image.open(png_path)
    if img.mode != "RGBA":
        img = img.convert("RGBA")
    width, height = img.size

    pixels = img.load()
    extracted_bytes = bytearray()

    # Extract one byte from each pixel in row-major order.
    # Note: Our embedding stored bits in ARGB order:
    # A channel's 2 LSB hold the 2 MSB of the byte,
    # R holds the next 2 bits, G the following, and B the last 2 bits.
    # Since PIL's RGBA order is (R, G, B, A), we extract accordingly.
    for y in range(height):
        for x in range(width):
            r, g, b, a = pixels[x, y]
            byte = ((a & 0x03) << 6) | ((r & 0x03) << 4) | ((g & 0x03) << 2) | (b & 0x03)
            extracted_bytes.append(byte)

    # Check that the first 8 bytes match the header "MiniDisk".
    if extracted_bytes[:8] != b"MiniDisk":
        print("Error: Embedded data header 'MiniDisk' not found.")
        sys.exit(1)

    # Ensure we have at least 4 more bytes for the file length.
    if len(extracted_bytes) < 12:
        print("Error: Not enough data to extract file length.")
        sys.exit(1)

    # Extract file length from the next 4 bytes (big-endian).
    file_length = int.from_bytes(extracted_bytes[8:12], byteorder="big")

    # Ensure that the embedded data contains the expected file length.
    if len(extracted_bytes) < 12 + file_length:
        print(f"Error: Not enough embedded data. Expected {file_length} bytes, but found {len(extracted_bytes) - 12} bytes.")
        sys.exit(1)

    # Extract only the embedded file data.
    binary_data = extracted_bytes[12:12+file_length]

    # Construct the output filename by replacing '.png' with '.minidisk'.
    if png_path.lower().endswith(".png"):
        output_path = png_path[:-4] + ".minidisk"
    else:
        output_path = png_path + ".minidisk"

    # Write the extracted binary data.
    with open(output_path, "wb") as f:
        f.write(binary_data)

    print(f"Data extracted successfully to {output_path}")

if __name__ == "__main__":
    if len(sys.argv) != 2:
        print(f"Usage: python {sys.argv[0]} <PNG file>")
        sys.exit(1)
    png_path = sys.argv[1]
    extract_data_from_png(png_path)
