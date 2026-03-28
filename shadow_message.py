from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path

from PIL import Image


HEADER_SIZE_BITS = 32


class SteganographyError(Exception):
    """Raised when encoding or decoding cannot be completed."""


@dataclass(frozen=True)
class ImageCapacity:
    total_bits: int
    available_message_bytes: int


def _normalize_output_path(output_path: str | Path) -> Path:
    path = Path(output_path)
    if path.suffix.lower() != ".png":
        path = path.with_suffix(".png")
    return path


def _image_to_rgb(image: Image.Image) -> Image.Image:
    if image.mode == "RGBA":
        return image.copy()
    if image.mode != "RGB":
        return image.convert("RGB")
    return image.copy()


def calculate_capacity(image_path: str | Path) -> ImageCapacity:
    with Image.open(image_path) as source_image:
        image = _image_to_rgb(source_image)
        width, height = image.size
        total_bits = width * height * 3
        available_message_bytes = max((total_bits - HEADER_SIZE_BITS) // 8, 0)
        return ImageCapacity(
            total_bits=total_bits,
            available_message_bytes=available_message_bytes,
        )


def encode_message(
    input_path: str | Path,
    output_path: str | Path,
    message: str,
) -> Path:
    if not message:
        raise SteganographyError("Message cannot be empty.")

    message_bytes = message.encode("utf-8")
    payload_length = len(message_bytes)

    with Image.open(input_path) as source_image:
        image = _image_to_rgb(source_image)
        width, height = image.size
        total_bits = width * height * 3
        required_bits = HEADER_SIZE_BITS + payload_length * 8

        if required_bits > total_bits:
            capacity = max((total_bits - HEADER_SIZE_BITS) // 8, 0)
            raise SteganographyError(
                f"Message is too large for this image. Capacity is {capacity} UTF-8 bytes."
            )

        bit_stream = f"{payload_length:032b}" + "".join(
            f"{byte:08b}" for byte in message_bytes
        )

        pixels = list(image.getdata())
        bit_index = 0
        encoded_pixels = []

        for pixel in pixels:
            channels = list(pixel)
            channel_limit = 3

            for channel_index in range(channel_limit):
                if bit_index >= len(bit_stream):
                    break
                channels[channel_index] = (channels[channel_index] & ~1) | int(
                    bit_stream[bit_index]
                )
                bit_index += 1

            encoded_pixels.append(tuple(channels))

        image.putdata(encoded_pixels)
        output_file = _normalize_output_path(output_path)
        output_file.parent.mkdir(parents=True, exist_ok=True)
        image.save(output_file, format="PNG")
        return output_file


def decode_message(image_path: str | Path) -> str:
    with Image.open(image_path) as source_image:
        image = _image_to_rgb(source_image)
        pixels = list(image.getdata())

    bits = []
    for pixel in pixels:
        bits.extend(str(channel & 1) for channel in pixel[:3])

    if len(bits) < HEADER_SIZE_BITS:
        raise SteganographyError("Image does not contain a valid hidden message.")

    payload_length = int("".join(bits[:HEADER_SIZE_BITS]), 2)
    required_bits = HEADER_SIZE_BITS + payload_length * 8

    if payload_length == 0:
        raise SteganographyError("Image does not contain a valid hidden message.")

    if required_bits > len(bits):
        raise SteganographyError("Encoded payload is incomplete or corrupted.")

    payload_bits = bits[HEADER_SIZE_BITS:required_bits]
    message_bytes = bytearray()

    for start in range(0, len(payload_bits), 8):
        byte = payload_bits[start : start + 8]
        message_bytes.append(int("".join(byte), 2))

    try:
        return message_bytes.decode("utf-8")
    except UnicodeDecodeError as exc:
        raise SteganographyError("Hidden message is not valid UTF-8 data.") from exc