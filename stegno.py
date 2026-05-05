from PIL import Image
import os

# Use a unique delimiter to mark the end of the message
STOP_SIGNAL = "#####"

def hide_data():
    img_name = input("Enter cover image name: ")
    if not os.path.exists(img_name) or not os.path.exists("secret.txt"):
        print("Error: Files missing!")
        return

    with open("secret.txt", "r") as f:
        # Add the STOP_SIGNAL so the extractor knows where to finish
        secret_text = f.read() + STOP_SIGNAL
    
    img = Image.open(img_name)
    pixels = img.load()
    
    # Convert text to bits1
    
    bits = [int(b) for char in secret_text for b in format(ord(char), '08b')]
    
    bit_ptr = 0
    w, h = img.size
    for y in range(h):
        for x in range(w):
            if bit_ptr < len(bits):
                r, g, b = pixels[x, y]
                # Change the LSB of the Red channel
                r = (r & ~1) | bits[bit_ptr]
                pixels[x, y] = (r, g, b)
                bit_ptr += 1
    
    img.save("stego_output.bmp")
    print("\nSuccess: Data hidden in 'stego_output.bmp'\n")

def extract_data():
    img_name = input("Enter stego image name: ")
    if not os.path.exists(img_name):
        print("Error: File not found!")
        return

    img = Image.open(img_name)
    pixels = img.load()
    
    all_bits = ""
    message = ""
    w, h = img.size
    
    for y in range(h):
        for x in range(w):
            r, g, b = pixels[x, y]
            all_bits += str(r & 1)
            
            # Every 8 bits, check if we found a character
            if len(all_bits) == 8:
                char = chr(int(all_bits, 2))
                message += char
                all_bits = "" # Reset for next character
                
                # STOP if we find our signal
                if message.endswith(STOP_SIGNAL):
                    print("\nDecoded Message:", message.replace(STOP_SIGNAL, ""))
                    return

    print("\nNo secret message or stop signal found.")

# --- MAIN ---
while True:
    print("1. Hide (from secret.txt)\n2. Extract (auto-stop)\n3. Exit")
    choice = input("Choice: ")
    if choice == '1': hide_data()
    elif choice == '2': extract_data()
    elif choice == '3': break