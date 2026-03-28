# Shadow Message

Shadow Message is a Python steganography project for secure data masking and hidden communication inside images. It uses least significant bit embedding to hide a UTF-8 text message in image pixel data and provides a simple desktop interface for encoding and decoding.

## Features

- Hide secret messages inside an image with LSB steganography.
- Decode hidden text from an encoded image.
- Desktop interface built with Tkinter for simple encode/decode workflows.
- Capacity indicator so the user can see how much text a cover image can store.
- Automatic PNG output for encoded images so the hidden data is not lost through JPEG compression.

## Tech Stack

- Python
- Tkinter
- Pillow

## Run Locally

1. Create or select a Python environment.
2. Install dependencies:

   ```bash
   pip install -r requirements.txt
   ```

3. Start the application:

   ```bash
   python app.py
   ```

## How It Works

- The first 32 bits store the message length.
- The remaining bits store the UTF-8 encoded message.
- One bit is written into the least significant bit of each RGB channel.

## Resume Summary

Designed and implemented a steganography-based tool for secure data masking and hidden communication. Developed a user-friendly interface for encoding and decoding secret messages within images using the least significant bit method in Python.