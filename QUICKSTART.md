# MetaPurge-X Quick Start Guide 🚀

## What is MetaPurge-X?
MetaPurge-X is a secure metadata remover that sanitizes files by removing sensitive information like GPS coordinates, timestamps, device info, and more from images, documents, and media files.

## ⚡ Quick Installation

```bash
# 1. Make sure you have the tool built
make build

# 2. Install external dependencies (Ubuntu/Debian)
sudo apt install exiftool ffmpeg

# 3. Test the tool
./dist/metapurge --help
```

## 🎯 Basic Commands

### Accept EULA (First Time Only)
```bash
./dist/metapurge --accept-eula I_ACCEPT_METAPURGE_EULA --help
```

### Inspect File Metadata
```bash
# See what metadata is in a file
./dist/metapurge inspect photo.jpg

# Pretty format
./dist/metapurge inspect photo.jpg --format=pretty-json
```

### Remove Metadata from Single File
```bash
# Strict removal (removes everything)
./dist/metapurge strip photo.jpg \
  --preset=strict \
  --consent="I_OWN_THIS_FILE_OR_HAVE_PERMISSION"

# Balanced removal (keeps some safe metadata)
./dist/metapurge strip photo.jpg \
  --preset=balanced \
  --consent="I_OWN_THIS_FILE_OR_HAVE_PERMISSION"
```

### Process Multiple Files
```bash
# Preview what would be processed
./dist/metapurge batch /path/to/photos --preset=balanced

# Actually process the files
./dist/metapurge batch /path/to/photos \
  --preset=balanced \
  --confirm \
  --consent="I_OWN_THIS_FILE_OR_HAVE_PERMISSION"
```

### Check for GPS Data
```bash
./dist/metapurge show-gps photo.jpg
```

### Web Interface
```bash
# Start local web UI
./dist/metapurge ui --port 8080
# Then open http://localhost:8080 in browser
```

## 🛡️ Security Features

- **Consent Required**: You must explicitly consent with the exact phrase
- **Encrypted Backups**: Original files backed up with encryption
- **Audit Trail**: All operations logged and signed
- **Offline Only**: No network connections, works completely offline

## ⚠️ Important Notes

1. **Always backup important files** before processing
2. **Use only on files you own** or have permission to modify
3. **Check the output** - sanitized files are saved with `.san` extension
4. **EULA acceptance is required** on first use

## 📁 File Support

- **Images**: JPG, PNG, WEBP, HEIC, GIF
- **Documents**: PDF, DOCX, ODT  
- **Audio**: MP3, WAV, FLAC, M4A
- **Video**: MP4, MKV, MOV, AVI

## 🔧 Installation Options

### System-wide Installation
```bash
# Copy to system PATH
sudo cp dist/metapurge /usr/local/bin/
sudo chmod +x /usr/local/bin/metapurge

# Now you can run from anywhere
metapurge --help
```

### Development Installation
```bash
# Install as Python package
python -m pip install -e .
metapurge --help
```

## 🆘 Troubleshooting

### Missing Dependencies
```bash
# Install exiftool
sudo apt install libimage-exiftool-perl

# Install ffmpeg  
sudo apt install ffmpeg
```

### Build Issues
```bash
# Clean and rebuild
make clean
make build
```

### Permission Issues
```bash
# Make sure consent phrase is exact
--consent="I_OWN_THIS_FILE_OR_HAVE_PERMISSION"
```

Ready to sanitize your files safely and securely! 🛡️