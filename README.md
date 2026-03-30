# 🖼️ Image Steganography Web Application

This project is a web-based Image Steganography Application developed using Python and Flask. It allows users to securely hide a secret image inside a cover image and later extract it.

---

## 🚀 Features

- 🔐 Encode (Hide) one image inside another
- 🔍 Decode (Extract) hidden image
- 🌐 Simple and interactive web interface
- 💾 Save output images (hidden & extracted)

---

## 🛠️ Technologies Used

- Python
- Flask
- OpenCV
- HTML

---

## 🧠 Working Principle

This application uses the **Least Significant Bit (LSB)** technique.

- The most significant bits of the secret image are stored in the least significant bits of the cover image.
- This ensures minimal visual difference in the cover image.
- The hidden image can later be extracted using reverse operations.


